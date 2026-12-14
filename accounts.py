import hashlib
import hmac
import secrets

from ordering import Customer


# NUMBER OF ITERATIONS USED FOR PASSWORD HASHING
ITERATIONS = 200000


# USER ACCOUNT DATA
class User:
    """A registered account. Holds profile details only, never the password."""
    def __init__(self, user_id, username, full_name, contact, address=""):
        self.user_id = user_id
        self.username = username
        self.full_name = full_name
        self.contact = contact
        self.address = address

    # CONVERT USER INFORMATION INTO A CUSTOMER OBJECT
    def customer(self):
        return Customer(self.full_name, self.contact, self.address)


# HASH PASSWORD USING PBKDF2 WITH SHA-256
def hash_password(password, salt=None):
    # GENERATE A RANDOM SALT IF NONE IS PROVIDED
    salt = salt or secrets.token_hex(16)

    # GENERATE PASSWORD HASH USING THE SALT AND ITERATION COUNT
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"),
                                 bytes.fromhex(salt), ITERATIONS)

    # RETURN SALT AND HASHED PASSWORD
    return salt, digest.hex()


# CHECK IF ENTERED PASSWORD MATCHES STORED HASH
def verify_password(password, salt, stored_hash):
    return hmac.compare_digest(hash_password(password, salt)[1], stored_hash)


# CHECK INDIVIDUAL PASSWORD REQUIREMENTS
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


# VALIDATE PASSWORD STRENGTH
def check_password_strength(password, username=""):
    # COLLECT PASSWORD REQUIREMENTS THAT WERE NOT MET
    missing = [text for text, ok in password_checks(password, username) if not ok]

    # REJECT PASSWORD IF ANY REQUIREMENT IS NOT MET
    if missing:
        raise ValueError("Password rules not met: " + ", ".join(missing))


# CHECK IF PASSWORD AND CONFIRMATION MATCH
def check_confirmation(password, confirm):
    if password != confirm:
        raise ValueError("Passwords do not match")


# VALIDATE AND CLEAN REGISTRATION INFORMATION
def clean_registration(username, password, confirm, full_name, contact, address=""):
    # REMOVE EXTRA SPACES FROM USERNAME AND FULL NAME
    username = username.strip()
    full_name = full_name.strip()

    # CHECK USERNAME LENGTH
    if not 3 <= len(username) <= 20:
        raise ValueError("Username must be 3 to 20 characters")

    # ALLOW ONLY ASCII LETTERS, DIGITS AND UNDERSCORES
    if not all(c.isascii() and (c.isalnum() or c == "_") for c in username):
        raise ValueError("Username can only use letters, digits and underscore")

    # VALIDATE PASSWORD REQUIREMENTS AND CONFIRMATION
    check_password_strength(password, username)
    check_confirmation(password, confirm)

    # CHECK IF FULL NAME WAS PROVIDED
    if not full_name:
        raise ValueError("Full name is required")

    # VALIDATE CUSTOMER CONTACT NUMBER
    if not Customer(full_name, contact).has_valid_contact():
        raise ValueError("Enter a valid contact number (10 to 12 digits)")

    # RETURN CLEANED REGISTRATION INFORMATION
    return username, password, full_name, contact.strip(), address.strip()