from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """ค่าตั้งต้นของระบบ อ่านจากไฟล์ .env"""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # SecretStr แสดงเป็น ***** เวลา print จึงไม่หลุดไปใน log
    llm_api_key: SecretStr = SecretStr("")
    llm_model: str = "gemini-3.5-flash-lite"


settings = Settings()
