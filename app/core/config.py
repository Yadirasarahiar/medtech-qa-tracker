from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuración de la app cargada desde variables de entorno o `.env`."""
    app_name: str = "MedTech QA Tracker API"
    environment: str ="development"
    database_url: str ="postgresql+psycopg://medtech:medtech_dev@localhost:5432/medtech_qa"
    test_database_url: str = "postgresql+psycopg://medtech:medtech_dev@localhost:5432/medtech_qa_test"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()



