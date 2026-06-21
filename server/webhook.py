from flask import Flask, request, jsonify
import json
from datetime import datetime

app = Flask(__name__)

# In-memory storage for demo (use database in production)
delivery_logs = []

@app.route('/verify-callback', methods=['POST'])
def verify_callback():
    """Webhook for Plivo Verify delivery status"""
    data = request.form.to_dict() or request.json or {}
    
    log_entry = {
        'timestamp': datetime.now().isoformat(),
        'session_uuid': data.get('session_uuid'),
        'status': data.get('status'),
        'channel': data.get('channel'),
        'recipient': data.get('recipient'),
        'raw_data': data
    }
    
    delivery_logs.append(log_entry)
    print(f"📬 Callback received: {json.dumps(log_entry, indent=2)}")
    
    return jsonify({'status': 'received'}), 200

@app.route('/logs', methods=['GET'])
def get_logs():
    """View delivery logs"""
    return jsonify(delivery_logs)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

if __name__ == '__main__':
    print("🚀 Starting webhook server on http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
