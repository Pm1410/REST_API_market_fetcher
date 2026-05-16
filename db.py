import psycopg2
from dotenv import load_dotenv
import os

load_dotenv()
print(os.getenv("DB_PASSWORD"))
def connect_db():

    try:
        conn = psycopg2.connect(
            dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT")
    )

        print("Database connected successfully")
        return conn
    

    except Exception as e:
        print("Connection failed")
        
        print(e)