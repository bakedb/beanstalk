import tomllib, shelve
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
    instance_name = branding["instance_name"]
    currency_name = branding["currency_name"]

app = Flask(__name__)

@app.route('/')
def homepage():
    return render_template("index.html", instance_name=instance_name)

if __name__ == "__main__":
    app.run()
