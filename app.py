# app.py
from flask import Flask, render_template, request, redirect, url_for, make_response, session, jsonify
from flask_bcrypt import Bcrypt
import os
import datetime
import uuid
import sqlite3
import json
import platform
import socket

app = Flask(__name__)
app.secret_key = os.urandom(24)  # Secret key for session management
bcrypt = Bcrypt(app)

# Database setup
def init_db():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        registration_date TEXT NOT NULL
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS sessions (
        session_id TEXT PRIMARY KEY,
        user_id INTEGER NOT NULL,
        ip_address TEXT NOT NULL,
        user_agent TEXT NOT NULL,
        device_type TEXT NOT NULL,
        login_time TEXT NOT NULL,
        last_activity TEXT NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )
    ''')

    # New table for tracking visitor information
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS visitors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ip_address TEXT NOT NULL,
        user_agent TEXT NOT NULL,
        device_type TEXT NOT NULL,
        operating_system TEXT,
        browser TEXT,
        screen_resolution TEXT,
        language TEXT,
        referrer TEXT,
        visit_time TEXT NOT NULL,
        device_name TEXT,
        additional_info TEXT
    )
    ''')

    conn.commit()
    conn.close()

# Initialize database on startup
init_db()

# Helper function to get device type from user agent
def get_device_type(user_agent):
    if "mobile" in user_agent.lower():
        return "Mobile"
    elif "tablet" in user_agent.lower():
        return "Tablet"
    else:
        return "Desktop"

# Helper function to extract browser info
def get_browser_info(user_agent):
    if "firefox" in user_agent.lower():
        return "Firefox"
    elif "chrome" in user_agent.lower():
        return "Chrome"
    elif "safari" in user_agent.lower():
        return "Safari"
    elif "edge" in user_agent.lower():
        return "Edge"
    elif "opera" in user_agent.lower():
        return "Opera"
    else:
        return "Unknown"

# Helper function to extract OS info
def get_os_info(user_agent):
    if "windows" in user_agent.lower():
        return "Windows"
    elif "mac" in user_agent.lower():
        return "MacOS"
    elif "linux" in user_agent.lower():
        return "Linux"
    elif "android" in user_agent.lower():
        return "Android"
    elif "ios" in user_agent.lower():
        return "iOS"
    else:
        return "Unknown"

@app.route('/')
def hello_world():
    # Collect visitor information
    ip_address = request.remote_addr
    user_agent = request.headers.get('User-Agent', '')
    device_type = get_device_type(user_agent)
    operating_system = get_os_info(user_agent)
    browser = get_browser_info(user_agent)
    language = request.headers.get('Accept-Language', 'Unknown')
    referrer = request.headers.get('Referer', 'Direct')
    visit_time = datetime.datetime.now().isoformat()

    # These would be sent via JavaScript in the actual page
    # For now we set them to placeholders
    screen_resolution = request.args.get('resolution', 'Unknown')
    device_name = request.args.get('device_name', socket.gethostname())
    additional_info = request.args.get('additional_info', '{}')

    # Save to database
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO visitors (
            ip_address, user_agent, device_type, operating_system, browser,
            screen_resolution, language, referrer, visit_time, device_name, additional_info
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        ip_address, user_agent, device_type, operating_system, browser,
        screen_resolution, language, referrer, visit_time, device_name, additional_info
    ))
    conn.commit()
    conn.close()

    # Return the error page with JavaScript to collect more data
    return render_template("error.html")

@app.route('/collect-device-info', methods=['POST'])
def collect_device_info():
    """Endpoint for JavaScript to send more detailed device information"""
    if request.method == 'POST':
        try:
            data = request.get_json()

            # Get the visitor ID from the most recent entry with matching IP
            ip_address = request.remote_addr

            conn = sqlite3.connect('users.db')
            cursor = conn.cursor()

            # Find the most recent visitor entry with this IP
            cursor.execute('''
                SELECT id FROM visitors
                WHERE ip_address = ?
                ORDER BY visit_time DESC LIMIT 1
            ''', (ip_address,))

            visitor_id = cursor.fetchone()

            if visitor_id:
                # Update the record with additional information
                cursor.execute('''
                    UPDATE visitors SET
                    screen_resolution = ?,
                    device_name = ?,
                    additional_info = ?
                    WHERE id = ?
                ''', (
                    data.get('resolution', 'Unknown'),
                    data.get('deviceName', 'Unknown'),
                    json.dumps(data),
                    visitor_id[0]
                ))
                conn.commit()

            conn.close()
            return jsonify({"status": "success"})
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)})

@app.route('/admin/visitors')
def admin_visitors():
    """Admin page to view visitor information"""
    # Check if user is authenticated and has admin rights
    if 'session_id' not in request.cookies:
        return redirect(url_for('login'))

    session_id = request.cookies.get('session_id')

    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()

    # Verify user is admin (in a real app, you'd have a proper role system)
    cursor.execute('''
        SELECT u.username
        FROM sessions s
        JOIN users u ON s.user_id = u.id
        WHERE s.session_id = ?
    ''', (session_id,))

    user = cursor.fetchone()

    if not user:
        conn.close()
        return redirect(url_for('login'))

    # Get visitor data
    cursor.execute('''
        SELECT id, ip_address, device_type, operating_system, browser,
              screen_resolution, visit_time, device_name
        FROM visitors
        ORDER BY visit_time DESC
        LIMIT 100
    ''')

    visitors = cursor.fetchall()
    visitor_list = []

    for visitor in visitors:
        visitor_list.append({
            'id': visitor[0],
            'ip_address': visitor[1],
            'device_type': visitor[2],
            'operating_system': visitor[3],
            'browser': visitor[4],
            'screen_resolution': visitor[5],
            'visit_time': visitor[6],
            'device_name': visitor[7]
        })

    conn.close()

    return render_template('admin_visitors.html', visitors=visitor_list)

@app.route('/admin/visitor/<int:visitor_id>')
def visitor_detail(visitor_id):
    """Detail view for a specific visitor"""
    # Check if user is authenticated and has admin rights
    if 'session_id' not in request.cookies:
        return redirect(url_for('login'))

    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()

    # Get detailed visitor information
    cursor.execute('''
        SELECT * FROM visitors WHERE id = ?
    ''', (visitor_id,))

    visitor = cursor.fetchone()
    conn.close()

    if not visitor:
        return "Visitor not found", 404

    # Convert visitor tuple to dictionary
    visitor_dict = {
        'id': visitor[0],
        'ip_address': visitor[1],
        'user_agent': visitor[2],
        'device_type': visitor[3],
        'operating_system': visitor[4],
        'browser': visitor[5],
        'screen_resolution': visitor[6],
        'language': visitor[7],
        'referrer': visitor[8],
        'visit_time': visitor[9],
        'device_name': visitor[10],
        'additional_info': json.loads(visitor[11]) if visitor[11] and visitor[11] != '{}' else {}
    }

    return render_template('visitor_detail.html', visitor=visitor_dict)

@app.route('/s')
def home():
    if 'session_id' in request.cookies:
        session_id = request.cookies.get('session_id')
        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        cursor.execute('SELECT user_id FROM sessions WHERE session_id = ?', (session_id,))
        result = cursor.fetchone()
        conn.close()

        if result:
            return redirect(url_for('dashboard'))

    return redirect(url_for('login'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        # Basic validation
        if not all([username, email, password, confirm_password]):
            return render_template('signup.html', error="All fields are required")

        if password != confirm_password:
            return render_template('signup.html', error="Passwords do not match")

        # Hash the password
        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')

        try:
            conn = sqlite3.connect('users.db')
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO users (username, email, password, registration_date) VALUES (?, ?, ?, ?)',
                (username, email, hashed_password, datetime.datetime.now().isoformat())
            )
            conn.commit()
            conn.close()
            return redirect(url_for('login', registration_success=True))
        except sqlite3.IntegrityError:
            return render_template('signup.html', error="Username or email already exists")

    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        remember_me = 'remember_me' in request.form

        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        cursor.execute('SELECT id, password FROM users WHERE email = ?', (email,))
        user = cursor.fetchone()

        if user and bcrypt.check_password_hash(user[1], password):
            # Generate a session ID
            session_id = str(uuid.uuid4())
            user_id = user[0]

            # Get client information
            ip_address = request.remote_addr
            user_agent = request.headers.get('User-Agent', '')
            device_type = get_device_type(user_agent)
            current_time = datetime.datetime.now().isoformat()

            # Store session in the database
            cursor.execute(
                'INSERT INTO sessions (session_id, user_id, ip_address, user_agent, device_type, login_time, last_activity) VALUES (?, ?, ?, ?, ?, ?, ?)',
                (session_id, user_id, ip_address, user_agent, device_type, current_time, current_time)
            )
            conn.commit()
            conn.close()

            # Create response and set cookie
            response = make_response(redirect(url_for('dashboard')))

            # Set cookie expiration time
            if remember_me:
                expire_date = datetime.datetime.now() + datetime.timedelta(days=30)
            else:
                expire_date = datetime.datetime.now() + datetime.timedelta(hours=1)

            response.set_cookie('session_id', session_id, expires=expire_date, httponly=True)
            return response
        else:
            conn.close()
            return render_template('login.html', error="Invalid email or password")

    registration_success = request.args.get('registration_success', False)
    return render_template('login.html', registration_success=registration_success)

@app.route('/dashboard')
def dashboard():
    if 'session_id' not in request.cookies:
        return redirect(url_for('login'))

    session_id = request.cookies.get('session_id')

    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()

    # Update last activity time
    current_time = datetime.datetime.now().isoformat()
    cursor.execute('UPDATE sessions SET last_activity = ? WHERE session_id = ?', (current_time, session_id))
    conn.commit()

    # Get user info
    cursor.execute('''
        SELECT u.username, u.email, s.ip_address, s.device_type, s.login_time
        FROM sessions s
        JOIN users u ON s.user_id = u.id
        WHERE s.session_id = ?
    ''', (session_id,))

    user_data = cursor.fetchone()
    conn.close()

    if not user_data:
        response = make_response(redirect(url_for('login')))
        response.delete_cookie('session_id')
        return response

    user_info = {
        'username': user_data[0],
        'email': user_data[1],
        'ip_address': user_data[2],
        'device_type': user_data[3],
        'login_time': user_data[4]
    }

    return render_template('dashboard.html', user=user_info)

@app.route('/logout')
def logout():
    if 'session_id' in request.cookies:
        session_id = request.cookies.get('session_id')

        # Remove session from database
        conn = sqlite3.connect('users.db')
        cursor = conn.cursor()
        cursor.execute('DELETE FROM sessions WHERE session_id = ?', (session_id,))
        conn.commit()
        conn.close()

    response = make_response(redirect(url_for('login')))
    response.delete_cookie('session_id')
    return response

@app.route('/session-info')
def session_info():
    if 'session_id' not in request.cookies:
        return jsonify({"error": "Not logged in"}), 401

    session_id = request.cookies.get('session_id')

    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('''
        SELECT s.ip_address, s.user_agent, s.device_type, s.login_time, s.last_activity, u.username
        FROM sessions s
        JOIN users u ON s.user_id = u.id
        WHERE s.session_id = ?
    ''', (session_id,))

    session_data = cursor.fetchone()
    conn.close()

    if not session_data:
        return jsonify({"error": "Invalid session"}), 401

    return jsonify({
        "ip_address": session_data[0],
        "user_agent": session_data[1],
        "device_type": session_data[2],
        "login_time": session_data[3],
        "last_activity": session_data[4],
        "username": session_data[5]
    })

if __name__ == '__main__':
    app.run(debug=True)

