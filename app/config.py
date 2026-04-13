from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    postgres_user: str = "photoalbum"
    postgres_password: str = "photoalbum_secret"
    postgres_db: str = "photo_album"
    postgres_host: str = "db"
    postgres_port: int = 5432

    clip_service_url: str = "http://clip-service:8000"
    upload_dir: str = "/data/uploads"
    secret_key: str = "change-me-to-a-random-string"

    @property
    def dsn(self) -> str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


settings = Settings()
