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

""" No longer needed now that /src is not used
dir = Path.cwd().resolve()
if dir.name == "src":
    print("Please do not run the script from the 'src/' directory.")
    print("Run it from the root of the project instead.")
"""

try:
    with open('branding.toml', 'rb') as f:
            branding = tomllib.load(f)
            print(f"Instance name: {branding["instance_name"]}")
            print(f"Currency name: {branding["currency_name"]}")
except FileNotFoundError:
    setup.setup()