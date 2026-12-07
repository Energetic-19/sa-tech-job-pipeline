from datetime import datetime, timezone
import psycopg
from src.config import settings


def get_or_create_company(cur: psycopg.Cursor, company_name: str) -> int:
    """Insert company if new and return company_id."""
    cur.execute(
        """
        INSERT INTO companies (company_name)
        VALUES (%s)
        ON CONFLICT (company_name) DO UPDATE
            SET company_name = EXCLUDED.company_name
        RETURNING company_id;
        """,
        (company_name,),
    )
    row = cur.fetchone()
    return row[0]


def load_jobs(cleaned_jobs: list[dict]) -> int:
    """Upsert normalized jobs and their extracted skills into PostgreSQL."""
    if not cleaned_jobs:
        return 0

    upserted_count = 0

    with psycopg.connect(settings.database_url) as conn:
        with conn.transaction():
            with conn.cursor() as cur:
                for job in cleaned_jobs:
                    company_id = get_or_create_company(cur, job["company_name"])

                    cur.execute(
                        """
                        INSERT INTO jobs (
                            job_id, company_id, title, search_category,
                            location_city, location_province, is_remote,
                            salary_min, salary_max, contract_type,
                            redirect_url, created_at, last_seen_at
                        )
                        VALUES (
                            %s, %s, %s, %s,
                            %s, %s, %s,
                            %s, %s, %s,
                            %s, %s, NOW()
                        )
                        ON CONFLICT (job_id) DO UPDATE SET
                            title = EXCLUDED.title,
                            search_category = EXCLUDED.search_category,
                            location_city = EXCLUDED.location_city,
                            location_province = EXCLUDED.location_province,
                            is_remote = EXCLUDED.is_remote,
                            salary_min = COALESCE(EXCLUDED.salary_min, jobs.salary_min),
                            salary_max = COALESCE(EXCLUDED.salary_max, jobs.salary_max),
                            contract_type = COALESCE(EXCLUDED.contract_type, jobs.contract_type),
                            last_seen_at = NOW();
                        """,
                        (
                            job["job_id"],
                            company_id,
                            job["title"],
                            job["search_category"],
                            job["location_city"],
                            job["location_province"],
                            job["is_remote"],
                            job["salary_min"],
                            job["salary_max"],
                            job["contract_type"],
                            job.get("redirect_url"),
                            job["created_at"],
                        ),
                    )

                    # Refresh skills for this job_id
                    cur.execute("DELETE FROM job_skills WHERE job_id = %s;", (job["job_id"],))
                    if job["skills"]:
                        cur.executemany(
                            """
                            INSERT INTO job_skills (job_id, skill_name)
                            VALUES (%s, %s)
                            ON CONFLICT DO NOTHING;
                            """,
                            [(job["job_id"], skill) for skill in job["skills"]],
                        )

                    upserted_count += 1

    return upserted_count


def log_pipeline_run(
    started_at: datetime,
    records_fetched: int,
    records_upserted: int,
    status: str,
    error_message: str | None = None,
) -> None:
    """Record execution metadata into pipeline_runs for observability."""
    with psycopg.connect(settings.database_url) as conn:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO pipeline_runs (
                        started_at, finished_at, records_fetched,
                        records_upserted, status, error_message
                    )
                    VALUES (%s, %s, %s, %s, %s, %s);
                    """,
                    (
                        started_at,
                        datetime.now(timezone.utc),
                        records_fetched,
                        records_upserted,
                        status,
                        error_message,
                    ),
                )
