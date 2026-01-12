import smtplib
import ssl
import os
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()  # Đọc file .env

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

def send_otp_email(receiver_email, otp_code):
    subject = "Mã OTP mở tủ thông minh"
    body = f"Mã OTP của bạn là: {otp_code}. Vui lòng không chia sẻ mã này với người khác."

    em = EmailMessage()
    em["From"] = EMAIL_ADDRESS
    em["To"] = receiver_email
    em["Subject"] = subject
    em.set_content(body)

    context = ssl.create_default_context()

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as smtp:
            smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            smtp.send_message(em)
        print(f"[✅] Gửi OTP tới {receiver_email} thành công!")
    except Exception as e:
        print(f"[❌] Lỗi khi gửi OTP: {e}")

def send_warning_email(receiver_email, body):
    subject = "Cảnh báo không hoạt động tài khoản"

    em = EmailMessage()
    em["From"] = EMAIL_ADDRESS
    em["To"] = receiver_email
    em["Subject"] = subject
    em.set_content(body)

    context = ssl.create_default_context()

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as smtp:
            smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            smtp.send_message(em)
        print(f"[⚠️] Gửi email cảnh báo đến {receiver_email} thành công!")
    except Exception as e:
        print(f"[❌] Lỗi khi gửi email cảnh báo: {e}")