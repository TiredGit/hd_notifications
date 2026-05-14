from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


class DBSettings(BaseSettings):
    DB_HOST: str
    DB_PORT: int
    DB_USER: str
    DB_PASS: str
    DB_NAME: str

    @property
    def db_url(self):
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", extra="ignore")


class AuthJWTSettings(BaseSettings):
    JWT_PUBLIC_KEY_PATH: Path = BASE_DIR / "certs" / "jwt-public.key"
    JWT_ALGORITHM: str = "RS256"

    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", extra="ignore")


class KafkaSettings(BaseSettings):
    KAFKA_BOOTSTRAP_SERVERS: str = "kafka:9092"
    KAFKA_TOPIC_NEWS_CREATED: str = "news.created"
    KAFKA_GROUP_ID: str = "notifications-service"

    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", extra="ignore")


class FirebaseSettings(BaseSettings):
    FIREBASE_CREDENTIALS_PATH: Path = BASE_DIR / "certs" / "housing-department-notif-firebase-adminsdk-fbsvc-eb040a0109.json"

    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", extra="ignore")




class Settings(BaseSettings):
    db: DBSettings = DBSettings()
    jwt: AuthJWTSettings = AuthJWTSettings()
    kafka: KafkaSettings = KafkaSettings()
    firebase: FirebaseSettings = FirebaseSettings()

settings = Settings()