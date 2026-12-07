import re
from datetime import datetime
from src.config import TARGET_SKILLS

def extract_skills(title: str, description: str) -> list[str]:
    """Match configured technical keywords against job title and description."""
    combined_text = f"{title} {description}".lower()
    matched: list[str] = []

    for skill_name, patterns in TARGET_SKILLS.items():
        if any(re.search(pattern, combined_text) for pattern in patterns):
            matched.append(skill_name)

    return matched

def parse_location(location_obj: dict) -> tuple[str | None, str | None]:
    """Extract province and city from Adzuna's hierachrical 'area' list"""   
    area = location_obj.get("area", [])
    # Adzuna SA area format typically: ['South Africa', 'Gauteng', 'Johannesburg', ..] 
    province = area[1] if len(area) > 1 else None
    city = area[2] if len(area) > 2 else None
    return city, province

def transform_jobs(raw_jobs: list[dict]) -> list[dict]:
    """Clean, normalize, and deduplicate raw Adzuna job records."""
    deduped: dict[str, dict] = {}

    for raw in raw_jobs:
        job_id = str(raw.get("id", "")).strip()
        if not job_id:
            continue

        title = (raw.get("title") or "").strip()
        description = (raw.get("description") or "").strip()
        company_name = (raw.get("company", {}).get("display_name") or "Unknown").strip()
        city, province = parse_location(raw.get("location", {}))

        is_remote = bool(
            re.search(r"\bremote\b|\bwork from home\b|\bwfh\b", f"{title} {description}", re.I)
        )

        created_raw = raw.get("created")
        created_at = (
            datetime.fromisoformat(created_raw.replace("Z", "+00:00"))
            if created_raw
            else None
        )

        deduped[job_id] = {
            "job_id": job_id,
            "company_name": company_name,
            "title": title[:255],
            "search_category": raw.get("_search_category", "General"),
            "location_city": city[:120] if city else None,
            "location_province": province[:120] if province else None,
            "is_remote": is_remote,
            "salary_min": raw.get("salary_min"),
            "salary_max": raw.get("salary_max"),
            "contract_type": raw.get("contract_type") or raw.get("contract_time"),
            "created_at": created_at,
            "skills": extract_skills(title, description),
        }
    return list(deduped.values())    