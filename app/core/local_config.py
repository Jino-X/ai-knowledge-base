"""
Local development configuration that uses mock services
"""
import os
from app.core.config import Settings

class LocalSettings(Settings):
    """Settings for local development with mock services"""
    
    def __init__(self):
        # Load from local_dev.env if it exists
        if os.path.exists('local_dev.env'):
            super().__init__(_env_file='local_dev.env')
        else:
            super().__init__()
        
        # Override database URL for SQLite
        self.DATABASE_URL = "sqlite+aiosqlite:///./local_dev.db"
        
        # Set development mode
        self.DEBUG = True
        self.ENVIRONMENT = "development"

def get_local_settings() -> LocalSettings:
    return LocalSettings()
