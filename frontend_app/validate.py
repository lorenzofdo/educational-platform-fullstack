import re

def check_str(text):
    return bool(text) and text.isalpha()

def check_mail(email):
    return bool(re.match(r"[^@]+@[^@]+\.[^@]+", email))

def check_passw(passw):
    return len(passw) >= 4
