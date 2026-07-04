from flask import Flask, render_template, request, redirect, url_for, jsonify, session, flash
import mysql.connector
import os
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

# --- App Configuration ---
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.secret_key = "your_secret_key"   # required for session + flash messages

# --- Database Connection Function ---
def get_db_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Anuja@2005",
        database="animal_shelter_db"
    )
    return conn

# ==========================
# USER LOGIN / REGISTER SYSTEM
# ==========================

# --- Register Page ---
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        hashed_password = generate_password_hash(password)

        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
                           (username, email, hashed_password))
            conn.commit()
            cursor.close()
            conn.close()
            flash("Registration successful! Please log in.", "success")
            return redirect(url_for('login'))
        except Exception as e:
            flash(f"Error: {e}", "danger")
            return redirect(url_for('register'))

    return render_template('register.html')

# --- Login Page ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash("Login successful!", "success")
            return redirect(url_for('home'))
        else:
            flash("Invalid email or password!", "danger")
            return redirect(url_for('login'))

    return render_template('login.html')

# --- Logout ---
@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('home'))

# ==========================
# EXISTING ROUTES
# ==========================

@app.route('/')
def home():
    return render_template('newone.html')

@app.route('/vet-support')
def vet_support():
    return render_template('vet-support.html')

@app.route('/api/submit_vet_support', methods=['POST'])
def submit_vet_support():
    if request.method == 'POST':
        try:
            name = request.form['name']
            email = request.form['email']
            phone = request.form['phone']
            vet_name = request.form['vet_name']
            description = request.form['description']

            conn = get_db_connection()
            cursor = conn.cursor()
            sql = "INSERT INTO vet_support_requests (name, email, phone, vet_name, description) VALUES (%s, %s, %s, %s, %s)"
            values = (name, email, phone, vet_name, description)
            cursor.execute(sql, values)
            conn.commit()
            cursor.close()
            conn.close()
            return jsonify({'status': 'success'})
        except Exception as e:
            print(f"Error: {e}")
            return jsonify({'status': 'failed', 'message': str(e)})

@app.route('/volunteer')
def volunteer():
    return render_template('volunteers.html')

@app.route('/api/submit_volunteer', methods=['POST'])
def submit_volunteer():
    if request.method == 'POST':
        try:
            full_name = request.form['full_name']
            email = request.form['email']
            phone = request.form['phone']
            reason_to_volunteer = request.form['reason_to_volunteer']

            conn = get_db_connection()
            cursor = conn.cursor()
            sql = "INSERT INTO volunteers (full_name, email, phone, reason_to_volunteer) VALUES (%s, %s, %s, %s)"
            values = (full_name, email, phone, reason_to_volunteer)
            cursor.execute(sql, values)
            conn.commit()
            cursor.close()
            conn.close()
            return jsonify({'status': 'success'})
        except Exception as e:
            print(f"Error: {e}")
            return jsonify({'status': 'failed', 'message': str(e)})

@app.route('/lost_and_found')
def lost_and_found():
    reports = []
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM lost_animals ORDER BY date_reported DESC")
        reports = cursor.fetchall()
    except Exception as e:
        print(f"Error fetching data: {e}")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
    return render_template('lost_and_found.html', reports=reports)

@app.route('/api/submit_report', methods=['POST'])
def submit_report():
    conn = None
    cursor = None
    try:
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        location = request.form['location']
        date = request.form['date']
        description = request.form['description']

        image_filename = None
        if 'image' in request.files:
            file = request.files['image']
            if file.filename != '':
                image_filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], image_filename))

        conn = get_db_connection()
        cursor = conn.cursor()
        sql = """
        INSERT INTO lost_animals (name, email, phone, location, date, description, image_filename)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        values = (name, email, phone, location, date, description, image_filename)
        cursor.execute(sql, values)
        conn.commit()
        return jsonify({'status': 'success'})
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'status': 'error', 'message': str(e)})
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

@app.route('/blog')
def blog():
    conn = None
    cursor = None
    blog_posts = []
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM blog_animal_list ORDER BY date_submitted DESC")
        blog_posts = cursor.fetchall()
    except Exception as e:
        print(f"Error fetching blog data: {e}")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
    return render_template('blog.html', blog_posts=blog_posts)

@app.route('/api/submit_blog_post', methods=['POST'])
def submit_blog_post():
    conn = None
    cursor = None
    try:
        title = request.form['title']
        description = request.form['description']

        image_filename = None
        if 'image' in request.files:
            file = request.files['image']
            if file.filename != '':
                image_filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], image_filename))

        conn = get_db_connection()
        cursor = conn.cursor()
        sql = """
        INSERT INTO blog_animal_list (title, description, image_filename)
        VALUES (%s, %s, %s)
        """
        values = (title, description, image_filename)
        cursor.execute(sql, values)
        conn.commit()
        return jsonify({'status': 'success'})
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'status': 'error', 'message': str(e)})
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

@app.route('/health_tracker')
def health_tracker():
    conn = None
    cursor = None
    pet_records = []
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM pet_health_records ORDER BY date_submitted DESC")
        pet_records = cursor.fetchall()
    except Exception as e:
        print(f"Error fetching health records: {e}")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()
    return render_template('health_tracker.html', pet_records=pet_records)

@app.route('/api/submit_pet_record', methods=['POST'])
def submit_pet_record():
    conn = None
    cursor = None
    try:
        name = request.form['name']
        pet_type = request.form['type']
        age = request.form['age']
        description = request.form['description']

        image_filename = None
        if 'image' in request.files:
            file = request.files['image']
            if file.filename != '':
                image_filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], image_filename))

        conn = get_db_connection()
        cursor = conn.cursor()
        sql = """
        INSERT INTO pet_health_records (name, type, age, description, image_filename)
        VALUES (%s, %s, %s, %s, %s)
        """
        values = (name, pet_type, age, description, image_filename)
        cursor.execute(sql, values)
        conn.commit()
        return jsonify({'status': 'success'})
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({'status': 'error', 'message': str(e)})
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

@app.route('/legal_help')
def legal_help():
    return render_template('legal_help.html')

@app.route('/api/submit_legal_help', methods=['POST'])
def submit_legal_help():
    conn = None
    cursor = None
    try:
        name = request.form['name']
        email = request.form['email']
        location = request.form['location']
        description = request.form['description']

        conn = get_db_connection()
        cursor = conn.cursor()
        sql = """
        INSERT INTO legal_help_animal (name, email, location, description)
        VALUES (%s, %s, %s, %s)
        """
        values = (name, email, location, description)
        cursor.execute(sql, values)
        conn.commit()
        return jsonify({'status': 'success', 'message': 'Legal help request submitted successfully!'})
    except Exception as e:
        print(f"Error submitting legal help request: {e}")
        return jsonify({'status': 'error', 'message': str(e)})
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

@app.route('/emergency')
def emergency():
    return render_template('emergency.html')

@app.route('/api/submit_emergency_request', methods=['POST'])
def submit_emergency_request():
    conn = None
    cursor = None
    try:
        name = request.form.get('name')
        contact_number = request.form.get('contact_number')
        email = request.form.get('email')
        vet_email = request.form.get('vet_email')
        description = request.form.get('description')

        conn = get_db_connection()
        if conn is None:
            return jsonify({'status': 'error', 'message': 'Database connection failed.'})
        
        cursor = conn.cursor()
        sql = """
        INSERT INTO emergency_help_requests (name, contact_number, email, vet_email, description)
        VALUES (%s, %s, %s, %s, %s)
        """
        values = (name, contact_number, email, vet_email, description)
        cursor.execute(sql, values)
        conn.commit()
        return jsonify({'status': 'success', 'message': 'Emergency request submitted successfully!'})
    except Exception as e:
        print(f"Error submitting emergency help request: {e}")
        return jsonify({'status': 'error', 'message': str(e)})
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

@app.route('/report-dead')
def report_dead():
    return render_template('report-dead.html')

@app.route('/api/submit_dead_report', methods=['POST'])
def submit_dead_report():
    conn = None
    cursor = None
    try:
        name = request.form.get('name')
        email = request.form.get('reporting_email')
        phone_number = request.form.get('phone_number')
        location = request.form.get('location')
        description = request.form.get('description')
        
        image_filename = None
        if 'picture' in request.files:
            file = request.files['picture']
            if file.filename != '':
                image_filename = secure_filename(file.filename)
                os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], image_filename))

        conn = get_db_connection()
        if conn is None:
            return jsonify({'status': 'error', 'message': 'Database connection failed.'})
        
        cursor = conn.cursor()
        sql = """
        INSERT INTO dead_animal_reports (name, email, phone_number, location, description, image_filename)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        values = (name, email, phone_number, location, description, image_filename)
        cursor.execute(sql, values)
        conn.commit()
        return jsonify({'status': 'success', 'message': 'Dead animal report submitted successfully!'})
    except Exception as e:
        print(f"Error submitting dead animal report: {e}")
        return jsonify({'status': 'error', 'message': str(e)})
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

@app.route('/adoption')
def adoption():
    return render_template('adoption.html')

@app.route('/donation')
def donation():
    return render_template('donation.html')

# --- Main block to run the application ---
if __name__ == '__main__':
    app.run(debug=True)

