from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "VoiceMate AI"
    environment: str = "development"
    public_base_url: str = "https://YOUR-PUBLIC-HOST"
    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_phone_number: str = ""
    transfer_to_number: str = ""
    database_url: str = "sqlite:///./voicemate.db"
    business_name: str = "Inter Nexus Demo"
    business_timezone: str = "Asia/Kolkata"
    verify_twilio_signatures: bool = True
    allowed_origins: str = "*"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
