# Phát hành bản mới

App đã cài hỏi GitHub Releases của `HieuBigby/Tamu-Handy` mỗi ngày một lần (tắt được trong Cài đặt, mục Giới thiệu).
Để mọi người nhận được bản mới: tăng `APP_VERSION` trong `handy_button.py`, chạy `py -3 packaging/build.py`, rồi tạo
release có tag `v<phiên bản>` kèm file `Tamu-Handy-<phiên bản>-Setup.exe`. Ba dòng đầu của ghi chú hiện trong app.
Repo phải công khai. App chỉ nhận bộ cài nằm ở repo này và đúng mã SHA-256 do GitHub ghi.

# Cách phần dọn câu hoạt động
- Tiếng ngập ngừng ("ờ", "ừm") và chữ lặp ("mình mình") được bỏ bằng quy tắc, tức thì.
- Nói sai rồi sửa lại ("thứ năm **à không** thứ sáu", "nhầm", "ý mình là", "à hình như là"), hay nói lại cả ý lần nữa, thì hỏi một AI nhỏ chạy trên máy. Câu nói trôi chảy không gọi AI.
- AI chỉ được xoá phần nói sai và phần nói lại; làm khác đi thì kết quả bị bỏ và giữ câu gốc. Chờ quá lâu cũng vậy.
- AI tự mở khi bắt đầu nói (chiếm khoảng 2,8 GB bộ nhớ card đồ hoạ), rảnh 15 phút thì tự tắt.

Lệnh nói nằm trong `spoken.py`. Handy gửi câu vừa nhận tới `server.py` (cổng 47391, chỉ trong máy) qua mục "Xử lý sau".
Nút biết Handy đang thu nhờ Windows báo app nào đang dùng micro.
Nối và gỡ Handy bằng lệnh: `py connect_handy.py`, `py connect_handy.py --undo`.
