from os import environ


class Settings:
    db_host: str = environ.get("GHASIS_DB_HOST", "localhost")
    db_port: int = int(environ.get("GHASIS_DB_PORT", "5432"))
    db_user: str = environ.get("GHASIS_DB_USER", "ghasis")
    db_password: str = environ.get("GHASIS_DB_PASSWORD", "ghasis")
    db_name: str = environ.get("GHASIS_DB_NAME", "ghasis")
    api_host: str = environ.get("GHASIS_API_HOST", "0.0.0.0")
    api_port: int = int(environ.get("GHASIS_API_PORT", "8000"))
    page_size: int = int(environ.get("GHASIS_PAGE_SIZE", "100"))

    @property
    def database_url(self) -> str:
        return f"postgresql://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"


settings = Settings()
