import sqlite3
import os
from datetime import datetime

DB_PATH = "locker_system.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Tạo bảng users
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            mssv TEXT PRIMARY KEY,
            fullname TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            locker_id INTEGER,
            register_time TEXT,
            rfid_uid TEXT
        )
    """)

    # Tạo bảng otp_history
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS otp_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL,
            otp_code TEXT NOT NULL,
            created_at TEXT NOT NULL,
            is_used INTEGER DEFAULT 0
        )
    """)

    # Tạo bảng lockers
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS lockers (
            locker_id INTEGER PRIMARY KEY,
            status TEXT DEFAULT 'available',
            assigned_to TEXT,
            last_update TEXT
        )
    """)

    # Tạo bảng lưu lịch sử đăng nhập tủ
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS locker_access_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            locker_id INTEGER NOT NULL,
            mssv TEXT NOT NULL,
            access_time TEXT NOT NULL,
            FOREIGN KEY (locker_id) REFERENCES lockers(locker_id),
            FOREIGN KEY (mssv) REFERENCES users(mssv)
        )
    """)

    # Tạo bảng lưu log khi người dùng bị xóa
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS delete_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            mssv TEXT NOT NULL,
            locker_number INTEGER NOT NULL,
            delete_time TEXT NOT NULL,
            reason TEXT NOT NULL
        )
    """)

    # Khởi tạo 15 ngăn tủ nếu chưa có
    cursor.execute("SELECT COUNT(*) FROM lockers")
    count = cursor.fetchone()[0]
    if count == 0:
        for i in range(1, 16):
            cursor.execute("INSERT INTO lockers (locker_id) VALUES (?)", (i,))

    conn.commit()
    conn.close()
    print("[✅] Database và các bảng đã được tạo thành công.")

# ======================
# Hàm kiểm tra người dùng đã tồn tại theo email
# ======================
def user_exists(email):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()

    conn.close()
    return user is not None

# ======================
# ✅ Hàm kiểm tra MSSV đã tồn tại
# ======================
def mssv_exists(mssv):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE mssv = ?", (mssv,))
    user = cursor.fetchone()

    conn.close()
    return user is not None

# ======================
# ✅ Hàm kiểm tra RFID UID đã tồn tại chưa
# ======================
def rfid_exists(uid):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE rfid_uid = ?", (uid,))
    result = cursor.fetchone()

    conn.close()
    return result is not None

# ======================
# Hàm đăng ký người dùng mới (KHÔNG gán tủ)
# ======================
def register_user(mssv, fullname, email):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO users (mssv, fullname, email, register_time)
            VALUES (?, ?, ?, ?)
        """, (mssv, fullname, email, now))

        conn.commit()
        conn.close()
        return True, "Đăng ký thành công. Bạn có thể chọn tủ sau khi đăng nhập."

    except sqlite3.IntegrityError:
        conn.close()
        return False, "Email hoặc MSSV đã tồn tại trong hệ thống!"

# ======================
# Hàm lấy thông tin người dùng
# ======================
def get_user_by_email(email):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT mssv, fullname, locker_id FROM users WHERE email = ?", (email,))
    result = cursor.fetchone()

    conn.close()
    return result  # None nếu không tồn tại

# ======================
# Hàm lấy email theo MSSV
# ======================
def get_email_by_mssv(mssv):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT email FROM users WHERE mssv = ?", (mssv,))
    result = cursor.fetchone()

    conn.close()
    return result[0] if result else None

# ======================
# (Tuỳ chọn) Hàm xoá người dùng
# Chỉ xóa người dùng khỏi CSDL và thu hồi tủ
# KHÔNG xử lý xóa ID vân tay trên cảm biến!
# ======================
def delete_user(mssv):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Tìm email từ mssv
    cursor.execute("SELECT email FROM users WHERE mssv = ?", (mssv,))
    email_result = cursor.fetchone()
    if email_result:
        email = email_result[0]

        # Reset tất cả các tủ mà email này từng sử dụng
        cursor.execute("""
            UPDATE lockers
            SET status = 'available', assigned_to = NULL, last_update = NULL
            WHERE assigned_to = ?
        """, (email,))

    # Xoá user
    cursor.execute("DELETE FROM users WHERE mssv = ?", (mssv,))

    conn.commit()
    conn.close()
    print(f"[🗑️] Đã xoá người dùng {mssv} và thu hồi mọi tủ đã gán.")

# ======================
# Lấy tất cả người dùng
# ======================
def get_all_users():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT mssv, fullname, email, rfid_uid, finger_id, locker_id, register_time
        FROM users
    """)
    data = cursor.fetchall()
    conn.close()
    return data

# ======================
# Lấy trạng thái tất cả các tủ
# ======================
def get_all_lockers():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT locker_id, status, assigned_to, last_update FROM lockers")
    data = cursor.fetchall()
    conn.close()
    return data

# ======================
# ✅ Hàm ghi log mở tủ
# ======================
def log_access(locker_id, mssv):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
        INSERT INTO locker_access_log (locker_id, mssv, access_time)
        VALUES (?, ?, ?)
    """, (locker_id, mssv, now))

    conn.commit()
    conn.close()
    print(f"[📥] Ghi log mở tủ: MSSV={mssv}, Tủ={locker_id}, Thời gian={now}")

# ======================
# ✅ Thêm hàm lưu UID thẻ RFID
# ======================
def save_rfid_uid(email, uid):
    if rfid_exists(uid):
        print(f"[❌] Thẻ UID {uid} đã được đăng ký cho người khác.")
        raise ValueError("Thẻ RFID đã được đăng ký trước đó!")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET rfid_uid = ? WHERE email = ?", (uid, email))
    conn.commit()
    conn.close()
    print(f"[RFID] Đã lưu UID {uid} cho user {email}")

# ======================
# Thêm người dùng bằng vân tay (KHÔNG cần email)
# ======================
def add_user(mssv, fullname, method, finger_id=None):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO users (mssv, fullname, email, rfid_uid, finger_id, locker_id, register_time)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (mssv, fullname, "", None, finger_id, None, now))

        conn.commit()
        conn.close()
        print(f"[FP] Đã đăng ký vân tay cho {mssv} với ID: {finger_id}")
    except sqlite3.IntegrityError as e:
        conn.close()
        raise Exception("MSSV đã tồn tại hoặc lỗi khi thêm vân tay: " + str(e))

# ======================
# Truy vấn danh sách finger_id theo MSSV
# ======================
def get_fingerprint_ids_by_mssv(mssv):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT finger_id FROM users WHERE mssv = ?", (mssv,))
    result = cursor.fetchone()
    conn.close()

    if result and result[0]:
        return result[0].split("|")  # trường hợp có nhiều ID phân tách bằng "|"
    else:
        return []

# ======================
# Cập nhật finger_id cho user (nếu đăng ký vân tay sau)
# ======================
def update_fingerprint_id(mssv, finger_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET finger_id = ? WHERE mssv = ?", (finger_id, mssv))
    conn.commit()
    conn.close()
    print(f"[FP] Cập nhật ID vân tay cho {mssv}: {finger_id}")

# ======================
# ✅ Lấy tất cả ID vân tay đã đăng ký
# ======================
def get_all_fingerprint_ids():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT finger_id FROM users WHERE finger_id IS NOT NULL")
    result = cursor.fetchall()
    conn.close()

    all_ids = set()
    for row in result:
        ids = row[0].split("|") if row[0] else []
        all_ids.update(ids)
    return list(all_ids)

# ======================
# ✅ Hàm lấy số tủ theo MSSV
# ======================
def get_locker_by_mssv(mssv):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT locker_id FROM users WHERE mssv = ?", (mssv,))
    result = cursor.fetchone()

    conn.close()
    return result[0] if result else None

# ======================
# ✅ Hàm xóa người dùng hoàn chỉnh, có xóa cả ID vân tay nếu có
# ======================
from fingerprint_manager import FingerprintManager

def delete_selected_user(mssv, reason="Admin xóa"):
    # ✅ Truy vấn số tủ trước khi xoá
    locker_number = get_locker_by_mssv(mssv)

    # Truy vấn các ID vân tay (nếu có)
    finger_ids = get_fingerprint_ids_by_mssv(mssv)

    # Nếu có ID vân tay => gửi lệnh xóa cảm biến trước
    if finger_ids:
        fp = FingerprintManager()
        failed = fp.delete_fingerprint_ids(finger_ids)

        if failed:
            print(f"[❌] Không xóa được các ID vân tay: {', '.join(failed)}")
            return False, f"Không thể xoá ID vân tay: {', '.join(failed)}"

    # Nếu mọi thứ OK, xoá khỏi DB
    delete_user(mssv)

    # Xoá khỏi inactivity_log.json (nếu có)
    import os, json
    LOG_FILE = "inactivity_log_test.json"
    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if mssv in data:
                del data[mssv]
                with open(LOG_FILE, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=4)
        except Exception as e:
            print(f"[⚠️] Lỗi khi xoá khỏi inactivity_log.json: {e}")
    
    # ✅ Ghi log xóa vào delete_log với lý do truyền vào
    log_user_deletion(mssv, locker_number or -1, reason)

    return True, f"Đã xoá người dùng {mssv} thành công"


def log_user_deletion(mssv, locker_number, reason):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO delete_log (mssv, locker_number, delete_time, reason)
        VALUES (?, ?, datetime('now', 'localtime'), ?)
    """, (mssv, locker_number, reason))
    conn.commit()
    conn.close()
    print(f"[🗒️] Đã ghi log xóa: MSSV={mssv}, Locker={locker_number}, Lý do={reason}")