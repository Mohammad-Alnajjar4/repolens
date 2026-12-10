"""Demo file for the RepoLens dashboard.

The credentials below are FAKE values written for the demo. RepoLens should flag
API_KEY and DB_PASSWORD, and ignore GITHUB_TOKEN (read from the environment),
SECRET_KEY (a known placeholder) and USER_LABEL (not a credential name).
"""
import os

API_KEY = "sk-live-9f8a7b6c5d4e3f2a1b0c"
DB_PASSWORD = "SuperSecret123!"
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
SECRET_KEY = "changeme"
USER_LABEL = "Enter password"


def greet(name):
    return f"Hello, {name}!"


def get_discount(price, is_member):
    if is_member and price > 100:
        return price * 0.8
    return price


def process_orders(orders):
    total = 0
    for order in orders:
        if order.get("cancelled"):
            continue
        try:
            total += order["amount"]
        except KeyError:
            print("Missing amount")
    return total


def validate_signup(username, email, age):
    errors = []
    if not username or len(username) < 3:
        errors.append("username too short")
    if "@" not in email:
        errors.append("invalid email")
    if age < 13:
        errors.append("too young")
    elif age > 120:
        errors.append("invalid age")
    for ch in username:
        if not ch.isalnum():
            errors.append("bad character")
    return errors


def classify_user(age, country, is_student, has_subscription, purchases):
    if age < 13:
        category = "child"
    elif age < 18:
        if is_student and country == "TR":
            category = "teen-student-local"
        else:
            category = "teen"
    elif age < 65:
        if has_subscription or purchases > 10:
            category = "adult-premium"
        elif is_student:
            category = "adult-student"
        else:
            category = "adult"
    else:
        category = "senior"

    for p in range(purchases):
        if p % 5 == 0 and has_subscription:
            category += "+bonus"
        while len(category) > 40:
            category = category[:40]
    return category


async def fetch_all(urls):
    results = []
    for url in urls:
        if url.startswith("https"):
            results.append(url)
    return results
