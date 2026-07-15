import hashlib
import os
from src.database import add_user, get_user

def hash_password(password: str) -> str:
    """Hash a password using SHA-256 with a unique random salt."""
    salt = os.urandom(16).hex()
    hash_obj = hashlib.sha256()
    hash_obj.update((salt + password).encode('utf-8'))
    return f"{salt}:{hash_obj.hexdigest()}"

def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a password against a stored salt:hash string."""
    try:
        salt, hash_val = stored_hash.split(":")
        hash_obj = hashlib.sha256()
        hash_obj.update((salt + password).encode('utf-8'))
        return hash_obj.hexdigest() == hash_val
    except ValueError:
        return False

def register_user(username: str, password: str) -> bool:
    """Register a new user after hashing their password."""
    if not username or not password:
        return False
    hashed = hash_password(password)
    return add_user(username, hashed)

def authenticate_user(username: str, password: str):
    """Authenticate user credentials and return user row if valid, otherwise None."""
    if not username or not password:
        return None
    user = get_user(username)
    if user and verify_password(password, user['password_hash']):
        return {
            "id": user['id'],
            "username": user['username'],
            "created_at": user['created_at']
        }
    return None
