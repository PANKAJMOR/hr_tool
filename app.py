from flask import Flask
from flask_session import Session
from config import Config
from dotenv import load_dotenv

load_dotenv()  # ← Add this line

# Import blueprints
from routes.admin import admin_bp
from routes.hr import hr_bp
from routes.employee import employee_bp

app = Flask(__name__)
app.config.from_object(Config)

# Initialize session
Session(app)

# Register blueprints
app.register_blueprint(admin_bp)
app.register_blueprint(hr_bp)
app.register_blueprint(employee_bp)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)