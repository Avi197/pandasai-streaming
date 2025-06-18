from sqlalchemy import create_engine

DB_URL = "postgresql://myuser:mypass@localhost:5432/mydb"
engine = create_engine(DB_URL)
