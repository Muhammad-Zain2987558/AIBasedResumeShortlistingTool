from app import db
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin


# USER MODEL 
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

    def set_password(self, password):
        """Generate hashed password"""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Verify password"""
        return check_password_hash(self.password_hash, password)


# RESUME MODEL 
class Resume(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(200), nullable=True)
    name = db.Column(db.String(150), nullable=True)
    email = db.Column(db.String(150), nullable=True)
    phone = db.Column(db.String(50), nullable=True)

    # OLD: skills
    skills = db.Column(db.Text, nullable=True)

    # Experience stored as a FLOAT (years)
    experience = db.Column(db.Float, default=0.0)

    # Keywords as comma-separated string
    keywords = db.Column(db.Text, nullable=True)

    # Similarity score
    score = db.Column(db.Float, nullable=True)
