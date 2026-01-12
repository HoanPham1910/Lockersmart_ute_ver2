import serial
import time

class FingerprintManager:
    def __init__(self, port='/dev/ttyUSB1', baudrate=9600):
        self.ser = serial.Serial(port, baudrate, timeout=1)

    def send_and_wait(self, command=None, expect_prefix=None, timeout=5):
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

    def enroll_fingerprint(self, used_ids: set, num_fingers=2, status_callback=None):
        def update_status(msg):
            if status_callback:
                status_callback(msg)
            else:
                print(msg)

        next_ids = []
        for i in range(1, 1000):
            if str(i) not in used_ids:
                next_ids.append(i)
            if len(next_ids) == num_fingers:
                break

        if len(next_ids) < num_fingers:
            raise RuntimeError("Không đủ ID trống để đăng ký")

        finger_ids = []

        for idx, fid in enumerate(next_ids):
            self.ser.reset_input_buffer()
            self.ser.write(f"ENROLL,{fid}\n".encode())            

            start = time.time()
            success = False
            while time.time() - start < 10:
                try:
                    resp = self.ser.readline().decode(errors="ignore").strip()
                    if resp:
                        print("📥", resp)

                    if resp.startswith("ENROLL_WAIT_FINGER_1"):
                        update_status("👉 Đặt ngón tay lần 1")
                    elif resp.startswith("ENROLL_REMOVE_FINGER"):
                        update_status("✋ Nhấc tay ra...")
                    elif resp.startswith("ENROLL_WAIT_FINGER_2"):
                        update_status("👉 Đặt lại ngón tay lần 2")
                    elif resp.startswith(f"FINGER_ID,{fid}"):
                        finger_ids.append(str(fid))
                        success = True
                        break
                    elif "FAIL" in resp:
                        update_status("❌ Đăng ký thất bại")
                        break
                except:
                    pass
                time.sleep(0.2)

            if not success:
                self.ser.write(b"RESET\n")
                time.sleep(1)
                raise RuntimeError(f"Vân tay {idx+1} (ID={fid}) thất bại. Hủy toàn bộ.")

            time.sleep(1)

        if len(finger_ids) != num_fingers:
            self.ser.write(b"RESET\n")
            time.sleep(1)
            raise RuntimeError("Không đủ số lượng vân tay hợp lệ")

        return finger_ids
    
    def verify_fingerprint(self, expected_ids):
        self.ser.write(b"FINGER_VERIFY\n")
        resp = self.send_and_wait(expect_prefix="FINGER_MATCH")
        for eid in expected_ids:
            if resp == f"FINGER_MATCH,{eid}":
                return True
        self.ser.reset_input_buffer()
        self.ser.write(b"RESET\n")
        time.sleep(2)
        return False

    def delete_fingerprint_ids(self, id_list):
        failed = []
        for fid in id_list:
            resp = self.send_and_wait(f"DELETE_ID,{fid}", expect_prefix="DELETE_OK", timeout=5)
            if not resp.startswith("DELETE_OK"):
                failed.append(fid)
            time.sleep(0.5)
        return failed