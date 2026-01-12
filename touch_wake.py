import os
import subprocess
import time
import threading
from datetime import datetime
from evdev import InputDevice, ecodes

# --- Fix DISPLAY & XAUTHORITY ---
if "DISPLAY" not in os.environ:
    os.environ["DISPLAY"] = ":0"

user = os.getenv("SUDO_USER") or os.getenv("USER")
if user and "XAUTHORITY" not in os.environ:
    os.environ["XAUTHORITY"] = f"/home/{user}/.Xauthority"

print(f"👉 DISPLAY={os.environ.get('DISPLAY')}, XAUTHORITY={os.environ.get('XAUTHORITY')}")

# --- Config ---
TOUCH_DEVICE = "/dev/input/event2"
INACTIVE_TIMEOUT = 10         # số giây không chạm
DAY_START = 7                # 07:00
DAY_END = 18                 # 15:00
VIDEO_FILE = "/home/amr/Downloads/cg/smart_locker_project/test.mp4"

# --- Trạng thái ---
last_touch_time = time.time()
screen_on = True
video_process = None

def is_daytime():
    now = datetime.now().time()
    return DAY_START <= now.hour < DAY_END

# --- Quản lý video ---
def play_video():
    global video_process
    if video_process is None or video_process.poll() is not None:
        print("👉 Bắt đầu phát video...")
        video_process = subprocess.Popen(
            ["mpv", "--loop", "--fullscreen", "--no-osd-bar", VIDEO_FILE]
        )

def stop_video():
    global video_process
    if video_process and video_process.poll() is None:
        print("👉 Dừng video...")
        video_process.terminate()
        try:
            video_process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            video_process.kill()
        video_process = None

# --- Quản lý màn hình ---
def turn_off_screen():
    global screen_on
    if screen_on:
        print("👉 Tắt màn hình...")
        os.system("loginctl lock-session")
        screen_on = False

def turn_on_screen():
    global screen_on
    if not screen_on:
        print("👉 Bật màn hình do chạm...")
        os.system("loginctl unlock-session")
        screen_on = True

# --- Theo dõi trạng thái ---
def monitor_inactivity():
    global last_touch_time
    while True:
        time.sleep(1)
        idle_time = time.time() - last_touch_time

        if is_daytime():
            # Ban ngày: idle thì bật video, chạm thì tắt video
            if idle_time > INACTIVE_TIMEOUT and video_process is None:
                play_video()
        else:
            # Ban đêm: idle thì tắt màn hình
            if video_process:
                stop_video()
            if screen_on and idle_time > INACTIVE_TIMEOUT:
                turn_off_screen()

# --- Thread ---
threading.Thread(target=monitor_inactivity, daemon=True).start()

# --- Thiết bị cảm ứng ---
try:
    dev = InputDevice(TOUCH_DEVICE)
    print(f"👉 Đang lắng nghe cảm ứng trên {TOUCH_DEVICE} - {dev.name}")
except FileNotFoundError:
    print(f"Không tìm thấy {TOUCH_DEVICE}, vui lòng kiểm tra bằng `ls /dev/input/`")
    exit(1)

# --- Ban đầu ---
if not is_daytime():
    turn_off_screen()

# --- Lắng nghe cảm ứng ---
for event in dev.read_loop():
    if event.type in (ecodes.EV_KEY, ecodes.EV_ABS):
        last_touch_time = time.time()
        if is_daytime():
            stop_video()   # ban ngày: chạm thì tắt video
        else:
            turn_on_screen()  # ban đêm: chạm thì bật màn hình
