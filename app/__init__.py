from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf.csrf import CSRFProtect
import os

# ---------------------------
# INITIALIZE APP
# ---------------------------
app = Flask(__name__)

app.config['SECRET_KEY'] = 'your-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///../database/resumes.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Upload folder
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app.config['UPLOAD_FOLDER'] = os.path.join(BASE_DIR, 'static/uploads')

# ---------------------------
# INITIALIZE EXTENSIONS
# ---------------------------
db = SQLAlchemy(app)
csrf = CSRFProtect(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'  # redirect unauthenticated users here
login_manager.login_message_category = "warning"

# ---------------------------
# IMPORT ROUTES AT THE END
# ---------------------------
from app import routes
