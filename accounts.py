import hashlib
import hmac
import secrets

from ordering import Customer

ITERATIONS = 200000


class User:
    def __init__(self, user_id, username, full_name, contact, address=""):
        self.user_id = user_id
        self.username = username
        self.full_name = full_name
        self.contact = contact
        self.address = address

    def customer(self):
        return Customer(self.full_name, self.contact, self.address)


def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"),
                                 bytes.fromhex(salt), ITERATIONS)
    return salt, digest.hex()


def verify_password(password, salt, stored_hash):
    return hmac.compare_digest(hash_password(password, salt)[1], stored_hash)


def password_checks(password, username=""):
    return [
        ("8 to 64 characters", 8 <= len(password) <= 64),
        ("An uppercase letter (A-Z)", any(c.isupper() for c in password)),
        ("A lowercase letter (a-z)", any(c.islower() for c in password)),
        ("A digit (0-9)", any(c.isdigit() for c in password)),
        ("A special character (! @ # $ %)",
         any(not c.isalnum() and not c.isspace() for c in password)),
        ("No spaces", password != "" and not any(c.isspace() for c in password)),
        ("Does not contain your username",
         password != "" and (not username or username.lower() not in password.lower())),
    ]


def check_password_strength(password, username=""):
    missing = [text for text, ok in password_checks(password, username) if not ok]
    if missing:
        raise ValueError("Password rules not met: " + ", ".join(missing))


def check_confirmation(password, confirm):
    if password != confirm:
        raise ValueError("Passwords do not match")


def clean_registration(username, password, confirm, full_name, contact, address=""):
    username = username.strip()
    full_name = full_name.strip()
    if not 3 <= len(username) <= 20:
        raise ValueError("Username must be 3 to 20 characters")
    if not all(c.isascii() and (c.isalnum() or c == "_") for c in username):
        raise ValueError("Username can only use letters, digits and underscore")
    check_password_strength(password, username)
    check_confirmation(password, confirm)
    if not full_name:
        raise ValueError("Full name is required")
    if not Customer(full_name, contact).has_valid_contact():
        raise ValueError("Enter a valid contact number (10 to 12 digits)")
    return username, password, full_name, contact.strip(), address.strip()