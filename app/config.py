import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    DB_HOST: str = os.getenv("DB_HOST", "localhost")
    DB_PORT: str = os.getenv("DB_PORT", "5432")
    DB_USER: str = os.getenv("DB_USER", "ubmager")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "ubmager")
    DB_NAME: str = os.getenv("DB_NAME", "ubmager")
    API_BASE_URL: str = os.getenv("API_BASE_URL", "http://localhost:8081")
    PORT: int = int(os.getenv("PORT", "8000"))

    @property
    def database_url(self) -> str:
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"


settings = Settings()
