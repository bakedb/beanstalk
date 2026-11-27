import tomllib, shelve, sys
from flask import Flask, render_template

def write_db(key, value):
    with shelve.open('beanstalk-db') as db:
        db[key] = value

def read_db(key):
    with shelve.open('beanstalk-db') as db:
        if db[key]:
            return db[key]
        else:
            return None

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

@app.route('/')
def homepage():
    return render_template("index.html", instance_name=instance_name, currency_name=currency_name, maintainer_name=maintainer_name, maintainer_email=maintainer_email)

@app.route('/login')
def login():
    return render_template("login.html")

@app.route('/register')
def register():
    return render_template("register.html")

if __name__ == "__main__":
    app.run()
