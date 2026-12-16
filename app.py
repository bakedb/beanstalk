import tomllib, sys, secrets, os, click
from functools import wraps
from flask import Flask, render_template, request, url_for, redirect, flash, abort
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import select, func, update
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from decimal import Decimal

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
    is_admin = db.Column(db.Boolean, nullable=False, default=False)

    def set_password(self, raw):
        self.password = generate_password_hash(raw, method="pbkdf2:sha256")

    def check_password(self, raw):
        return check_password_hash(self.password, raw)

def parse_amount(text):
    try:
        value = Decimal(text)
        if not value.is_finite():
            return None
        cents = value * 100
        if cents != cents.to_integral_value() or not 0 < cents <= 10**15:
            return None
    except (ArithmeticError, TypeError):
        return None
    return int(cents)

@app.template_filter("money")
def money(cents):
    return f"{Decimal(cents) / 100:.2f}"

@app.cli.command("create-admin")
@click.argument("username")
@click.password_option()
def create_admin(username, password):
    if Users.query.filter_by(username=username).first():
        click.echo("A user with that username already exists.")
        return
    user = Users(username=username, is_admin=True)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    click.echo(f"Admin account with username {username} created.")

with app.app_context():
    db.create_all()

def get_currency_in_circulation():
    return db.session.execute(select(func.sum(Users.balance))).scalar() or 0

@login_manager.user_loader
def load_user(user_id):
    return Users.query.get(int(user_id))

@app.route('/')
def homepage():
    currency_in_circulation = get_currency_in_circulation()
    return render_template("index.html", instance_name=instance_name, currency_name=currency_name, maintainer_name=maintainer_name, maintainer_email=maintainer_email, currency_in_circulation=currency_in_circulation)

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

        new_user = Users(username=username, password=hashed_password, is_admin=False)
        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for("login"))
    return render_template("register.html")

def admin_required(f):
    @wraps(f)
    @login_required
    def wrapper(*args, **kwargs):
        if not current_user.is_admin:
            abort(403)
        return f(*args, **kwargs)
    return wrapper

@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", username=current_user.username, currency_name=currency_name, userid=current_user.id, balance=current_user.balance)

@app.route("/admin")
@login_required
@admin_required
def admin_panel():
    if current_user.is_admin:
        currency_in_circulation = get_currency_in_circulation()
        return render_template('admin.html', username=current_user.username, currency_name=currency_name, userid=current_user.id, balance=current_user.balance, currency_in_circulation=currency_in_circulation)
    else:
        return("You are not an admin.")

@app.route("/admin/distribute", methods=["POST"])
@admin_required
def distribute_currency():
    amount = parse_amount(request.form.get("amount"))
    if amount is None:
        flash("Enter a positive amount with at most 2 decimal places.")
        return redirect(url_for("admin_panel"))

    user_count = db.session.execute(select(func.count(Users.id))).scalar()
    share = amount // user_count
    if share == 0:
        flash(f"Amount must be at least {money(user_count)}.")
        return redirect(url_for("admin_panel"))

    db.session.execute(update(Users).values(balance=Users.balance + share))
    db.session.commit()

    flash(f"Gave {money(share)} {currency_name} to each of {user_count} users "
          f"({money(share * user_count)} total).")
    return redirect(url_for("admin_panel"))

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

def render_dashboard(error=None):
    return render_template(
        "dashboard.html",
        currency_name=currency_name,
        username=current_user.username,
        userid=current_user.id,
        balance=current_user.balance,
        error=error,
    )

@app.route('/send', methods=["GET", "POST"])
@login_required
def send():
    if request.method == "POST":
        receiver_id = request.form.get("userid", type=int)
        amount = parse_amount(request.form.get("amount"))

        if receiver_id is None or amount is None:
            return render_dashboard("Please enter a valid user ID and amount.")

        if amount <= 0:
            return render_dashboard("Amount must be a positive integer.")

        receiver = db.session.get(Users, receiver_id)
        if receiver is None:
            return render_dashboard("User does not exist.")

        if receiver_id == current_user.id:
            return render_dashboard("Enter a user ID that is not yourself.")

        if current_user.balance < amount:
            return render_dashboard("Insufficient funds.")

        current_user.balance -= amount
        receiver.balance += amount
        db.session.commit()

        flash(f"Sent {money(amount)} {currency_name} to {receiver.username}.")
        return redirect(url_for("dashboard"))

    return render_dashboard()

if __name__ == "__main__":
    app.run()
