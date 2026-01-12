

import serial
import serial.tools.list_ports
import time

# Global serial connection
_ser = None

#================= Password ========================#
PASSWORD_FILE = "user_passwords.json"
# {
#     "conghoan1910@gmail.com": {
#         "locker_id": 1,
#         "password": "123",
#         "created_at": "2026-01-09 11:05:47"
#     }
# }   
#===================================================#
def _get_port():
    """Auto-detect ESP32 port"""
    ports = serial.tools.list_ports.comports()
    for port in ports:
        if any(x in port.description.lower() for x in ['cp210', 'ch340', 'uart', 'usb']):
            return port.device
    if ports:
        return ports[0].device
    raise Exception("No serial ports found!")

def _connect():
    """Connect to ESP32"""
    global _ser
    if _ser is None or not _ser.is_open:
        port = _get_port()
        _ser = serial.Serial(port, 115200, timeout=1)
        time.sleep(2)

def _send(command):
    """Send command to ESP32"""
    _connect()
    _ser.write(command.encode() + b'\n')
    time.sleep(0.1)

def open_locker(locker_id, duration=5):
    relay_channel = locker_id - 1  # Convert locker 1-15 to relay 0-14
    _send(f"RELAY_ON:{relay_channel}")
    _send(f"PASS_RELAY:{relay_channel}") 
    print(relay_channel)
    time.sleep(duration)
    _send(f"RELAY_OFF:{relay_channel}") 
   