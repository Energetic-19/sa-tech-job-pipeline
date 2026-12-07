from src.transform import extract_skills, parse_location, transform_jobs


def test_extract_skills_matches_word_boundaries():
    skills = extract_skills(
        title="Junior Python & PostgreSQL Engineer",
        description="Experience with Docker, REST APIs, and Git required.",
    )
    assert "Python" in skills
    assert "PostgreSQL" in skills
    assert "Docker" in skills
    assert "Rest API" in skills
    assert "Git" in skills
    assert "React" not in skills


def test_parse_location_extracts_province_and_city():
    city, province = parse_location(
        {"area": ["South Africa", "Gauteng", "Ekurhuleni", "Kempton Park"]}
    )
    assert province == "Gauteng"
    assert city == "Ekurhuleni"


def test_transform_jobs_deduplicates_by_job_id():
    sample = [
        {
            "id": "999001",
            "title": "Data Engineer",
            "description": "Python and SQL role (Remote)",
            "company": {"display_name": "Acme Tech"},
            "location": {"area": ["South Africa", "Gauteng", "Johannesburg"]},
            "_search_category": "Data Engineer",
        },
        {
            "id": "999001",
            "title": "Data Engineer",
            "description": "Python and SQL role (Remote)",
            "company": {"display_name": "Acme Tech"},
            "location": {"area": ["South Africa", "Gauteng", "Johannesburg"]},
            "_search_category": "Python Developer",
        },
    ]
    cleaned = transform_jobs(sample)
    assert len(cleaned) == 1
    assert cleaned[0]["is_remote"] is True
    assert "Python" in cleaned[0]["skills"]
