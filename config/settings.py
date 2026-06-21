import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    PLIVO_AUTH_ID = os.getenv('PLIVO_AUTH_ID')
    PLIVO_AUTH_TOKEN = os.getenv('PLIVO_AUTH_TOKEN')
    PLIVO_VERIFY_APP_UUID = os.getenv('PLIVO_VERIFY_APP_UUID')
    CALLBACK_URL = os.getenv('CALLBACK_URL', 'https://your-domain.com/verify-callback')
    
    @classmethod
    def validate(cls):
        missing = []
        if not cls.PLIVO_AUTH_ID:
            missing.append('PLIVO_AUTH_ID')
        if not cls.PLIVO_AUTH_TOKEN:
            missing.append('PLIVO_AUTH_TOKEN')
        if not cls.PLIVO_VERIFY_APP_UUID:
            missing.append('PLIVO_VERIFY_APP_UUID')
        
        if missing:
            raise ValueError(f"Missing environment variables: {', '.join(missing)}")
        return True

settings = Settings()