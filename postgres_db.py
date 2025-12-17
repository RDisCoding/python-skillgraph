import psycopg2
from datetime import datetime
import os

class PostgresDB:
    def __init__(self):
        self.conn = psycopg2.connect(
            dbname=os.getenv('POSTGRES_DB', 'skillgraph_db'),
            user=os.getenv('POSTGRES_USER', 'postgres'),
            password=os.getenv('POSTGRES_PASSWORD', ''),
            host=os.getenv('POSTGRES_HOST', 'localhost'),
            port=os.getenv('POSTGRES_PORT', '5432')
        )
        self.create_tables()
        
    def create_tables(self):
        with self.conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS submissions (
                    id SERIAL PRIMARY KEY,
                    user_id VARCHAR(50),
                    question_text TEXT,
                    code TEXT,
                    verdict VARCHAR(50),
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
            self.conn.commit()
    
    def log_submission(self, user_id, question_text, code, verdict):
        with self.conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO submissions (user_id, question_text, code, verdict, timestamp) 
                VALUES (%s, %s, %s, %s, %s)
                """, (user_id, question_text, code, verdict, datetime.now())
            )
            self.conn.commit()
            print(f"Logged submission to Postgres for {user_id}")
            
    def close(self):
        self.conn.close()
        