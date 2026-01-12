import sqlite3
import os
from datetime import datetime
import json

from user_manager import delete_selected_user, get_email_by_mssv
from otp_sender import send_warning_email

DB_PATH = "locker_system.db"
LOG_FILE = "inactivity_log_test.json"

# Load trạng thái gửi cảnh báo trước đó
def load_log():
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

# Lưu trạng thái gửi cảnh báo
def save_log(log_data):
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(log_data, f, indent=2, ensure_ascii=False)

# Lấy danh sách người dùng với thời gian mở tủ gần nhất
def get_all_users_with_last_access():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT DISTINCT mssv FROM locker_access_log")
    mssv_list = cursor.fetchall()

    result = []
    for (mssv,) in mssv_list:
        cursor.execute("""
            SELECT access_time FROM locker_access_log
            WHERE mssv = ?
            ORDER BY access_time DESC LIMIT 1
        """, (mssv,))
        last_log = cursor.fetchone()
        if last_log:
            result.append((mssv, last_log[0]))

    conn.close()
    return result

# Gửi cảnh báo qua email
def send_warning(email, mssv, inactive_days, final=False):
    try:
        if final:
            body = (
                f"Tài khoản MSSV: {mssv} sẽ bị xoá sau 1 ngày nữa.\n"
                f"Vui lòng đăng nhập lại ngay để tránh bị xoá."
            )
        else:
            body = (
                f"Tài khoản MSSV: {mssv} đã không sử dụng tủ trong {inactive_days} ngày.\n"
                f"Hệ thống sẽ tự động xoá sau 10 ngày nữa nếu không đăng nhập lại."
            )

        send_warning_email(email, body)
        print(f"[📧] Đã gửi cảnh báo đến {email} ({'CUỐI' if final else 'LẦN 1'})")
    except Exception as e:
        print(f"[❌] Lỗi gửi cảnh báo cho {email}: {e}")

# Kiểm tra không hoạt động
def check_inactivity():
    now = datetime.now()
    log_data = load_log()
    users = get_all_users_with_last_access()

    for mssv, last_time_str in users:
        try:
            last_time = datetime.strptime(last_time_str, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            print(f"[⚠️] Không đọc được thời gian cho MSSV {mssv}: {last_time_str}")
            continue

        inactive_days = (now - last_time).days
        print(f"[🕒] MSSV {mssv} không hoạt động {inactive_days} ngày (lần cuối: {last_time})")

        email = get_email_by_mssv(mssv)
        if not email:
            continue

        log_entry = log_data.get(mssv, {"warned_20d": False, "warned_29d": False})

        # Cảnh báo sau 20 ngày
        if inactive_days == 20 and not log_entry["warned_20d"]:
            send_warning(email, mssv, inactive_days, final=False)
            log_entry["warned_20d"] = True

        # Cảnh báo lần 2 sau 29 ngày (trước 1 ngày)
        elif inactive_days == 29 and not log_entry["warned_29d"]:
            send_warning(email, mssv, inactive_days, final=True)
            log_entry["warned_29d"] = True

        # Xoá sau 30 ngày
        elif inactive_days >= 30:
            success, msg = delete_selected_user(mssv, reason="Không sử dụng trong 30 ngày")
            if success:
                print(f"[🗑️] Đã xoá tài khoản {mssv} sau 30 ngày không hoạt động.")
                log_data.pop(mssv, None)
                continue

        log_data[mssv] = log_entry

    save_log(log_data)

if __name__ == "__main__":
    print("[⏱] Đang kiểm tra hoạt động (theo mốc 30 ngày)...")
    check_inactivity()
