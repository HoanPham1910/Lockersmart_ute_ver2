import sqlite3

DB_PATH = "locker_system.db"

def recreate_users_table_v3():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1️⃣ Đổi tên bảng hiện tại để backup an toàn
    cursor.execute("ALTER TABLE users RENAME TO users_old_v3")

    # 2️⃣ Tạo bảng mới với thêm cột finger_id nằm sau rfid_uid
    cursor.execute("""
        CREATE TABLE users (
            mssv TEXT PRIMARY KEY,
            fullname TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            rfid_uid TEXT,
            finger_id TEXT,
            locker_id INTEGER,
            register_time TEXT
        )
    """)

    # 3️⃣ Copy toàn bộ dữ liệu từ bảng cũ sang bảng mới
    cursor.execute("""
        INSERT INTO users (mssv, fullname, email, rfid_uid, locker_id, register_time)
        SELECT mssv, fullname, email, rfid_uid, locker_id, register_time FROM users_old_v3
    """)

    conn.commit()
    conn.close()

    print("✅ Đã rebuild bảng users thành công với cột finger_id.")
    print("⚠ Bảng cũ users_old_v3 vẫn được giữ lại để backup.")

if __name__ == "__main__":
    recreate_users_table_v3()
