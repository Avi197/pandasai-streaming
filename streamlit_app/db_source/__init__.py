import app_config
from sqlalchemy import create_engine

engine = create_engine(app_config.settings.DATABASE_URL)
