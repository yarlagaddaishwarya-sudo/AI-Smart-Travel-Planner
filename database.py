import sqlite3
import os

DB_NAME = "travel_planner.db"

def get_db_path():
    # Keep the database file inside the project workspace directory
    project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(project_dir, DB_NAME)

def get_connection():
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # Access columns by name
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # Create Users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Create Trips table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS trips (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        destination TEXT NOT NULL,
        budget REAL NOT NULL,
        days INTEGER NOT NULL,
        interests TEXT NOT NULL,
        itinerary_json TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
    )
    """)
    
    conn.commit()
    conn.close()

def add_user(username, password_hash):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username.strip().lower(), password_hash)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        # Username already exists
        return False
    finally:
        conn.close()

def get_user(username):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, username, password_hash, created_at FROM users WHERE username = ?",
        (username.strip().lower(),)
    )
    user = cursor.fetchone()
    conn.close()
    return user

def save_trip(user_id, destination, budget, days, interests, itinerary_json):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        INSERT INTO trips (user_id, destination, budget, days, interests, itinerary_json)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, destination.strip(), float(budget), int(days), interests.strip(), itinerary_json))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error saving trip: {e}")
        return False
    finally:
        conn.close()

def get_user_trips(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT id, destination, budget, days, interests, itinerary_json, created_at
    FROM trips
    WHERE user_id = ?
    ORDER BY created_at DESC
    """, (user_id,))
    trips = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return trips

def delete_trip(trip_id, user_id):
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM trips WHERE id = ? AND user_id = ?", (trip_id, user_id))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error deleting trip: {e}")
        return False
    finally:
        conn.close()
