from flask import Flask, render_template
from flask_mysqldb import MySQL
from dotenv import load_dotenv
import os
import time

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Configure DB from .env
app.config['MYSQL_HOST'] = os.getenv('MYSQL_HOST')
app.config['MYSQL_USER'] = os.getenv('MYSQL_USER')
app.config['MYSQL_PASSWORD'] = os.getenv('MYSQL_PASSWORD')
app.config['MYSQL_DB'] = os.getenv('MYSQL_DB')

mysql = MySQL(app)

def create_table():
    cur = mysql.connection.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100),
            price DECIMAL(10, 2),
            image TEXT
        )
    ''')
    mysql.connection.commit()

    # Insert sample data only if table is empty
    cur.execute("SELECT COUNT(*) FROM products")
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO products (name, price, image) VALUES (%s, %s, %s)", 
                    ("Laptop", 2000, "https://www.apple.com/v/macbook-pro/specs/a/images/specs/16-inch/macbook_pro_16_inch__ea6m77f758eq_large.jpg"))
        cur.execute("INSERT INTO products (name, price, image) VALUES (%s, %s, %s)", 
                    ("Phone", 1000, "https://rukmini1.flixcart.com/image/300/300/xif0q/mobile/8/w/5/-original-imah4jyfwr3bfjbg.jpeg"))
        cur.execute("INSERT INTO products (name, price, image) VALUES (%s, %s, %s)", 
                    ("Headphones", 700, "https://m.media-amazon.com/images/I/71n0hFVzhjL._SX679_.jpg"))
        cur.execute("INSERT INTO products (name, price, image) VALUES (%s, %s, %s)", 
                    ("Monitor", 1950, "https://m.media-amazon.com/images/I/715OqdQG2LL._SX679_.jpg"))
        mysql.connection.commit()
    
    cur.close()

@app.route('/products')
@app.route('/products/')
def products():
    cur = mysql.connection.cursor()
    cur.execute("SELECT name, price, image FROM products")
    product_list = [
        {'name': name, 'price': price, 'image': image}
        for name, price, image in cur.fetchall()
    ]
    cur.close()
    return render_template('products.html', products=product_list)

if __name__ == '__main__':
    with app.app_context():
        # Optional: wait for DB if running in Docker
        for i in range(5):
            try:
                create_table()
                break
            except Exception as e:
                print(f"Database not ready, retrying... ({e})")
                time.sleep(3)

    app.run(host='0.0.0.0', port=5002)
