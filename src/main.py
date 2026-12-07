from datetime import datetime, timezone
from src.extract import extract_all_jobs
from src.transform import transform_jobs
from src.load import load_jobs, log_pipeline_run


def run_pipeline(pages_per_category: int = 2) -> None:
    started_at = datetime.now(timezone.utc)
    raw_count = 0
    upserted_count = 0

    try:
        print(f"[START] Pipeline started at {started_at.isoformat()}")
        raw_jobs = extract_all_jobs(pages_per_category=pages_per_category)
        raw_count = len(raw_jobs)

        cleaned_jobs = transform_jobs(raw_jobs)
        print(f"[TRANSFORM] Deduplicated {raw_count} raw -> {len(cleaned_jobs)} unique jobs")

        upserted_count = load_jobs(cleaned_jobs)
        print(f"[LOAD] Upserted {upserted_count} jobs into PostgreSQL")

        log_pipeline_run(
            started_at=started_at,
            records_fetched=raw_count,
            records_upserted=upserted_count,
            status="SUCCESS",
        )
        print("[DONE] Pipeline finished cleanly.")

    except Exception as exc:
        print(f"[ERROR] Pipeline failed: {exc}")
        log_pipeline_run(
            started_at=started_at,
            records_fetched=raw_count,
            records_upserted=upserted_count,
            status="FAILED",
            error_message=str(exc),
        )
        raise


if __name__ == "__main__":
    run_pipeline(pages_per_category=2)
