from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    adzuna_app_id: str
    adzuna_app_key: str
    adzuna_country: str = "za"
    database_url: str

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

SEARCH_CATEGORIES: list[str] = [
    "Data Engineer",
    "Python Developer",
    "Software Developer",
    "DevOps Engineer",
    "Technical Support"
]

TARGET_SKILLS: dict[str, list[str]] = {
    "Python": [r"\bpython\b"],
    "SQL": [r"\bsql\b"],
    "PostgreSQL": [r"\bpostgres(?:ql)?\b"],
    "JavaScript": [r"\bjavascript\b", r"\bjs\b"],
    "TypeScript": [r"\btypescript\b", r"\bts\b"],
    "React": [r"\breact(?:\.js|js)?\b"],
    "Docker": [r"\bdocker\b"],
    "Kubernetes": [r"\bkubernetes\b", r"\bk8s\b"],
    "AWS": [r"\baws\b", r"\bamazon web services\b"],
    "Azure": [r"\bazure\b"],
    "GCP": [r"\bgcp\b", r"\bgoogle cloud\b"],
    "Linux": [r"\blinux\b"],
    "Git": [r"\bgit\b"],
    "CI/CD": [r"\bci/cd\b", r"\bgithub actions\b", r"\bgitlab ci\b"],
    "FastAPI": [r"\bfastapi\b"],
    "Spark": [r"\bspark\b", r"\bpyspark\b"],
    "Airflow": [r"\bairflow\b"],
    "Power BI": [r"\bpower\s?bi\b"],
    "Rest API": [r"\brest\s?apis?\b", r"\brestful\b"],
}

settings = Settings()