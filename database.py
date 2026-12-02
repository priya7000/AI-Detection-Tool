import sqlite3

# Database ka naam
DB_NAME = "phishing.db"

def create_tables():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()

    # 1. Users Table - Login/Signup ke liye
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT,
                  email TEXT UNIQUE,
                  password TEXT)''')

    # 2. History Table - Kaun sa link check kiya
    c.execute('''CREATE TABLE IF NOT EXISTS history
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_email TEXT,
                  url TEXT,
                  result TEXT,
                  date TEXT)''')

    conn.commit()
    conn.close()
    print("Database Ready!")

if __name__ == "__main__":
    create_tables()