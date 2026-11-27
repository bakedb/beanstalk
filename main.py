import tomllib, setup, sys, shelve
from pathlib import Path

def write_db(key, value):
    with shelve.open('beanstalk-db') as db:
        db[key] = value

def read_db(key):
    with shelve.open('beanstalk-db') as db:
        if db[key]:
            return db[key]
        else:
            return None

try:
    with open('branding.toml', 'rb') as f:
            branding = tomllib.load(f)
            print(f"Instance name: {branding["instance_name"]}")
            print(f"Currency name: {branding["currency_name"]}")
            if branding["maintainer_name"] == "Your name here" or branding["maintainer_email"] == "your-email@example.com":
                sys.stderr.write("Default config values detected. Please change the values in branding.toml to your own.\n")
                exit(1)
except FileNotFoundError:
    setup.setup()