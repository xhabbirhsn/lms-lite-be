from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str
    APP_NAME: str = "HRMS Lite"

    model_config = {"env_file": ".env"}


settings = Settings()
