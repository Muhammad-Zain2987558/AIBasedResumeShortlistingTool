from flask import render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
from flask_login import login_user, login_required, logout_user, current_user
from app import app, db, login_manager
from app.models import User, Resume
from app.forms import SignupForm, LoginForm, UploadForm
from app.utils.rank_candidates import rank_resumes
import os


# ======================
# LOGIN MANAGER
# ======================
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ======================
# HOME PAGE
# ======================
@app.route("/")
def index():
    return render_template("index.html")


# ======================
# SIGNUP PAGE
# ======================
@app.route("/signup", methods=["GET", "POST"])
def signup():
    form = SignupForm()

    if form.validate_on_submit():

        # Check duplicate email
        existing = User.query.filter_by(email=form.email.data).first()
        if existing:
            flash("Email already registered. Please login.", "warning")
            return redirect(url_for("login"))

        # Create new user
        user = User(
            username=form.username.data,
            email=form.email.data
        )
        user.set_password(form.password.data)

        db.session.add(user)
        db.session.commit()

        flash("Account created successfully! Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("signup.html", form=form)


# ======================
# LOGIN PAGE
# ======================
@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()

    if form.validate_on_submit():

        user = User.query.filter_by(email=form.email.data).first()

        if user and user.check_password(form.password.data):
            login_user(user)
            flash("Logged in successfully!", "success")

            next_page = request.args.get("next")
            return redirect(next_page) if next_page else redirect(url_for("upload"))

        flash("Invalid email or password.", "danger")

    return render_template("login.html", form=form)


# ======================
# LOGOUT
# ======================
@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out successfully.", "info")
    return redirect(url_for("index"))


# ======================
# UPLOAD RESUME PAGE
# ======================
@app.route("/upload", methods=["GET", "POST"])
@login_required
def upload():
    form = UploadForm()

    if form.validate_on_submit():
        job_description = form.job_description.data
        files = request.files.getlist("resumes")

        if not files or files[0].filename == "":
            flash("Please upload at least one resume.", "danger")
            return redirect(url_for("upload"))

        saved_files = []
        for file in files:
            filename = secure_filename(file.filename)
            path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(path)
            saved_files.append(path)

        # Rank and process resumes
        ranked = rank_resumes(saved_files, job_description)

        # Clear old results
        Resume.query.delete()

        # Store to DB
        for r in ranked:
            entry = Resume(
                filename=r["filename"],
                name=r["name"],
                email=r["email"],
                phone=r["phone"],
                skills=r["skills"],
                experience=r["experience"],
                keywords=r["keywords"],
                score=r["score"],
            )
            db.session.add(entry)

        db.session.commit()

        flash("Resumes processed successfully!", "success")
        return redirect(url_for("results"))

    return render_template("upload.html", form=form)


# ======================
# RESULTS PAGE
# ======================
@app.route("/results")
@login_required
def results():
    resumes = Resume.query.order_by(Resume.score.desc()).all()
    return render_template("results.html", resumes=resumes)


# ======================
# ABOUT PAGE
# ======================
@app.route("/about")
def about():
    return render_template("about.html")
