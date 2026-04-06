from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Adaptive Learning MVP"
    api_prefix: str = "/api"
    database_url: str = "sqlite:///./adaptive_learning.db"
    policy_engine_version: str = "v1-rule-based"
    learner_state_version: str = "v1-heuristic"

    model_config = SettingsConfigDict(env_file=".env", env_prefix="AL_")


settings = Settings()
