import serial
import time

class RFIDReader:
    def __init__(self, port='/dev/ttyUSB1', baudrate=9600, timeout=1):
        try:
            self.ser = serial.Serial(port, baudrate, timeout=timeout)
            print("✅ Đã kết nối với RFID trên", port)
        except serial.SerialException as e:
            print("❌ Không thể kết nối cổng serial:", e)
            self.ser = None

    def _send_and_wait(self, command=None, expect_prefix=None, timeout=15):
        if not self.ser:
            return ""
        if command:
            self.ser.reset_input_buffer()
            self.ser.write((command + "\n").encode())

        self.ser.timeout = 0.5
        waited = 0
        while waited < timeout:
            line = self.ser.readline().decode(errors="ignore").strip()
            if line:
                print("📥", line)
                if not expect_prefix or line.startswith(expect_prefix):
                    return line
            waited += 0.5
        return ""

    def register_rfid(self):
        """Quét thẻ để đăng ký (gửi lệnh nhiều lần để tăng ổn định)"""
        if not self.ser:
            return None

        MAX_RETRY = 5  # ✅ Số lần thử tối đa
        for attempt in range(MAX_RETRY):
            self.ser.reset_input_buffer()
            self.ser.write(b"RFID_REG\n")

            resp = self._send_and_wait(expect_prefix="UID", timeout=3)
            if resp.startswith("UID"):
                uid = resp.split(",")[1]
                print(f"✅ UID nhận được (lần thử {attempt+1}): {uid}")
                return uid
            else:
                print(f"❌ Lần thử {attempt+1}: Không đọc được UID!")

            time.sleep(0.2)  # ✅ Chờ nhẹ giữa các lần thử để MCU kịp xử lý

        print("❌ Hết số lần thử, không đọc được UID!")
        return None

    def verify_rfid(self, expected_uid):
        """Xác thực UID có khớp với UID đã đăng ký hay không"""
        if not self.ser:
            return False
        self.ser.write(b"RFID_VERIFY\n")
        resp = self._send_and_wait(expect_prefix="UID", timeout=10)
        if resp == f"UID,{expected_uid}":
            print("✅ Thẻ RFID khớp!")
            return True
        else:
            print("❌ Thẻ RFID không khớp!")
            return False

    def reset(self):
        """Gửi lệnh RESET để khởi động lại STM32"""
        if self.ser:
            try:
                self.ser.write(b"RESET\n")
                print("🔄 Đã gửi lệnh RESET đến STM32.")
            except Exception as e:
                print(f"[⚠] Lỗi khi gửi RESET: {e}")

    def close(self):
        if self.ser:
            self.ser.close()