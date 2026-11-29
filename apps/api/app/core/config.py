from functools import lru_cache
from pathlib import Path
from typing import Literal, Self

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# The monorepo's single environment file. A deployment without it uses real
# environment variables, which always take precedence.
ENV_FILE = Path(__file__).resolve().parents[4] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        extra="ignore",
        # Validation errors must never print secret values.
        hide_input_in_errors=True,
    )

    environment: Literal["development", "test", "production"] = "development"
    database_url: str
    redis_url: str
    redis_prefix: str = "rp"
    app_url: str
    secret_key: SecretStr = Field(min_length=32)

    # "file" is for automated tests: it appends messages to EMAIL_FILE_PATH.
    email_driver: Literal["brevo", "console", "file"] = "brevo"
    email_file_path: str = ""
    brevo_api_key: SecretStr = SecretStr("")
    email_from_address: str = ""
    email_from_name: str = "Research Portal"
    # Private uploads. Outside every web root and ignored by Git.
    storage_dir: str = str(ENV_FILE.parent / "var" / "storage")

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def allowed_origin(self) -> str:
        return self.app_url.rstrip("/")

    @model_validator(mode="after")
    def check_email_setup(self) -> Self:
        if self.email_driver != "brevo" and self.is_production:
            # One-time codes must never reach production logs or files.
            raise ValueError("Only EMAIL_DRIVER=brevo is allowed in production")
        if self.email_driver == "file" and not self.email_file_path:
            raise ValueError("EMAIL_FILE_PATH is required for the file driver")
        if self.email_driver == "brevo" and not (
            self.brevo_api_key.get_secret_value() and self.email_from_address
        ):
            raise ValueError("BREVO_API_KEY and EMAIL_FROM_ADDRESS are required")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
