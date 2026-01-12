from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for, session
from functools import wraps
import sqlite3
from admin_password_manager import verify_admin_password, update_admin_password
import pandas as pd
import io
import os
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("authenticated"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "locker_system.db")


app.secret_key = "do_an_2025"

# Trang chính (index)
@app.route("/")
@login_required
def index():
    return render_template("index.html")

@app.route("/user_manager")
@login_required
def user_manager():
    return render_template("user_manager.html")

@app.route("/api/users", methods=["GET"])
def get_users():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT mssv, fullname, email, rfid_uid, finger_id, locker_id, register_time
        FROM users
    """)
    users = cursor.fetchall()
    conn.close()
    user_list = [
        {
            "mssv": u[0],
            "fullname": u[1],
            "email": u[2],
            "rfid_uid": u[3],
            "finger_id": u[4],
            "locker_id": u[5],
            "register_time": u[6]
        }
        for u in users
    ]
    return jsonify(user_list)

@app.route("/api/search_users", methods=["GET"])
def search_users():
    keyword = request.args.get("q", "").strip()
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT mssv, fullname, email, rfid_uid, finger_id, locker_id, register_time
        FROM users
        WHERE mssv LIKE ? OR fullname LIKE ? OR email LIKE ?
    """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"))
    users = cursor.fetchall()
    conn.close()
    user_list = [
        {
            "mssv": u[0],
            "fullname": u[1],
            "email": u[2],
            "rfid_uid": u[3],
            "finger_id": u[4],
            "locker_id": u[5],
            "register_time": u[6]
        }
        for u in users
    ]
    return jsonify(user_list)

@app.route("/api/users/<mssv>", methods=["DELETE"])
def delete_user(mssv):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT locker_id FROM users WHERE mssv = ?", (mssv,))
    result = cursor.fetchone()
    if result and result[0]:
        locker_id = result[0]
        cursor.execute("""
            UPDATE lockers
            SET status = 'available',
                assigned_to = NULL,
                last_update = NULL
            WHERE locker_id = ?
        """, (locker_id,))
    cursor.execute("DELETE FROM users WHERE mssv = ?", (mssv,))
    conn.commit()
    conn.close()
    return jsonify({"message": f"Deleted user {mssv} and updated locker status"})

@app.route("/locker_history")
@login_required
def locker_history():
    return render_template("locker_history.html")

@app.route("/api/locker_history/<int:locker_id>")
def get_locker_history(locker_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, mssv, access_time
        FROM locker_access_log
        WHERE locker_id = ?
        ORDER BY access_time DESC
    """, (locker_id,))
    rows = cursor.fetchall()
    conn.close()
    history = [{"id": row[0], "mssv": row[1], "access_time": row[2]} for row in rows]
    return jsonify(history)

@app.route("/api/locker_history_entry/<int:entry_id>", methods=["DELETE"])
def delete_locker_history_entry(entry_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM locker_access_log WHERE id = ?", (entry_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": f"Deleted log entry with ID {entry_id}"})

@app.route("/api/locker_history/<int:locker_id>", methods=["DELETE"])
def delete_locker_history(locker_id):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM locker_access_log WHERE locker_id = ?", (locker_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": f"Deleted all logs for locker {locker_id}"})


@app.route("/locker_status")
@login_required
def locker_status():
    return render_template("locker_status.html")

@app.route("/change_password")
@login_required
def change_password():
    return render_template("change_password.html")

@app.route("/locker_history_view")
@login_required
def locker_history_view():
    return render_template("locker_history_view.html")

@app.route("/api/locker_status", methods=["GET"])
def get_locker_status():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT locker_id, status, assigned_to, last_update
        FROM lockers
        ORDER BY locker_id ASC
    """)
    rows = cursor.fetchall()
    conn.close()
    result = [
        {
            "locker_id": row[0],
            "status": row[1],
            "assigned_to": row[2] if row[2] else "None",
            "last_update": row[3] if row[3] else "None"
        }
        for row in rows
    ]
    return jsonify(result)

@app.route("/api/delete_log")
def get_delete_log():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, mssv, locker_number, delete_time, reason
        FROM delete_log
        ORDER BY delete_time DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    result = []
    for row in rows:
        result.append({
            "id": row[0],
            "mssv": row[1],
            "locker": row[2],
            "time": row[3],
            "reason": row[4]
        })
    return jsonify(result)

@app.route("/api/delete_log/delete_one", methods=["POST"])
def delete_one_log():
    data = request.get_json()
    log_id = data.get("id")
    if log_id is None:
        return jsonify({"error": "Missing log ID"}), 400

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM delete_log WHERE id = ?", (log_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": f"Deleted log with ID {log_id}"})


@app.route("/api/delete_log/delete_many", methods=["POST"])
def delete_many_logs():
    data = request.get_json()
    ids = data.get("ids", [])
    if not ids:
        return jsonify({"error": "No IDs provided"}), 400

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.executemany("DELETE FROM delete_log WHERE id = ?", [(i,) for i in ids])
    conn.commit()
    conn.close()
    return jsonify({"message": f"Deleted {len(ids)} log(s) successfully"})

@app.route("/delete_log")
@login_required
def delete_log_page():
    return render_template("delete_log.html")

@app.route("/api/change_password", methods=["POST"])
def api_change_password():
    data = request.get_json()
    current_password = data.get("current_password")
    new_password = data.get("new_password")
    confirm_password = data.get("confirm_password")

    # Kiểm tra đầy đủ
    if not current_password or not new_password or not confirm_password:
        return jsonify({"success": False, "message": "Thiếu thông tin!"}), 400

    if new_password != confirm_password:
        return jsonify({"success": False, "message": "Mật khẩu mới không trùng khớp!"}), 400

    # Xác thực mật khẩu cũ
    if not verify_admin_password(current_password):
        return jsonify({"success": False, "message": "Mật khẩu cũ không đúng!"}), 401

    # Cập nhật
    update_admin_password(new_password)
    return jsonify({"success": True, "message": "Đổi mật khẩu thành công!"})

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        password = request.form.get("password")
        if verify_admin_password(password):
            session["authenticated"] = True
            return redirect(url_for("index"))
        else:
            return render_template("login.html", error="Mật khẩu không đúng!")
    return render_template("login.html")

# Xuất dữ liệu thành file Excel gồm nhiều sheet
@app.route("/api/export_excel", methods=["GET"])
def export_excel():
    conn = sqlite3.connect(DB_PATH)
    try:
        df_users = pd.read_sql_query("SELECT * FROM users", conn)
        df_access = pd.read_sql_query("SELECT * FROM locker_access_log", conn)
        df_delete = pd.read_sql_query("SELECT * FROM delete_log", conn)
    except Exception as e:
        conn.close()
        return jsonify({"error": f"Lỗi đọc dữ liệu: {str(e)}"}), 500
    conn.close()

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        df_users.to_excel(writer, sheet_name="NguoiDung", index=False)
        df_access.to_excel(writer, sheet_name="LichSuMoTu", index=False)
        df_delete.to_excel(writer, sheet_name="LichSuXoa", index=False)

    output.seek(0)
    return send_file(
        output,
        as_attachment=True,
        download_name="du_lieu_tu_do.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050)