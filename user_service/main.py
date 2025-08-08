from flask import Flask, request, jsonify, render_template, redirect, url_for
from flask_mysqldb import MySQL
from dotenv import load_dotenv
import os
import time
import MySQLdb
import logging



load_dotenv()
app = Flask(__name__)
app.logger.setLevel(logging.INFO)
app.config['MYSQL_HOST'] = os.getenv('MYSQL_HOST', 'db')
app.config['MYSQL_USER'] = os.getenv('MYSQL_USER', 'root')
app.config['MYSQL_PASSWORD'] = os.getenv('MYSQL_PASSWORD', 'password')
app.config['MYSQL_DB'] = os.getenv('MYSQL_DB', 'devops')
app.logger.info("This is a test log - does it show up?")


mysql = MySQL(app)

def ensure_users_table(max_retries=20, delay=2):
    """Wait for MySQL to be ready and ensure the users table exists."""
    for attempt in range(1, max_retries + 1):
        try:
            cur = mysql.connection.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(100) NOT NULL UNIQUE,
                    password VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            mysql.connection.commit()
            cur.close()
            app.logger.info("✅ 'users' table is ready.")
            return
        except MySQLdb.OperationalError as e:
            app.logger.warning(f"⏳ DB not ready (attempt {attempt}): {e}")
            time.sleep(delay)
        except Exception as e:
            app.logger.exception(f"❌ Unexpected error ensuring schema: {e}")
            time.sleep(delay)
    raise RuntimeError("DB never became ready to ensure schema.")

# Ensure the users table exists at startup
with app.app_context():
    ensure_users_table()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html')
    name = request.form['name']
    email = request.form['email']
    password = request.form['password']  # TODO: hash me!
    try:
        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)", (name, email, password))
        mysql.connection.commit()
        cur.close()
        app.logger.info(f"User registered successfully: {email} ({name})")
        return redirect(url_for('login'))
    except MySQLdb.IntegrityError as e:
        app.logger.warning(f"Registration failed for email '{email}': {e}")
        return render_template('register.html', error="Email already registered.")
    except Exception as e:
        app.logger.exception(f"Unexpected error during registration for email '{email}': {e}")
        return render_template('register.html', error="An error occurred. Please try again.")

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template('login.html')
    email = request.form['email']
    password = request.form['password']
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = cur.fetchone()
        cur.close()
        if user:
            app.logger.info(f"User logged in successfully: {email}")
            return jsonify({'message': 'Login successful'})
        else:
            app.logger.warning(f"Login failed for user: {email}")
            return jsonify({'message': 'Invalid credentials'}), 401
    except Exception as e:
        app.logger.exception(f"Unexpected error during login for email '{email}': {e}")
        return jsonify({'message': 'Internal server error'}), 500

if __name__ == '__main__':
    # Also safe to do it explicitly at boot:
    with app.app_context():
        ensure_users_table()
    app.run(host='0.0.0.0', port=5001)
