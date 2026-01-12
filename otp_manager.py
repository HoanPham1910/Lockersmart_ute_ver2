import random
import sqlite3
from datetime import datetime, timedelta

DB_PATH = "locker_system.db"
OTP_VALID_DURATION_MINUTES = 2  # OTP có hiệu lực trong 2 phút

# =======================
# Sinh mã OTP và lưu vào DB
# =======================
def generate_otp(email):
    otp_code = str(random.randint(100000, 999999))
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO otp_history (email, otp_code, created_at, is_used)
        VALUES (?, ?, ?, 0)
    """, (email, otp_code, now))

    conn.commit()
    conn.close()

    return otp_code  # Trả về để gửi qua email

# =======================
# Kiểm tra OTP người dùng nhập
# =======================
def verify_otp(email, otp_input):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT id, otp_code, created_at, is_used
        FROM otp_history
        WHERE email = ?
        ORDER BY id DESC
        LIMIT 1
    """, (email,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        return False, "Không tìm thấy OTP cho email này."

    otp_id, otp_code, created_at_str, is_used = row
    created_at = datetime.strptime(created_at_str, "%Y-%m-%d %H:%M:%S")
    now = datetime.now()

    if is_used:
        conn.close()
        return False, "Mã OTP này đã được sử dụng."

    if now - created_at > timedelta(minutes=OTP_VALID_DURATION_MINUTES):
        conn.close()
        return False, "Mã OTP đã hết hạn."

    if otp_input != otp_code:
        conn.close()
        return False, "Mã OTP không đúng."

    # Đánh dấu đã dùng
    cursor.execute("UPDATE otp_history SET is_used = 1 WHERE id = ?", (otp_id,))
    conn.commit()
    conn.close()

    return True, "Xác thực OTP thành công."