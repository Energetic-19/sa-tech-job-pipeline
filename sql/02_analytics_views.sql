-- 1. Most in-demand technical skills across all SA tech listings
CREATE OR REPLACE VIEW vw_top_skills AS
SELECT
    js.skill_name,
    COUNT(DISTINCT js.job_id) AS job_count,
    ROUND(
        100.0 * COUNT(DISTINCT js.job_id) / NULLIF((SELECT COUNT(*) FROM jobs), 0),
        1
    ) AS pct_of_total_jobs
FROM job_skills js
GROUP BY js.skill_name
ORDER BY job_count DESC;

-- 2. Top skills ranked within each search category (Window Function)
CREATE OR REPLACE VIEW vw_top_skills_by_category AS
SELECT
    j.search_category,
    js.skill_name,
    COUNT(*) AS demand_count,
    RANK() OVER (
        PARTITION BY j.search_category
        ORDER BY COUNT(*) DESC
    ) AS category_rank
FROM jobs j
JOIN job_skills js ON j.job_id = js.job_id
GROUP BY j.search_category, js.skill_name;

-- 3. Geographic breakdown & remote job share by province
CREATE OR REPLACE VIEW vw_jobs_by_province AS
SELECT
    COALESCE(location_province, 'Unspecified') AS province,
    COUNT(*) AS total_jobs,
    SUM(CASE WHEN is_remote THEN 1 ELSE 0 END) AS remote_jobs,
    ROUND(AVG((salary_min + salary_max) / 2.0), 2) AS avg_listed_salary
FROM jobs
GROUP BY COALESCE(location_province, 'Unspecified')
ORDER BY total_jobs DESC;
