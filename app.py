"""
Plivo Verify 2FA - SMS + Voice OTP
==================================
Complete 2FA system using Plivo Verify API

Run: python3 app.py
Open: http://localhost:5000
"""

from flask import Flask, render_template_string, request, redirect, url_for, session, flash
import plivo
import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-in-production'

# ============================================
# PLIVO CONFIGURATION
# ============================================

PLIVO_AUTH_ID = os.getenv('PLIVO_AUTH_ID')
PLIVO_AUTH_TOKEN = os.getenv('PLIVO_AUTH_TOKEN')
PLIVO_APP_UUID = os.getenv('PLIVO_VERIFY_APP_UUID')

# Initialize Plivo client
plivo_client = plivo.RestClient(PLIVO_AUTH_ID, PLIVO_AUTH_TOKEN)

# In-memory user database
users_db = {}

# ============================================
# OTP FUNCTIONS
# ============================================

def send_otp(phone, channel='sms'):
    """Send OTP via Plivo Verify API (SMS or Voice)"""
    try:
        response = plivo_client.verify_session.create(
            recipient=phone,
            app_uuid=PLIVO_APP_UUID,
            channel=channel
        )
        
        print(f"✅ {channel.upper()} OTP sent to {phone}")
        print(f"   Session UUID: {response.session_uuid}")
        
        return {
            'success': True,
            'session_uuid': response.session_uuid,
            'channel': channel
        }
    except Exception as e:
        print(f"❌ {channel.upper()} OTP Error: {e}")
        return {'success': False, 'error': str(e)}

def validate_otp(session_uuid, otp):
    """Validate OTP via Plivo Verify API"""
    try:
        result = plivo_client.verify_session.validate(
            session_uuid=session_uuid,
            otp=otp
        )
        print(f"✅ OTP validated successfully")
        return {'valid': True, 'message': result.message}
    except Exception as e:
        print(f"❌ Validation Error: {e}")
        return {'valid': False, 'message': 'Invalid OTP. Please try again.'}

# ============================================
# HTML TEMPLATE
# ============================================

BASE_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }} - Plivo 2FA</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
        }
        .container {
            background: white;
            padding: 40px;
            border-radius: 24px;
            box-shadow: 0 25px 80px rgba(0,0,0,0.3);
            width: 100%;
            max-width: 420px;
        }
        .logo { text-align: center; margin-bottom: 30px; }
        .logo h1 { color: #1a1a2e; font-size: 32px; margin-bottom: 8px; }
        .logo p { color: #666; font-size: 14px; }
        .logo .badge {
            display: inline-block;
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 11px;
            margin-top: 8px;
        }
        h2 { color: #1a1a2e; margin-bottom: 25px; text-align: center; font-size: 24px; }
        .form-group { margin-bottom: 20px; }
        label { display: block; margin-bottom: 8px; color: #333; font-weight: 600; font-size: 14px; }
        input[type="text"], input[type="tel"] {
            width: 100%; padding: 16px; border: 2px solid #e1e1e1;
            border-radius: 12px; font-size: 16px; transition: all 0.3s;
        }
        input:focus { outline: none; border-color: #667eea; box-shadow: 0 0 0 4px rgba(102,126,234,0.1); }
        .btn {
            width: 100%; padding: 16px; border: none; border-radius: 12px;
            font-size: 16px; font-weight: 600; cursor: pointer;
            transition: all 0.3s; margin-bottom: 12px;
            display: block; text-align: center; text-decoration: none;
        }
        .btn:hover { transform: translateY(-2px); box-shadow: 0 8px 25px rgba(0,0,0,0.2); }
        .btn-primary { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }
        .btn-sms { background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); color: white; }
        .btn-voice { background: linear-gradient(135deg, #eb3349 0%, #f45c43 100%); color: white; }
        .btn-outline { background: white; color: #333; border: 2px solid #e1e1e1; }
        .alert { padding: 14px 18px; border-radius: 12px; margin-bottom: 20px; font-size: 14px; }
        .alert-error { background: #fee2e2; color: #dc2626; border: 1px solid #fecaca; }
        .alert-success { background: #d1fae5; color: #059669; border: 1px solid #a7f3d0; }
        .links { text-align: center; margin-top: 25px; padding-top: 25px; border-top: 1px solid #eee; }
        .links a { color: #667eea; text-decoration: none; font-size: 14px; font-weight: 500; }
        .links a:hover { text-decoration: underline; }
        .otp-input { 
            letter-spacing: 12px; font-size: 28px; text-align: center; 
            font-weight: bold; font-family: monospace;
        }
        .channel-buttons { display: flex; gap: 12px; margin-bottom: 15px; }
        .channel-buttons .btn { flex: 1; padding: 18px 16px; }
        .channel-buttons .btn .icon { font-size: 24px; display: block; margin-bottom: 6px; }
        .channel-buttons .btn .text { font-size: 13px; }
        .info-box { 
            background: linear-gradient(135deg, #f5f7fa 0%, #e4e8eb 100%); 
            padding: 18px; border-radius: 12px; margin-bottom: 20px; 
            font-size: 13px; color: #555; line-height: 1.6;
        }
        .info-box strong { color: #333; }
        
        /* Dashboard */
        .dashboard { text-align: center; }
        .dashboard .avatar {
            width: 100px; height: 100px; 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border-radius: 50%; display: flex; align-items: center; justify-content: center;
            margin: 0 auto 25px; font-size: 42px; color: white;
            box-shadow: 0 10px 30px rgba(102,126,234,0.4);
        }
        .dashboard .welcome { font-size: 28px; color: #1a1a2e; margin-bottom: 8px; font-weight: 700; }
        .dashboard .phone { color: #666; margin-bottom: 30px; font-size: 16px; }
        .stats { display: grid; grid-template-columns: 1fr 1fr; gap: 15px; margin-bottom: 30px; }
        .stat-box { 
            background: linear-gradient(135deg, #f5f7fa 0%, #e4e8eb 100%); 
            padding: 25px; border-radius: 16px; 
        }
        .stat-box .number { font-size: 32px; font-weight: bold; color: #667eea; }
        .stat-box .label { font-size: 12px; color: #666; margin-top: 5px; text-transform: uppercase; letter-spacing: 1px; }
        .verified-badge {
            display: inline-flex; align-items: center; gap: 8px;
            background: #d1fae5; color: #059669; padding: 10px 20px;
            border-radius: 30px; font-size: 14px; font-weight: 600;
            margin-bottom: 25px;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="logo">
            <h1>🔐 SecureAuth</h1>
            <p>Two-Factor Authentication</p>
            <span class="badge">Powered by Plivo Verify</span>
        </div>
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                {% for category, message in messages %}
                    <div class="alert alert-{{ category }}">{{ message }}</div>
                {% endfor %}
            {% endif %}
        {% endwith %}
        {{ content | safe }}
    </div>
</body>
</html>
"""

# ============================================
# ROUTES
# ============================================

@app.route('/')
def home():
    if 'user' in session:
        return redirect(url_for('dashboard'))
    
    content = """
    <h2>Welcome</h2>
    <p style="text-align: center; color: #666; margin-bottom: 30px;">
        Secure your account with phone verification
    </p>
    <a href="/login" class="btn btn-primary">Login</a>
    <a href="/signup" class="btn btn-outline">Create Account</a>
    """
    return render_template_string(BASE_TEMPLATE, title="Welcome", content=content)


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        phone = request.form.get('phone', '').strip()
        name = request.form.get('name', '').strip()
        channel = request.form.get('channel', 'sms')
        
        if not phone.startswith('+'):
            phone = '+' + phone
        
        if phone in users_db:
            flash('Phone number already registered. Please login.', 'error')
            return redirect(url_for('login'))
        
        # Send OTP
        result = send_otp(phone, channel)
        
        if result['success']:
            session['pending_signup'] = {
                'phone': phone,
                'name': name,
                'channel': channel,
                'session_uuid': result['session_uuid']
            }
            icon = "📱" if channel == 'sms' else "📞"
            flash(f'{icon} OTP sent via {channel.upper()}!', 'success')
            return redirect(url_for('verify_signup'))
        else:
            flash(f"Error: {result.get('error', 'Failed to send OTP')}", 'error')
    
    content = """
    <h2>Create Account</h2>
    <form method="POST">
        <div class="form-group">
            <label>Full Name</label>
            <input type="text" name="name" placeholder="John Doe" required>
        </div>
        <div class="form-group">
            <label>Phone Number</label>
            <input type="tel" name="phone" placeholder="+14151234567" required>
        </div>
        
        <div class="info-box">
            <strong>🔒 Choose verification method:</strong><br><br>
            <strong>📱 SMS</strong> - Receive a text message with your code<br>
            <strong>📞 Voice</strong> - Receive an automated call with your code
        </div>
        
        <div class="channel-buttons">
            <button type="submit" name="channel" value="sms" class="btn btn-sms">
                <span class="icon">📱</span>
                <span class="text">SMS OTP</span>
            </button>
            <button type="submit" name="channel" value="voice" class="btn btn-voice">
                <span class="icon">📞</span>
                <span class="text">Voice OTP</span>
            </button>
        </div>
    </form>
    <div class="links">
        Already have an account? <a href="/login">Login here</a>
    </div>
    """
    return render_template_string(BASE_TEMPLATE, title="Sign Up", content=content)


@app.route('/verify-signup', methods=['GET', 'POST'])
def verify_signup():
    if 'pending_signup' not in session:
        return redirect(url_for('signup'))
    
    pending = session['pending_signup']
    
    if request.method == 'POST':
        otp = request.form.get('otp', '').strip()
        
        result = validate_otp(pending['session_uuid'], otp)
        
        if result['valid']:
            users_db[pending['phone']] = {
                'name': pending['name'],
                'phone': pending['phone'],
                'created_at': datetime.now().isoformat(),
                'login_count': 0
            }
            
            session.pop('pending_signup', None)
            session['user'] = pending['phone']
            
            flash('✅ Account created successfully!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash(result['message'], 'error')
    
    icon = "📱" if pending['channel'] == 'sms' else "📞"
    channel_text = "SMS" if pending['channel'] == 'sms' else "voice call"
    
    content = f"""
    <h2>Verify Phone</h2>
    <p style="text-align: center; color: #666; margin-bottom: 25px;">
        {icon} Enter the 6-digit code sent via {channel_text} to<br>
        <strong style="color: #333; font-size: 18px;">{pending['phone']}</strong>
    </p>
    <form method="POST">
        <div class="form-group">
            <input type="text" name="otp" class="otp-input" placeholder="000000" maxlength="6" required autocomplete="one-time-code">
        </div>
        <button type="submit" class="btn btn-primary">Verify & Create Account</button>
    </form>
    <div class="links">
        <a href="/signup">← Change phone number</a>
    </div>
    """
    return render_template_string(BASE_TEMPLATE, title="Verify OTP", content=content)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        phone = request.form.get('phone', '').strip()
        channel = request.form.get('channel', 'sms')
        
        if not phone.startswith('+'):
            phone = '+' + phone
        
        if phone not in users_db:
            flash('Phone number not registered. Please sign up first.', 'error')
            return redirect(url_for('signup'))
        
        # Send OTP
        result = send_otp(phone, channel)
        
        if result['success']:
            session['pending_login'] = {
                'phone': phone,
                'channel': channel,
                'session_uuid': result['session_uuid']
            }
            icon = "📱" if channel == 'sms' else "📞"
            flash(f'{icon} OTP sent via {channel.upper()}!', 'success')
            return redirect(url_for('verify_login'))
        else:
            flash(f"Error: {result.get('error', 'Failed to send OTP')}", 'error')
    
    content = """
    <h2>Login</h2>
    <form method="POST">
        <div class="form-group">
            <label>Phone Number</label>
            <input type="tel" name="phone" placeholder="+14151234567" required>
        </div>
        
        <div class="info-box">
            <strong>🔒 Choose verification method:</strong><br><br>
            <strong>📱 SMS</strong> - Receive a text message with your code<br>
            <strong>📞 Voice</strong> - Receive an automated call with your code
        </div>
        
        <div class="channel-buttons">
            <button type="submit" name="channel" value="sms" class="btn btn-sms">
                <span class="icon">📱</span>
                <span class="text">SMS OTP</span>
            </button>
            <button type="submit" name="channel" value="voice" class="btn btn-voice">
                <span class="icon">📞</span>
                <span class="text">Voice OTP</span>
            </button>
        </div>
    </form>
    <div class="links">
        Don't have an account? <a href="/signup">Sign up here</a>
    </div>
    """
    return render_template_string(BASE_TEMPLATE, title="Login", content=content)


@app.route('/verify-login', methods=['GET', 'POST'])
def verify_login():
    if 'pending_login' not in session:
        return redirect(url_for('login'))
    
    pending = session['pending_login']
    
    if request.method == 'POST':
        otp = request.form.get('otp', '').strip()
        
        result = validate_otp(pending['session_uuid'], otp)
        
        if result['valid']:
            users_db[pending['phone']]['login_count'] += 1
            users_db[pending['phone']]['last_login'] = datetime.now().isoformat()
            
            session.pop('pending_login', None)
            session['user'] = pending['phone']
            
            flash('✅ Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash(result['message'], 'error')
    
    icon = "📱" if pending['channel'] == 'sms' else "📞"
    channel_text = "SMS" if pending['channel'] == 'sms' else "voice call"
    
    content = f"""
    <h2>Verify Login</h2>
    <p style="text-align: center; color: #666; margin-bottom: 25px;">
        {icon} Enter the 6-digit code sent via {channel_text} to<br>
        <strong style="color: #333; font-size: 18px;">{pending['phone']}</strong>
    </p>
    <form method="POST">
        <div class="form-group">
            <input type="text" name="otp" class="otp-input" placeholder="000000" maxlength="6" required autocomplete="one-time-code">
        </div>
        <button type="submit" class="btn btn-primary">Verify & Login</button>
    </form>
    <div class="links">
        <a href="/login">← Change phone number</a>
    </div>
    """
    return render_template_string(BASE_TEMPLATE, title="Verify OTP", content=content)


@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    user = users_db.get(session['user'], {})
    name = user.get('name', 'User')
    phone = session['user']
    login_count = user.get('login_count', 0)
    
    content = f"""
    <div class="dashboard">
        <div class="avatar">{name[0].upper()}</div>
        <div class="welcome">Welcome, {name}!</div>
        <div class="phone">{phone}</div>
        
        <div class="verified-badge">
            <span>✓</span> Phone Verified
        </div>
        
        <div class="stats">
            <div class="stat-box">
                <div class="number">{login_count}</div>
                <div class="label">Logins</div>
            </div>
            <div class="stat-box">
                <div class="number">🛡️</div>
                <div class="label">2FA Active</div>
            </div>
        </div>
        
        <a href="/logout" class="btn btn-outline">Logout</a>
    </div>
    """
    return render_template_string(BASE_TEMPLATE, title="Dashboard", content=content)


@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('home'))


# ============================================
# RUN APP
# ============================================

if __name__ == '__main__':
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║         🔐 PLIVO VERIFY 2FA SYSTEM                       ║
    ╠══════════════════════════════════════════════════════════╣
    ║                                                          ║
    ║   🌐 Server: http://localhost:5000                       ║
    ║                                                          ║
    ║   ✨ Features:                                           ║
    ║   ├── 📱 SMS OTP (Plivo Verify API)                      ║
    ║   ├── 📞 Voice OTP (Plivo Verify API)                    ║
    ║   ├── 👤 User Signup with phone verification             ║
    ║   ├── 🔑 Login with 2FA                                  ║
    ║   └── 📊 User Dashboard                                  ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
    """)
    app.run(debug=True, host='0.0.0.0', port=5000)