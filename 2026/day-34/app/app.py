
from flask import Flask, jsonify
import psycopg2
import redis
import os

app = Flask(__name__)

DB_HOST = os.getenv("DB_HOST", "db")
DB_NAME = os.getenv("POSTGRES_DB", "devopsdb")
DB_USER = os.getenv("POSTGRES_USER", "devops")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "admin123")

REDIS_HOST = os.getenv("REDIS_HOST", "cache")

@app.route("/")
def home():
    return jsonify({
        "message": "Hello from Day 34 Docker Compose!",
        "status": "Application is running"
    })

@app.route("/health")
def health():
    try:
        conn = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD
        )

        cur = conn.cursor()
        cur.execute("SELECT version();")
        db_version = cur.fetchone()[0]

        cur.close()
        conn.close()

        redis_client = redis.Redis(
            host=REDIS_HOST,
            port=6379,
            decode_responses=True
        )

        redis_status = redis_client.ping()

        return jsonify({
            "database": "Connected",
            "database_version": db_version,
            "redis": "Connected" if redis_status else "Disconnected"
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

