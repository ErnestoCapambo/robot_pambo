import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    APP_NAME = "Assistant AI"
    ENV = os.getenv("ENV", "dev")

settings = Settings()