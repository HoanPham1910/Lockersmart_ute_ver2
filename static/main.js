let usersData = [];
let selectedMSSV = null;

// Gọi API lấy danh sách người dùng
function loadUsers() {
  fetch("/api/users")
    .then((res) => res.json())
    .then((data) => {
      usersData = data;
      renderTable(data);
      document.getElementById("searchMessage").innerText = ""; // Ẩn thông báo khi tải lại
    });
}

// Hiển thị dữ liệu ra bảng
function renderTable(data) {
  const tbody = document.querySelector("#userTable tbody");
  tbody.innerHTML = "";

  data.forEach((user) => {
    const row = document.createElement("tr");

    row.innerHTML = `
      <td>${user.mssv}</td>
      <td>${user.fullname}</td>
      <td>${user.email}</td>
      <td>${user.rfid_uid}</td>
      <td>${user.finger_id}</td>
      <td>${user.locker_id}</td>
      <td>${formatDate(user.register_time)}</td> <!-- ✅ Format thời gian -->
    `;

    row.onclick = () => {
      selectedMSSV = user.mssv;
      document
        .querySelectorAll("#userTable tbody tr")
        .forEach((r) => r.classList.remove("selected"));
      row.classList.add("selected");
    };

    tbody.appendChild(row);
  });
}

// Format ngày từ YYYY-MM-DD sang DD/MM/YYYY
function formatDate(datetimeStr) {
  if (!datetimeStr) return "";
  const [date, time] = datetimeStr.split(" ");
  const [year, month, day] = date.split("-");
  return `${day}/${month}/${year} ${time}`;
}

// Tìm kiếm người dùng qua Flask API + Hiển thị kết quả
function searchUser() {
  const keyword = document.getElementById("searchInput").value.trim();
  const messageBox = document.getElementById("searchMessage");

  if (keyword === "") {
    loadUsers(); // Nếu để trống, load lại toàn bộ
    messageBox.innerText = "";
    return;
  }

  fetch(`/api/search_users?q=${encodeURIComponent(keyword)}`)
    .then((res) => res.json())
    .then((data) => {
      renderTable(data);
      if (data.length > 0) {
        messageBox.style.color = "green";
        messageBox.innerText = `Tìm thấy ${data.length} kết quả.`;
      } else {
        messageBox.style.color = "red";
        messageBox.innerText = "Không tìm thấy kết quả phù hợp!";
      }
    })
    .catch(() => {
      alert("❌ Lỗi khi tìm kiếm người dùng.");
    });
}

// Xoá người dùng được chọn
function deleteSelectedUser() {
  if (!selectedMSSV) {
    alert("⚠️ Vui lòng chọn người dùng để xoá.");
    return;
  }

  if (!confirm(`Bạn có chắc muốn xoá MSSV ${selectedMSSV}?`)) return;

  fetch(`/api/users/${selectedMSSV}`, {
    method: "DELETE",
  })
    .then((res) => {
      if (res.ok) {
        alert("🗑️ Đã xoá thành công.");
        selectedMSSV = null;
        loadUsers();
      } else {
        alert("❌ Xoá thất bại.");
      }
    })
    .catch(() => alert("❌ Lỗi khi gọi API xoá."));
}

// Gọi API xuất dữ liệu Excel
document.addEventListener("DOMContentLoaded", function () {
  const exportBtn = document.getElementById("export-data-btn");
  if (exportBtn) {
    exportBtn.addEventListener("click", function () {
      fetch("/api/export_excel")
        .then((res) => {
          if (!res.ok) throw new Error("Lỗi khi xuất dữ liệu");
          return res.blob();
        })
        .then((blob) => {
          const url = window.URL.createObjectURL(blob);
          const a = document.createElement("a");
          a.href = url;
          a.download = "du_lieu_tu_do.xlsx";
          document.body.appendChild(a);
          a.click();
          a.remove();
          window.URL.revokeObjectURL(url);
        })
        .catch((err) => {
          alert("❌ Xuất dữ liệu thất bại: " + err.message);
        });
    });
  }
});

// Tự động tải khi vào trang
window.onload = loadUsers;

// Theo dõi input để tự động tải lại danh sách nếu người dùng xoá hết nội dung tìm kiếm
document.getElementById("searchInput").addEventListener("input", () => {
  const keyword = document.getElementById("searchInput").value.trim();
  if (keyword === "") {
    loadUsers();
  }
});
