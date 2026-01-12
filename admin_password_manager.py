import json
import hashlib
import os


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(BASE_DIR, "admin_config.json")

def get_current_admin_hash():
    if not os.path.exists(CONFIG_FILE):
        return None
    with open(CONFIG_FILE, "r") as f:
        data = json.load(f)
    return data.get("admin_password_hash", None)

def verify_admin_password(input_password):
    current_hash = get_current_admin_hash()
    if not current_hash:
        return False  # Không có file config hoặc thiếu dữ liệu
    input_hash = hashlib.md5(input_password.encode()).hexdigest()
    return input_hash == current_hash

def update_admin_password(new_password):
    new_hash = hashlib.md5(new_password.encode()).hexdigest()
    data = {"admin_password_hash": new_hash}
    with open(CONFIG_FILE, "w") as f:
        json.dump(data, f, indent=4)
    return True