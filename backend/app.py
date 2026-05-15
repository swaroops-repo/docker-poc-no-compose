import os
from flask_cors import CORS
import time
from flask import Flask, jsonify, request
import psycopg2
from psycopg2 import sql
from psycopg2.errors import OperationalError

app = Flask(__name__)
CORS(app)

# Database configuration
DB_HOST = os.getenv('DB_HOST', 'db')
DB_PORT = os.getenv('DB_PORT', '5432')
DB_NAME = os.getenv('DB_NAME', 'devops_namelist_db') 
DB_USER = os.getenv('DB_USER', 'devops_user')
DB_PASS = os.getenv('DB_PASS', 'devops_pass')

def init_db():
    """Ensure the 'people' table exists before the app starts"""
    conn = None
    attempts = 0
    max_attempts = 30
    
    print(f"Attempting to connect to {DB_HOST} for Name List DB...")
    
    while attempts < max_attempts:
        try:
            conn = psycopg2.connect(
                host=DB_HOST,
                port=DB_PORT,
                database=DB_NAME,
                user=DB_USER,
                password=DB_PASS
            )
            cur = conn.cursor()
            # Create table if it doesn't exist
            cur.execute("""
                CREATE TABLE IF NOT EXISTS people (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            conn.commit()
            cur.close()
            conn.close()
            print("Database 'people' table initialized successfully.")
            return True
        except OperationalError as e:
            attempts += 1
            print(f"Waiting for database... (Attempt {attempts}/{max_attempts}) - {e}")
            time.sleep(2)
            
    raise Exception("Could not connect to database after multiple attempts.")

def get_db_connection():
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )
    return conn

@app.route('/')
def home():
    return "Name List Backend is running!"

@app.route('/api/people', methods=['GET'])
def get_people():
    """Retrieve all people from the database"""
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('SELECT id, name, created_at FROM people;')
    people = cur.fetchall()
    cur.close()
    conn.close()
    
    # ✅ FIXED: Access tuple indices correctly
    result = [
        {
            'id': row, 
            'name': row, 
            'created_at': str(row)
        } 
        for row in people
    ]
    return jsonify(result)

@app.route('/api/people', methods=['POST'])
def add_person():
    """Add a new person to the database"""
    data = request.json
    if not data or 'name' not in data:
        return jsonify({"error": "Person name is required"}), 400
    
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('INSERT INTO people (name) VALUES (%s) RETURNING id;', (data['name'],))
    new_id = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()
    
    # ✅ FIXED: Extract the ID from the tuple
    return jsonify({"id": new_id, "name": data['name']}), 201

if __name__ == '__main__':
    # Initialize DB before starting the server
    init_db()
    app.run(host='0.0.0.0', port=5000)
