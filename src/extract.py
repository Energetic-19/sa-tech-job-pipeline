import time
import httpx
from src.config import SEARCH_CATEGORIES, settings


API_ROOT = "https://api.adzuna.com/v1/api"


def fetch_jobs_for_category(
    client: httpx.Client,
    category: str,
    pages: int = 2,
    results_per_page: int = 50,
) -> list[dict]:
    """Fetch paginated job listings from Adzuna for a single search query."""
    collected: list[dict] = []

    for page in range(1, pages + 1):
        url = f"{API_ROOT}/jobs/{settings.adzuna_country}/search/{page}"
        params = {
            "app_id": settings.adzuna_app_id,
            "app_key": settings.adzuna_app_key,
            "what": category,
            "results_per_page": results_per_page,
            "content-type": "application/json",
        }
        headers = {"Accept": "application/json"}

        response = client.get(url, params=params, headers=headers, timeout=15.0)
        response.raise_for_status()
        payload = response.json()

        results = payload.get("results", [])
        if not results:
            break

        for item in results:
            item["_search_category"] = category
            collected.append(item)

        time.sleep(0.5)

    return collected


def extract_all_jobs(pages_per_category: int = 2) -> list[dict]:
    """Iterate through all configured tech categories and return raw job items."""
    all_raw_jobs: list[dict] = []

    with httpx.Client() as client:
        for category in SEARCH_CATEGORIES:
            jobs = fetch_jobs_for_category(
                client=client,
                category=category,
                pages=pages_per_category,
            )
            print(f"[EXTRACT] {category}: fetched {len(jobs)} listings")
            all_raw_jobs.extend(jobs)

    return all_raw_jobs
