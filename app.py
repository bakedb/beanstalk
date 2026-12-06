import tomllib, sys, secrets
from flask import Flask, render_template, request, url_for, redirect
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

with open('secrets.env', 'r') as f:
    if f.read().strip() == "":
        
        with open('secrets.env', 'w') as g:
            g.write(secrets.token_hex(32))

with open('branding.toml', 'rb') as f:
    branding = tomllib.load(f)
    debug = branding["debug"]
    instance_name = branding["instance_name"]
    currency_name = branding["currency_name"]
    maintainer_name = branding["maintainer_name"]
    maintainer_email = branding["maintainer_email"]
    if (maintainer_name == "Your name here" or maintainer_email == "your-email@example.com") and debug == 0:
                sys.stderr.write("Default config values detected. Please change the values in branding.toml to your own.\n")
                exit(1)

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///db.sqlite"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
with open('secrets.env', 'r') as f:
    app.config["SECRET_KEY"] = f.read()

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

class Users(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(250), unique=True, nullable=False)
    password = db.Column(db.String(250), nullable=False)
    balance = db.Column(db.Integer, nullable=False, default=0)

with app.app_context():
    db.create_all()

@login_manager.user_loader
def load_user(user_id):
    return Users.query.get(int(user_id))

@app.route('/')
def homepage():
    return render_template("index.html", instance_name=instance_name, currency_name=currency_name, maintainer_name=maintainer_name, maintainer_email=maintainer_email)

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        user = Users.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for("dashboard"))
        else:
            return render_template("login.html", error="Invalid username or password.")

    return render_template("login.html")

@app.route('/register', methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if Users.query.filter_by(username=username).first():
            return render_template("register.html", error="Username is unavailable.")

        hashed_password = generate_password_hash(password, method="pbkdf2:sha256")

        new_user = Users(username=username, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", username=current_user.username, userid=current_user.id, balance=current_user.balance)

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

@app.route("/user/<username>")
@login_required
def user_page(username):
    profile_user = Users.query.filter_by(username=username).first_or_404()
    return render_template("user.html", username=current_user.username, profile_user=profile_user, currency_name=currency_name)

@app.route('/send', methods=["GET", "POST"])
@login_required
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if Users.query.filter_by(username=username).first():
            return render_template("register.html", error="Username is unavailable.")

        hashed_password = generate_password_hash(password, method="pbkdf2:sha256")

        new_user = Users(username=username, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for("login"))
    return render_template("send.html", currency_name=currency_name)

if __name__ == "__main__":
    app.run()
