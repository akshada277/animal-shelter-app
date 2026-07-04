from flask import Flask, render_template
import mysql.connector

app = Flask(__name__)

# MySQL Database Connection
def get_db_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Root777@",
        database="animal_shelter_db"
    )
    return conn

# Home Page Route
@app.route('/')
def home():
    conn = get_db_connection()
    return render_template('newone.html')

# Run Flask App
if __name__ == '__main__':
    app.run(debug=True)