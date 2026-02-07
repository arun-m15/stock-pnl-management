from sqlalchemy import text
from app.core.database import engine

def init_db():
    """Initialize database with schema"""
    with open("database/schema.sql", "r") as f:
        schema_sql = f.read()
    
    with engine.connect() as connection:
        connection.execute(text(schema_sql))
        connection.commit()
    
    print("Database initialized successfully!")

if __name__ == "__main__":
    init_db()
