import os


class Settings:
    """Environment-backed settings for local development."""

    database_host = os.getenv("DB_HOST", "localhost")
    database_port = int(os.getenv("DB_PORT", "5432"))
    database_name = os.getenv("DB_NAME", "transaction_monitor")
    database_user = os.getenv("DB_USER", "transaction_monitor")
    database_password = os.getenv("DB_PASSWORD", "")


settings = Settings()
