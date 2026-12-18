
import sqlite3
import pandas as pd

DATABASE_NAME = "agri_smart.db"


def get_connection():
    return sqlite3.connect(DATABASE_NAME)


def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recommendations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date_time TEXT,
            district TEXT,
            mode TEXT,
            recommended_crop TEXT,
            temperature REAL,
            humidity REAL,
            rainfall REAL,
            soil_type TEXT,
            season TEXT,
            irrigation TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_recommendation(data):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO recommendations (
            date_time, district, mode, recommended_crop,
            temperature, humidity, rainfall,
            soil_type, season, irrigation
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["Date & Time"],
        data["District"],
        data["Mode"],
        data["Recommended Crop"],
        data["Temperature"],
        data["Humidity"],
        data["Rainfall"],
        data["Soil Type"],
        data["Season"],
        data["Irrigation"]
    ))

    conn.commit()
    conn.close()


def get_recommendations():
    conn = get_connection()

    df = pd.read_sql_query(
        "SELECT * FROM recommendations ORDER BY id DESC",
        conn
    )

    conn.close()
    return df


def delete_all_recommendations():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM recommendations")

    conn.commit()
    conn.close()
