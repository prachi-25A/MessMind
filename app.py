import datetime, pickle, json, os, re, joblib
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from pathlib import Path

# Import chatbot engine
from chatbot.chatbot_engine import MessChatbot

app = Flask(__name__, template_folder='.', static_folder='static')
app.secret_key = 'messmind_secret_key_2024'

stats = {
    "Breakfast": {"eating": 0, "skipping": 0},
    "Lunch": {"eating": 0, "skipping": 0},
    "Dinner": {"eating": 0, "skipping": 0}
}

prediction_history = []
USERS_FILE = 'users.json'
STUDENT_ID_PATTERN = re.compile(r'^\d{7,12}$')

# Load or create users database
def load_users():
    try:
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, 'r') as f:
                content = f.read().strip()
                if content:
                    return json.loads(content)
        return {}
    except Exception as e:
        print(f"Error loading users: {e}")
        return {}

def save_users(users):
    try:
        with open(USERS_FILE, 'w') as f:
            json.dump(users, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving users: {e}")
        return False

users_db = load_users()
print(f"Loaded users: {list(users_db.keys())}")

def is_valid_student_id(user_id):
    return bool(STUDENT_ID_PATTERN.match(user_id))

def active_user_has_role(required_role):
    global users_db
    user_id = session.get('user_id')
    if not user_id:
        return False

    users_db = load_users()
    user = users_db.get(user_id)
    if not user or user.get('role') != required_role:
        session.clear()
        return False

    session['user_role'] = user['role']
    session['full_name'] = user['full_name']
    return True

MENU = {
    0: {"Breakfast": "Gobhi Prantha + Curd", "Lunch": "Rajma Rice + Rotti", "Dinner": "Aloo Gobhi + Moong Dal", "Sweet": "Jimjam Biscuit"},
    1: {"Breakfast": "Aloo Prantha + Curd", "Lunch": "Black channe Rice + Rotti", "Dinner": "Sarso ka Saag + Chana Dal", "Sweet": "Munch"},
    2: {"Breakfast": "Macaroni/Sandwich", "Lunch": "Fried Rice + Mah Dal", "Dinner": "Paneer Bhurji + Moong Dal", "Sweet": "Chamcham"},
    3: {"Breakfast": "Methi Prantha + Curd", "Lunch": "Aloo Matar + Dahi + Rice", "Dinner": "Chana Masala + Curd", "Sweet": "Dairy milk"},
    4: {"Breakfast": "Bread Pakoda/Poha", "Lunch": "Channa Dal + Bhujiya + Rice", "Dinner": "Cheese Chilli + Moong Dal", "Sweet": "Jalebi"},
    5: {"Breakfast": "Aloo Prantha + Curd", "Lunch": "Dal Makhni + Rice", "Dinner": "Aloo Matar Gajar + Masar Dal", "Sweet": "Halwa"},
    6: {"Breakfast": "Paneer Pyaaz Prantha", "Lunch": "Pudi + White channe", "Dinner": "Aloo Sabji + Rice", "Sweet": "Dark Fantasy"}
}

# Model loading logic remains same
try:
    with open('mess_model.pkl', 'rb') as f:
        m_data = pickle.load(f)
        model, le_meal = m_data['model'], m_data['le_meal']
except:
    model, le_meal = None, None

# =====================================================
# AI/ML MODEL LOADING - SENTIMENT & CATEGORY ANALYSIS
# =====================================================

sentiment_model = None
sentiment_vectorizer = None
category_model = None
category_vectorizer = None

def load_ml_models():
    """Load pre-trained sentiment and category models"""
    global sentiment_model, sentiment_vectorizer, category_model, category_vectorizer
    
    models_dir = Path('models')
    
    try:
        if (models_dir / 'sentiment_model.pkl').exists():
            sentiment_model = joblib.load(str(models_dir / 'sentiment_model.pkl'))
            sentiment_vectorizer = joblib.load(str(models_dir / 'sentiment_vectorizer.pkl'))
            print("✓ Sentiment model loaded successfully")
        else:
            print("⚠ Sentiment model not found. Train the model using: python train_sentiment_model.py")
    except Exception as e:
        print(f"✗ Error loading sentiment model: {e}")
    
    try:
        if (models_dir / 'category_model.pkl').exists():
            category_model = joblib.load(str(models_dir / 'category_model.pkl'))
            category_vectorizer = joblib.load(str(models_dir / 'category_vectorizer.pkl'))
            print("✓ Category model loaded successfully")
        else:
            print("⚠ Category model not found. Train the model using: python train_sentiment_model.py")
    except Exception as e:
        print(f"✗ Error loading category model: {e}")

def predict_sentiment(text):
    """Predict sentiment of complaint text"""
    if not sentiment_model or not sentiment_vectorizer:
        return 'Unknown'
    
    try:
        vectorized = sentiment_vectorizer.transform([text])
        prediction = sentiment_model.predict(vectorized)[0]
        return prediction
    except:
        return 'Unknown'

def predict_category(text):
    """Predict category of complaint text"""
    if not category_model or not category_vectorizer:
        return 'Other'
    
    try:
        vectorized = category_vectorizer.transform([text])
        prediction = category_model.predict(vectorized)[0]
        return prediction
    except:
        return 'Other'

# Load ML models on startup
load_ml_models()

@app.route('/')
def index():
    if 'user_id' in session:
        if session.get('user_role') == 'student':
            return redirect(url_for('student_portal'))
        else:
            return redirect(url_for('manager_dashboard'))
    return redirect(url_for('login'))

@app.route('/login')
def login():
    if 'user_id' in session:
        if session.get('user_role') == 'student':
            return redirect(url_for('student_portal'))
        else:
            return redirect(url_for('manager_dashboard'))
    return render_template('login.html')

@app.route('/register', methods=['POST'])
def register():
    global users_db
    data = request.json
    full_name = data.get('full_name', '').strip()
    user_id = data.get('user_id', '').strip()
    password = data.get('password', '').strip()
    user_role = data.get('user_role', 'student').strip()
    org_name = data.get('org_name', '').strip()
    
    print(f"Registration attempt - User ID: {user_id}, Role: {user_role}, Org: {org_name}")
    
    # Validation
    if not full_name:
        return jsonify({'success': False, 'message': 'Full name cannot be empty'}), 400
    
    if not user_id:
        return jsonify({'success': False, 'message': 'User ID cannot be empty'}), 400
    
    if not password:
        return jsonify({'success': False, 'message': 'Password cannot be empty'}), 400
    
    if len(password) < 4:
        return jsonify({'success': False, 'message': 'Password must be at least 4 characters'}), 400

    if user_role not in ('student', 'manager'):
        return jsonify({'success': False, 'message': 'Invalid account role'}), 400

    if user_role == 'student' and not is_valid_student_id(user_id):
        return jsonify({'success': False, 'message': 'Student account requires a valid ID card / roll number'}), 400

    if user_role == 'manager' and not org_name:
        return jsonify({'success': False, 'message': 'Organization name is required for manager accounts'}), 400
    
    # Reload to get latest users
    users_db = load_users()
    
    if user_id in users_db:
        return jsonify({'success': False, 'message': 'User ID already exists. Please choose a different one'}), 400
    
    # Store user
    users_db[user_id] = {
        'full_name': full_name,
        'password': generate_password_hash(password),
        'role': user_role,
        'organization': org_name if user_role == 'manager' else ''
    }
    
    if save_users(users_db):
        print(f"Registration successful - User ID: {user_id}")
        return jsonify({
            'success': True,
            'message': 'Registration successful! Please login.',
            'user_id': user_id,
            'role': user_role
        })
    else:
        return jsonify({'success': False, 'message': 'Error saving user. Please try again.'}), 500

@app.route('/auth_login', methods=['POST'])
def auth_login():
    global users_db
    data = request.json
    user_id = data.get('user_id', '').strip()
    password = data.get('password', '').strip()
    role_check = data.get('role_check', '').strip()
    
    print(f"Login attempt - User ID: {user_id}")
    
    # Strict validation
    if not user_id:
        return jsonify({'success': False, 'message': 'User ID cannot be empty'}), 400
    
    if not password:
        return jsonify({'success': False, 'message': 'Password cannot be empty'}), 400

    if role_check not in ('student', 'manager'):
        return jsonify({'success': False, 'message': 'Please select Student or Manager login'}), 400
    
    # Reload users to get latest data
    users_db = load_users()
    print(f"Available users in DB: {list(users_db.keys())}")
    
    if user_id not in users_db:
        print(f"User not found: {user_id}")
        return jsonify({'success': False, 'message': 'Invalid User ID or Password'}), 401
    
    user = users_db[user_id]

    if user.get('role') != role_check:
        print(f"Role mismatch for user: {user_id}")
        return jsonify({'success': False, 'message': f'This ID is not registered as a {role_check} account'}), 403

    if role_check == 'student' and not is_valid_student_id(user_id):
        return jsonify({'success': False, 'message': 'Student login requires a valid ID card / roll number'}), 403
    
    if not check_password_hash(user['password'], password):
        print(f"Password mismatch for user: {user_id}")
        return jsonify({'success': False, 'message': 'Invalid User ID or Password'}), 401
    
    # Set session
    session['user_id'] = user_id
    session['user_role'] = user['role']
    session['full_name'] = user['full_name']
    session.permanent = True
    
    print(f"Login successful - User ID: {user_id}, Role: {user['role']}")
    
    return jsonify({
        'success': True,
        'redirect': url_for('student_portal') if user['role'] == 'student' else url_for('manager_dashboard')
    })

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/student')
def student_portal():
    if not active_user_has_role('student'):
        return redirect(url_for('login'))
    day_idx = datetime.datetime.now().weekday()
    return render_template('student.html', menu=MENU.get(day_idx, MENU[0]), full_name=session.get('full_name'))

@app.route('/manager')
def manager_dashboard():
    if not active_user_has_role('manager'):
        return redirect(url_for('login'))
    total_live = sum(m["eating"] for m in stats.values())
    return render_template('index.html', live=total_live, full_menu=MENU, full_name=session.get('full_name'))
@app.route('/manager_polls')
def manager_polls():
    if not active_user_has_role('manager'):
        return redirect(url_for('login'))

    return render_template('manager_polls.html', full_name=session.get('full_name'))

@app.route('/manager_donate')
def manager_donate():
    if not active_user_has_role('manager'):
        return redirect(url_for('login'))

    return render_template('manager_donate.html', full_name=session.get('full_name'))

@app.route('/manager_notifications')
def manager_notifications():
    if not active_user_has_role('manager'):
        return redirect(url_for('login'))

    return render_template('manager_notifications.html', full_name=session.get('full_name'))

@app.route('/predict', methods=['POST'])
def predict():
    if not active_user_has_role('manager'):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403

    req = request.json
    m_enc = le_meal.transform([req['meal']])[0]
    feat = [[int(req['day']), m_enc, 0, 0, int(req['pop'])]]
    res = int(model.predict(feat)[0] * 1.05)
    
    entry = {
        "time": datetime.datetime.now().strftime("%I:%M %p"),
        "meal": req['meal'],
        "predicted": res,
        "verified": stats[req['meal']]["eating"]
    }
    prediction_history.append(entry)
    return jsonify({'plates': res, 'verified': stats[req['meal']]["eating"], 'history': prediction_history})

@app.route('/submit_attendance', methods=['POST'])
def submit_attendance():
    if not active_user_has_role('student'):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403

    data = request.json
    meal, status = data.get('meal'), data.get('status')
    if meal in stats:
        stats[meal][status] += 1
        return jsonify({"success": True})
    return jsonify({"success": False}), 400

@app.route('/menu')
def menu_page():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('menu.html', full_menu=MENU, full_name=session.get('full_name'), user_role=session.get('user_role'))

# Complaints and Feedback
COMPLAINTS_FILE = 'complaints.json'

def load_complaints():
    try:
        if os.path.exists(COMPLAINTS_FILE):
            with open(COMPLAINTS_FILE, 'r') as f:
                content = f.read().strip()
                if content:
                    return json.loads(content)
        return []
    except:
        return []

def save_complaints(complaints):
    try:
        with open(COMPLAINTS_FILE, 'w') as f:
            json.dump(complaints, f, indent=2)
        return True
    except:
        return False

# Messages System
MESSAGES_FILE = 'messages.json'

def load_messages():
    try:
        if os.path.exists(MESSAGES_FILE):
            with open(MESSAGES_FILE, 'r') as f:
                content = f.read().strip()
                if content:
                    return json.loads(content)
        return []
    except:
        return []

def save_messages(messages):
    try:
        with open(MESSAGES_FILE, 'w') as f:
            json.dump(messages, f, indent=2)
        return True
    except:
        return False

@app.route('/complaints')
def complaints_page():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('complaints.html', full_name=session.get('full_name'), user_role=session.get('user_role'))

@app.route('/submit_complaint', methods=['POST'])
def submit_complaint():
    if not active_user_has_role('student'):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    data = request.json
    complaint_type = data.get('type', '').strip()
    description = data.get('description', '').strip()
    
    if not complaint_type or not description:
        return jsonify({'success': False, 'message': 'All fields are required'}), 400
    
    # =====================================================
    # AI PREDICTION: Get sentiment and category
    # =====================================================
    sentiment = predict_sentiment(description)
    category = predict_category(description)
    
    complaints = load_complaints()
    complaint = {
        'user_id': session['user_id'],
        'user_name': session['full_name'],
        'type': complaint_type,
        'text': description,  # Changed from 'description' to 'text'
        'description': description,  # Keep for backward compatibility
        'sentiment': sentiment,  # AI Prediction
        'category': category,    # AI Prediction
        'timestamp': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    complaints.append(complaint)
    
    if save_complaints(complaints):
        return jsonify({
            'success': True,
            'message': 'Complaint submitted successfully',
            'sentiment': sentiment,
            'category': category
        })
    return jsonify({'success': False, 'message': 'Error saving complaint'}), 500

@app.route('/get_complaints')
def get_complaints():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    complaints = load_complaints()
    return jsonify({'success': True, 'complaints': complaints})

@app.route('/send_message', methods=['POST'])
def send_message():
    if not active_user_has_role('manager'):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    data = request.json
    message_text = data.get('message', '').strip()
    
    if not message_text:
        return jsonify({'success': False, 'message': 'Message cannot be empty'}), 400
    
    messages = load_messages()
    message = {
        'id': len(messages) + 1,
        'sender': session['full_name'],
        'message': message_text,
        'timestamp': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    messages.append(message)
    
    if save_messages(messages):
        return jsonify({'success': True, 'message': 'Message sent successfully'})
    return jsonify({'success': False, 'message': 'Error sending message'}), 500

@app.route('/get_messages')
def get_messages():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    messages = load_messages()
    # Return latest 10 messages
    recent_messages = sorted(messages, key=lambda x: x['timestamp'], reverse=True)[:10]
    return jsonify({'success': True, 'messages': recent_messages})

# Polls for Dish Voting
POLLS_FILE = 'polls.json'

def load_polls():
    try:
        if os.path.exists(POLLS_FILE):
            with open(POLLS_FILE, 'r') as f:
                content = f.read().strip()
                if content:
                    return json.loads(content)
        return {}
    except:
        return {}

def save_polls(polls):
    try:
        with open(POLLS_FILE, 'w') as f:
            json.dump(polls, f, indent=2)
        return True
    except:
        return False

@app.route('/polls')
def polls_page():
    if not active_user_has_role('student'):
        return redirect(url_for('login'))
    return render_template('polls.html', full_name=session.get('full_name'))

@app.route('/get_polls')
def get_polls():
    if not active_user_has_role('student'):
        return jsonify({'success': False}), 403
    
    polls = load_polls()
    user_votes = load_user_votes()
    
    return jsonify({
        'success': True,
        'polls': polls,
        'user_votes': user_votes.get(session['user_id'], {})
    })

VOTES_FILE = 'votes.json'

def load_user_votes():
    try:
        if os.path.exists(VOTES_FILE):
            with open(VOTES_FILE, 'r') as f:
                content = f.read().strip()
                if content:
                    return json.loads(content)
        return {}
    except:
        return {}

def save_user_votes(votes):
    try:
        with open(VOTES_FILE, 'w') as f:
            json.dump(votes, f, indent=2)
        return True
    except:
        return False

@app.route('/submit_vote', methods=['POST'])
def submit_vote():
    if not active_user_has_role('student'):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    data = request.get_json(silent=True) or {}
    dish_name = data.get('dish_name', '').strip()
    
    if not dish_name:
        return jsonify({'success': False, 'message': 'Dish name required'}), 400
    
    polls = load_polls()
    user_votes = load_user_votes()
    user_id = session['user_id']

    # 🔴 NEW: Track if dish is newly suggested
    is_new = False
    if dish_name not in polls:
        polls[dish_name] = {'votes': 0, 'voters': []}
        is_new = True
    
    # Initialize user votes if not exists
    if user_id not in user_votes:
        user_votes[user_id] = {}
    
    # Check if user already voted
    if dish_name in user_votes[user_id]:
        return jsonify({'success': False, 'message': 'You already voted for this dish'}), 400
    
    # Add vote
    polls[dish_name]['votes'] += 1
    polls[dish_name]['voters'].append(user_id)
    user_votes[user_id][dish_name] = True
    
    save_polls(polls)
    save_user_votes(user_votes)

    # 🔴 NEW: SAVE ACTIVITY (THIS IS THE MAIN FEATURE)
    activity = load_poll_activity()

    activity.append({
        'dish': dish_name,
        'action': 'suggested' if is_new else 'voted',
        'student': session.get('full_name'),
        'time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

    save_poll_activity(activity)

    return jsonify({'success': True, 'message': 'Vote submitted successfully'})
@app.route('/get_poll_results')
def get_poll_results():
    if 'user_id' not in session:
        return jsonify({'success': False}), 401
    
    polls = load_polls()
    # Sort by votes
    sorted_polls = sorted(polls.items(), key=lambda x: x[1]['votes'], reverse=True)
    
    return jsonify({
        'success': True,
        'results': [{'dish': dish, 'votes': data['votes']} for dish, data in sorted_polls]
    })

POLL_ACTIVITY_FILE = 'poll_activity.json'

def load_poll_activity():
    try:
        if os.path.exists(POLL_ACTIVITY_FILE):
            with open(POLL_ACTIVITY_FILE, 'r') as f:
                content = f.read().strip()
                if content:
                    return json.loads(content)
        return []
    except:
        return []

def save_poll_activity(data):
    try:
        with open(POLL_ACTIVITY_FILE, 'w') as f:
            json.dump(data, f, indent=2)
        return True
    except:
        return False
    
@app.route('/get_poll_activity')
def get_poll_activity():
    if not active_user_has_role('manager'):
        return jsonify({'success': False}), 403

    activity = load_poll_activity()

    # latest first
    activity = sorted(activity, key=lambda x: x['time'], reverse=True)

    return jsonify({
        'success': True,
        'data': activity[:20]
    })

# =====================================================
# ANALYTICS DASHBOARD - Complaint Analysis
# =====================================================

@app.route('/complaint_analytics')
def complaint_analytics():
    """Display complaint analytics dashboard"""
    if not active_user_has_role('manager'):
        return redirect(url_for('login'))
    return render_template('complaint_analytics.html', full_name=session.get('full_name'))

@app.route('/api/analytics')
def get_analytics():
    """API endpoint for analytics data"""
    if not active_user_has_role('manager'):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 403
    
    complaints = load_complaints()
    
    # Count sentiments and categories
    sentiments = {}
    categories = {}
    
    for complaint in complaints:
        # Count sentiment
        sentiment = complaint.get('sentiment', 'Unknown')
        sentiments[sentiment] = sentiments.get(sentiment, 0) + 1
        
        # Count category
        category = complaint.get('category', 'Other')
        categories[category] = categories.get(category, 0) + 1
    
    return jsonify({
        'success': True,
        'total': len(complaints),
        'sentiments': sentiments,
        'categories': categories,
        'recent_complaints': complaints[-20:] if complaints else []
    })

# =====================================================
# AI CHATBOT SYSTEM
# =====================================================

@app.route('/chatbot')
def chatbot_page():
    """Display chatbot interface"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('chatbot.html', full_name=session.get('full_name'))

@app.route('/api/user-role')
def get_user_role():
    """API endpoint to get current user role"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    return jsonify({
        'success': True,
        'role': session.get('user_role', 'student')
    })

@app.route('/api/chatbot', methods=['POST'])
def chatbot_api():
    """API endpoint for chatbot responses"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    data = request.json
    user_message = data.get('message', '').strip()
    user_role = data.get('role', session.get('user_role', 'student'))
    
    if not user_message:
        return jsonify({
            'success': False,
            'error': 'Message cannot be empty'
        }), 400
    
    try:
        # Initialize chatbot with user role
        bot = MessChatbot(user_role=user_role)
        
        # Process message
        response = bot.process_message(user_message)
        
        return jsonify({
            'success': response.get('success', True),
            'response': response.get('message', 'Unable to process request'),
            'type': response.get('type', 'response')
        })
    
    except Exception as e:
        print(f"Chatbot error: {e}")
        return jsonify({
            'success': False,
            'response': '❌ An error occurred. Please try again.',
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(debug=True)
