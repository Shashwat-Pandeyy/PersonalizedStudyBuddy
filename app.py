from flask import Flask, request, render_template, jsonify, redirect, url_for, session, flash
from syllabus_reader import extract_text_from_pdf
from image_reader import extract_text_from_image
from study_planner import extract_topics, generate_study_plan
from question_generator import generate_questions_from_text, generate_mcq_from_text
from progress_tracker import save_mistake, view_progress
import os  # For file handling

app = Flask(__name__)
app.secret_key = 'a_very_secure_random_key_2023!@#'  # Updated to a more secure value; change this in production

# Simple in-memory user store for demo purposes
users = {}

# Dashboard route (renders index.html, but only for logged-in users)
@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'):
        flash('You need to log in first.')
        return redirect(url_for('root'))  # Redirect to root (login page)
    return render_template('index.html')  # This is the main page for logged-in users

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if not username or not password:
            flash('Please enter both username and password.')
            return render_template('signup.html', error='Please enter both username and password.')
        if username in users:
            flash('Username already exists.')
            return render_template('signup.html', error='Username already exists.')
        users[username] = password  # In production, hash the password
        flash('Account created successfully! Please log in.')
        return redirect(url_for('root'))  # Redirect to root (login page) after signup
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username in users and users[username] == password:  # In production, verify hashed password
            session['logged_in'] = True
            session['username'] = username
            flash('Logged in successfully!')
            return redirect(url_for('dashboard'))  # Redirect to dashboard after login
        else:
            flash('Invalid credentials!')
            return render_template('login.html', error='Invalid credentials!')
    return render_template('login.html')

# Root route: Directly renders login page for unauthenticated users
@app.route('/')
def root():
    print("Accessing root: Rendering login page for unauthenticated user")  # Debugging print statement
    if session.get('logged_in'):
        return redirect(url_for('dashboard'))  # If logged in, go to dashboard
    else:
        return render_template('login.html')  # Directly render login page

@app.route('/upload', methods=['POST'])
def upload():
    if not session.get('logged_in'):
        flash('You need to log in first.')
        return redirect(url_for('root'))  # Redirect to login if not authenticated
    try:
        if 'pdf' in request.files and request.files['pdf'].filename != '':
            file = request.files['pdf']
            file_path = os.path.join('uploads', 'syllabus.pdf')
            os.makedirs('uploads', exist_ok=True)
            file.save(file_path)
            text, error = extract_text_from_pdf(file_path)
        elif 'image' in request.files and request.files['image'].filename != '':
            file = request.files['image']
            file_path = os.path.join('uploads', 'syllabus_image.png')
            os.makedirs('uploads', exist_ok=True)
            file.save(file_path)
            text, error = extract_text_from_image(file_path)
        else:
            flash('No file selected')
            return redirect(url_for('dashboard', error='No file selected'))
        
        if error:
            flash(f'Error processing file: {error}')
            return redirect(url_for('dashboard', error=error))
        
        topics = extract_topics(text)
        mistakes = view_progress()
        if not isinstance(mistakes, dict):
            mistakes = {}
        sorted_topics = sorted(topics, key=lambda t: -mistakes.get(t, 0))
        plan = generate_study_plan(sorted_topics)
        return render_template('plan.html', plan=plan, topics=sorted_topics)
    except Exception as e:
        flash(f'An error occurred: {str(e)}')
        return redirect(url_for('dashboard', error=str(e)))

@app.route('/quiz', methods=['POST'])
def quiz():
    if not session.get('logged_in'):
        return jsonify({'error': 'You need to log in first.'}), 401
    try:
        topic = request.form.get('topic')
        if not topic:
            return jsonify({'error': 'No topic provided'}), 400
        questions = generate_questions_from_text(topic)
        return jsonify({'questions': questions})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/submit_answer', methods=['POST'])
def submit_answer():
    if not session.get('logged_in'):
        return jsonify({'error': 'You need to log in first.'}), 401
    try:
        topic = request.form.get('topic')
        correct = request.form.get('correct') == 'true'
        if not correct and topic:
            save_mistake(topic)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/progress', methods=['GET'])
def progress():
    if not session.get('logged_in'):
        flash('You need to log in first.')
        return redirect(url_for('root'))
    try:
        mistakes = view_progress()
        return render_template('progress.html', mistakes=mistakes)
    except Exception as e:
        return render_template('progress.html', error=str(e))

@app.route('/quiz_session/<topic>')
def quiz_session(topic):
    if not session.get('logged_in'):
        flash('You need to log in first.')
        return redirect(url_for('root'))
    try:
        questions = generate_mcq_from_text(topic)
        return render_template('quiz_session.html', topic=topic, questions=questions)
    except Exception as e:
        return render_template('quiz_session.html', topic=topic, error=str(e))

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.')
    return redirect(url_for('root'))

if __name__ == '__main__':
    app.run(debug=True)
