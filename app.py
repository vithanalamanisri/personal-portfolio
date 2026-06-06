import os
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import re
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

app = Flask(__name__)
CORS(app)

# =======================
# Database Configuration (Auto-detects SQLite local / PostgreSQL on Render)
# =======================
DATABASE_URL = os.environ.get('DATABASE_URL', 'sqlite:///portfolio.db')

# Fix for Render's PostgreSQL URL format
if DATABASE_URL and DATABASE_URL.startswith('postgres://'):
    DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)

app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_size': 5,
    'pool_recycle': 300,
    'pool_pre_ping': True
}

db = SQLAlchemy(app)

# =======================
# Email Configuration (Use environment variables on Render)
# =======================
EMAIL_ADDRESS = os.environ.get('EMAIL_ADDRESS', 'vithanalamanisri@gmail.com')
EMAIL_PASSWORD = os.environ.get('EMAIL_PASSWORD', 'ueosiqaiiduwvtns')
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

# =======================
# Database Models
# =======================

class Project(db.Model):
    __tablename__ = 'projects'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    technologies = db.Column(db.String(500), nullable=False)
    demo_url = db.Column(db.String(500))
    icon_class = db.Column(db.String(100))
    order_index = db.Column(db.Integer, default=0)

class ContactMessage(db.Model):
    __tablename__ = 'contact_messages'
    id = db.Column(db.Integer, primary_key=True)
    sender_name = db.Column(db.String(200), default='')
    sender_email = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# =======================
# Email Function
# =======================

def send_email_notification(sender_name, sender_email, message):
    """Send email notification to your Gmail"""
    try:
        current_time = datetime.now().strftime("%m/%d/%Y, %I:%M:%S %p")
        
        # HTML Email Template
        html_template = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
                    line-height: 1.6;
                    color: #1a1a1a;
                    background-color: #f4f6f9;
                    margin: 0;
                    padding: 0;
                }}
                .container {{
                    max-width: 600px;
                    margin: 20px auto;
                    background: #ffffff;
                    border-radius: 16px;
                    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
                    overflow: hidden;
                }}
                .header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 30px 20px;
                    text-align: center;
                }}
                .header h1 {{
                    margin: 0;
                    font-size: 24px;
                    font-weight: 600;
                }}
                .content {{
                    padding: 30px;
                }}
                .message-field {{
                    background: #f8f9fa;
                    border-left: 4px solid #667eea;
                    padding: 20px;
                    margin: 20px 0;
                    border-radius: 8px;
                }}
                .field {{
                    margin-bottom: 20px;
                }}
                .field-label {{
                    font-weight: 600;
                    color: #4a5568;
                    margin-bottom: 6px;
                    font-size: 13px;
                    text-transform: uppercase;
                    letter-spacing: 0.5px;
                }}
                .field-value {{
                    color: #2d3748;
                    font-size: 16px;
                    font-weight: 500;
                }}
                .reply-box {{
                    background: #e8f0fe;
                    padding: 16px;
                    border-radius: 10px;
                    margin: 24px 0;
                    text-align: center;
                }}
                .reply-button {{
                    display: inline-block;
                    padding: 12px 24px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    text-decoration: none;
                    border-radius: 8px;
                    font-weight: 600;
                    margin-top: 12px;
                }}
                .footer {{
                    background: #f7fafc;
                    padding: 20px;
                    text-align: center;
                    font-size: 12px;
                    color: #718096;
                    border-top: 1px solid #e2e8f0;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>✨ New Portfolio Message</h1>
                </div>
                <div class="content">
                    <div class="field">
                        <div class="field-label">📋 Name</div>
                        <div class="field-value">{sender_name if sender_name else 'Not provided'}</div>
                    </div>
                    <div class="field">
                        <div class="field-label">📧 Email</div>
                        <div class="field-value">{sender_email}</div>
                    </div>
                    <div class="message-field">
                        <div class="field-label">💬 Message</div>
                        <div class="field-value" style="white-space: pre-wrap;">{message}</div>
                    </div>
                    <div class="field">
                        <div class="field-label">📅 Received</div>
                        <div class="field-value">{current_time}</div>
                    </div>
                    <div class="reply-box">
                        <div>✉️ Reply directly to:</div>
                        <a href="mailto:{sender_email}" class="reply-button">📧 Reply Now</a>
                    </div>
                </div>
                <div class="footer">
                    This message was sent from your portfolio website
                </div>
            </div>
        </body>
        </html>
        """
        
        # Plain text version
        text_template = f"""
✨ New Portfolio Message

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📋 Name: {sender_name if sender_name else 'Not provided'}

📧 Email: {sender_email}

💬 Message:
{message}

📅 Received: {current_time}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

✉️ Reply directly to: {sender_email}

This message was sent from your portfolio website
        """
        
        msg = MIMEMultipart('alternative')
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = EMAIL_ADDRESS
        msg['Subject'] = f"✨ New Portfolio Message from {sender_name if sender_name else sender_email}"
        
        part1 = MIMEText(text_template, 'plain')
        part2 = MIMEText(html_template, 'html')
        msg.attach(part1)
        msg.attach(part2)
        
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.send_message(msg)
        
        print(f"✅ Email sent to {EMAIL_ADDRESS} from {sender_email}")
        return True
        
    except Exception as e:
        print(f"❌ Email failed: {e}")
        return False

# =======================
# API Routes
# =======================

@app.route('/')
def home():
    """Serve your HTML page"""
    return render_template('index.html')

@app.route('/api/projects', methods=['GET'])
def get_projects():
    """Get all projects"""
    projects = Project.query.order_by(Project.order_index).all()
    return jsonify([{
        'title': p.title,
        'description': p.description,
        'technologies': p.technologies.split(','),
        'demo_url': p.demo_url,
        'icon_class': p.icon_class
    } for p in projects])

@app.route('/api/contact', methods=['POST', 'OPTIONS'])
def submit_contact():
    """Save contact message and send email notification"""
    
    # Handle preflight CORS request
    if request.method == 'OPTIONS':
        response = jsonify({'message': 'OK'})
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type')
        response.headers.add('Access-Control-Allow-Methods', 'POST')
        return response
    
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data received'}), 400
        
        sender_name = data.get('name', '')
        sender_email = data.get('email', '')
        message_text = data.get('message', '')
        
        print(f"Received: Name={sender_name}, Email={sender_email}, Message={message_text}")
        
        # Validations
        if not sender_email:
            return jsonify({'error': 'Email address is required'}), 400
        
        if not message_text or len(message_text.strip()) < 5:
            return jsonify({'error': 'Message is too short (minimum 5 characters)'}), 400
        
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, sender_email):
            return jsonify({'error': 'Please enter a valid email address'}), 400
        
        # Save to database
        contact = ContactMessage(
            sender_name=sender_name[:200] if sender_name else '',
            sender_email=sender_email,
            message=message_text
        )
        db.session.add(contact)
        db.session.commit()
        
        print(f"✅ Message saved to database with ID: {contact.id}")
        
        # Send email notification
        email_sent = send_email_notification(sender_name, sender_email, message_text)
        
        return jsonify({
            'success': True, 
            'message': f'✅ Message sent! I will reply to {sender_email} soon.'
        }), 200
        
    except Exception as e:
        print(f"❌ Error in submit_contact: {e}")
        db.session.rollback()
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/api/messages', methods=['GET'])
def get_messages():
    """Get all messages (admin endpoint)"""
    messages = ContactMessage.query.order_by(ContactMessage.created_at.desc()).all()
    return jsonify([{
        'id': m.id,
        'name': m.sender_name,
        'email': m.sender_email,
        'message': m.message,
        'created_at': m.created_at.isoformat() if m.created_at else None
    } for m in messages])

# =======================
# Initialize Database
# =======================
with app.app_context():
    # Create tables if they don't exist (won't drop existing data)
    db.create_all()
    
    # Add sample projects if database is empty
    if Project.query.count() == 0:
        sample_projects = [
            Project(
                title="Career Guidance & Resume Intelligence",
                description="AI-powered platform for ATS scoring and career roadmaps",
                technologies="Python,Flask,NLP,Scikit-learn",
                demo_url="https://master-project-zu8s.onrender.com/",
                icon_class="fas fa-chalkboard-user",
                order_index=1
            ),
            Project(
                title="SpamShield AI",
                description="Email spam detection with 98% accuracy",
                technologies="TensorFlow,NLP,Flask,Pandas",
                demo_url="https://spam-detection-1-kxzv.onrender.com/",
                icon_class="fas fa-shield-alt",
                order_index=2
            ),
            Project(
                title="InternSafe AI",
                description="Fake internship detection platform",
                technologies="PyTorch,NLP,Flask,BERT",
                demo_url="https://sheild-ai-47xz.onrender.com/",
                icon_class="fas fa-briefcase",
                order_index=3
            )
        ]
        for project in sample_projects:
            db.session.add(project)
        db.session.commit()
        print("✅ Sample projects added to database!")
    
    print("✅ Database initialized successfully!")

# =======================
# Run App
# =======================
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    print(f"🚀 Server running on http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)  # debug=False for production