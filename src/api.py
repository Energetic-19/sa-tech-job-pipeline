from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import psycopg
from psycopg.rows import dict_row
from src.config import settings

app = FastAPI(title="SA Tech Job Market API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


def query_db(sql: str, params: tuple = ()) -> list[dict]:
    with psycopg.connect(settings.database_url, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()


@app.get("/api/stats")
def get_summary_stats():
    totals = query_db(
        """
        SELECT
            COUNT(*) AS total_jobs,
            SUM(CASE WHEN is_remote THEN 1 ELSE 0 END) AS remote_jobs,
            ROUND(100.0 * SUM(CASE WHEN is_remote THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 1) AS remote_pct,
            COUNT(DISTINCT company_id) AS total_companies
        FROM jobs;
        """
    )[0]
    top_skill = query_db("SELECT skill_name, job_count FROM vw_top_skills LIMIT 1;")
    last_run = query_db(
        "SELECT finished_at, status FROM pipeline_runs WHERE status = 'SUCCESS' ORDER BY run_id DESC LIMIT 1;"
    )
    return {
        **totals,
        "top_skill": top_skill[0] if top_skill else None,
        "last_run": last_run[0] if last_run else None,
    }


@app.get("/api/skills")
def get_top_skills(category: str = Query(default="All"), limit: int = 12):
    if category == "All":
        return query_db("SELECT * FROM vw_top_skills LIMIT %s;", (limit,))
    return query_db(
        """
        SELECT
            skill_name,
            demand_count AS job_count,
            ROUND(
                100.0 * demand_count / NULLIF((SELECT COUNT(*) FROM jobs WHERE search_category = %s), 0),
                1
            ) AS pct_of_total_jobs
        FROM vw_top_skills_by_category
        WHERE search_category = %s
        ORDER BY demand_count DESC
        LIMIT %s;
        """,
        (category, category, limit),
    )


@app.get("/api/provinces")
def get_provinces():
    return query_db("SELECT * FROM vw_jobs_by_province;")


@app.get("/api/jobs")
def get_recent_jobs(
    skill: str | None = None,
    province: str | None = None,
    remote_only: bool = False,
    limit: int = 25,
):
    conditions = ["1=1"]
    params: list = []

    if skill:
        conditions.append(
            "EXISTS (SELECT 1 FROM job_skills js WHERE js.job_id = j.job_id AND js.skill_name ILIKE %s)"
        )
        params.append(skill)
    if province and province != "All":
        conditions.append("COALESCE(j.location_province, 'Unspecified') = %s")
        params.append(province)
    if remote_only:
        conditions.append("j.is_remote = TRUE")

    params.append(limit)
    sql = f"""
        SELECT
            j.job_id,
            j.title,
            c.company_name,
            j.search_category,
            j.location_city,
            COALESCE(j.location_province, 'Unspecified') AS location_province,
            j.is_remote,
            j.redirect_url,
            j.created_at,
            COALESCE(
                ARRAY_AGG(js.skill_name ORDER BY js.skill_name) FILTER (WHERE js.skill_name IS NOT NULL),
                '{{}}'
            ) AS skills
        FROM jobs j
        LEFT JOIN companies c ON j.company_id = c.company_id
        LEFT JOIN job_skills js ON j.job_id = js.job_id
        WHERE {' AND '.join(conditions)}
        GROUP BY j.job_id, c.company_name
        ORDER BY j.created_at DESC NULLS LAST
        LIMIT %s;
    """
    return query_db(sql, tuple(params))
