import subprocess
import os
import threading
import time

# Thư mục gốc của project
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Đường dẫn tới Python trong môi trường ảo mail_env (Linux: bin/)
PYTHON_EXEC = os.path.join(BASE_DIR, "mail_env", "bin", "python3")

# Đường dẫn tới file cloudflared (không có .exe trên Linux)
CLOUDFLARED_EXEC = os.path.join(BASE_DIR, "cloudflared")

# # Chạy app.py (Flask)
# def run_flask():
#     subprocess.Popen(
#         [PYTHON_EXEC, os.path.join(BASE_DIR, "app.py")],
#         stdout=subprocess.DEVNULL,
#         stderr=subprocess.DEVNULL
#     )

# Chạy cloudflared tunnel
def run_cloudflared():
    subprocess.Popen(
        [CLOUDFLARED_EXEC, "tunnel", "run", "tulocker"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

# Chạy check_inactivity_test.py mỗi 6 tiếng
def run_check_inactivity_every_6_hours():
    def loop():
        while True:
            log_path = os.path.join(BASE_DIR, "check_log.txt")
            with open(log_path, "a", encoding="utf-8") as f:
                f.write(f"[CHECK] Đang gọi check_inactivity_test.py lúc {time.strftime('%Y-%m-%d %H:%M:%S')}\n")

            subprocess.Popen(
                [PYTHON_EXEC, os.path.join(BASE_DIR, "check_inactivity_test.py")]
            )
            time.sleep(6 * 60 * 60)  # 6 tiếng
    threading.Thread(target=loop, daemon=True).start()

# Chạy giao diện người dùng
def run_main_gui():
    subprocess.Popen([PYTHON_EXEC, os.path.join(BASE_DIR, "main.py")])

if __name__ == "__main__":
    run_main_gui()
    # run_flask()
    run_cloudflared()
    run_check_inactivity_every_6_hours()

    # Giữ script sống để thread không bị tắt
    while True:
        time.sleep(60)