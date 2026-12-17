"""Run after schema.sql: python database/seed_admin.py
Creates demo admin login: admin / PlaceTrack@123
Change the password before using beyond a classroom demo.
"""
from werkzeug.security import generate_password_hash
import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()
conn = mysql.connector.connect(
    host=os.getenv("DB_HOST","localhost"),
    port=int(os.getenv("DB_PORT","3306")),
    user=os.getenv("DB_USER","root"),
    password=os.getenv("DB_PASSWORD",""),
    database=os.getenv("DB_NAME","placetrack")
)
cur = conn.cursor()
cur.execute(
    "INSERT INTO users (username,password_hash,role) VALUES (%s,%s,'Admin') "
    "ON DUPLICATE KEY UPDATE password_hash=VALUES(password_hash)",
    ("admin", generate_password_hash("PlaceTrack@123"))
)
conn.commit()
cur.close()
conn.close()
print("Admin account ready: username=admin, password=PlaceTrack@123")
