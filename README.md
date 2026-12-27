<div align="center">

<img src="docs/images/logo.png" width="420" alt="Tamu-Handy">

**Gõ tiếng Việt và tiếng Anh bằng giọng nói trên Windows, có nút nổi, lệnh nói và tự dọn câu nói vấp.**<br>
App đi kèm [Handy](https://github.com/cjpais/Handy). Chạy ngay trên máy, không cần mạng.

**Tiếng Việt** · [English](README.en.md)

[**Tải cho Windows**](https://github.com/HieuBigby/Tamu-Handy/releases/latest)

</div>

## App làm được gì

| Bạn nói | App gõ ra |
|---|---|
| Mình mình đang ờ đi chợ | Mình đang đi chợ |
| Họp thứ năm à không thứ sáu | Họp thứ sáu |
| Chào bạn dấu phẩy mình gửi file nhé | Chào bạn, mình gửi file nhé |

- **Nút nổi.** Bấm để nói, bấm lần nữa để dừng. Handy gõ chữ vào cửa sổ bạn đang dùng.
- **Lệnh nói.** Nói "xuống dòng" để sang dòng mới, "dấu phẩy" để ra dấu phẩy, "gửi đi" để bấm Enter.
- **Dọn câu nói vấp.** Bỏ chữ thừa và chữ lặp. Nếu cài thêm AI chạy trên máy thì sửa được cả chỗ nói sai.
- **Chỉnh theo ý bạn.** Màu và cỡ nút, nền sáng hoặc tối, giao diện tiếng Việt hoặc tiếng Anh.

<div align="center">
<img src="docs/images/button-vi.png" width="300" alt="Hồng: đang chờ. Đỏ: đang thu. Vàng: đang xử lý.">
</div>

| Lệnh nói | Dọn câu |
|---|---|
| ![Danh sách lệnh nói](docs/images/commands-vi.png) | ![Trang dọn câu](docs/images/clean-vi.png) |

## Cài đặt

Bạn cần Windows 10 trở lên, và [Handy](https://github.com/cjpais/Handy/releases/latest) đã cài, đã mở ít nhất một lần.

1. Tải và chạy [bộ cài](https://github.com/HieuBigby/Tamu-Handy/releases/latest).
   Bộ cài chưa có chữ ký số nên Windows có thể cảnh báo: bấm **More info**, rồi **Run anyway**.
2. Chọn có tải AI không (khoảng 2,8 GB) và để ở thư mục nào. Bạn có thể làm việc này sau.
3. Bấm **Nối với Handy**. Handy sẽ tắt rồi mở lại một lần.
4. Trong Handy, đặt ngôn ngữ nhận giọng nói là tiếng bạn nói.

## Lệnh nói

| Nói | Kết quả |
|---|---|
| xuống dòng, xuống hàng | sang dòng mới |
| xuống hai dòng, sang đoạn mới | cách một dòng trống |
| gạch đầu dòng | dòng mới có dấu `-` |
| dấu chấm, dấu phẩy, dấu hai chấm, dấu chấm phẩy | `.` `,` `:` `;` |
| dấu ba chấm, dấu chấm hỏi, dấu chấm than | `…` `?` `!` |
| mở ngoặc … đóng ngoặc | `( )` |
| mở ngoặc kép … đóng ngoặc kép | `“ ”` |
| gửi đi, gửi tin nhắn, gửi luôn *(nói riêng một câu)* | bấm Enter |
| xoá câu vừa rồi, bỏ câu vừa rồi, hoàn tác *(nói riêng một câu)* | bấm Ctrl+Z |

<details>
<summary><b>Lệnh nói tiếng Anh</b></summary>

| Nói | Kết quả |
|---|---|
| new line, next line | sang dòng mới |
| new paragraph | cách một dòng trống |
| bullet point | dòng mới có dấu `-` |
| period, full stop, comma, colon, semicolon | `.` `,` `:` `;` |
| ellipsis, question mark, exclamation mark | `…` `?` `!` |
| open bracket … close bracket | `( )` |
| open quote … close quote | `“ ”` |
| send it, send message, send the message *(nói riêng một câu)* | bấm Enter |
| undo that, scratch that, delete that *(nói riêng một câu)* | bấm Ctrl+Z |

</details>

App tự nhận ra câu tiếng Anh hay tiếng Việt. Nói ngôn ngữ khác thì app gõ đúng như Handy nghe được.

Muốn gõ nguyên văn thì dùng phím tắt còn lại của Handy (thường là Ctrl+Shift+Space).

## Hỏi đáp

<details>
<summary><b>Giọng nói của mình có bị gửi đi đâu không?</b></summary>

Tamu-Handy không gửi đi đâu cả. Handy chuyển giọng nói thành chữ ngay trên máy, và Tamu-Handy sửa chữ đó cũng trên máy.
App chỉ vào mạng để tải AI khi bạn bấm, và để hỏi GitHub xem có bản mới không (tắt được).
</details>

<details>
<summary><b>Có bắt buộc phải có AI hay card đồ hoạ không?</b></summary>

Không. Lệnh nói, bỏ chữ thừa và chữ lặp chạy được mà không cần chúng. Chỉ phần sửa chỗ nói sai ("thứ năm à không thứ sáu") mới cần AI.
Khi đang mở, AI chiếm khoảng 3 GB bộ nhớ card đồ hoạ. Rảnh 15 phút thì AI tự tắt.
</details>

<details>
<summary><b>App có sửa gì trong Handy không?</b></summary>

App đổi phím tắt và phần "Xử lý sau" trong cài đặt của Handy, có giữ lại bản cũ. Bấm **Gỡ nối** hoặc gỡ cài đặt thì mọi thứ trở về như trước.
</details>

## Chạy từ mã nguồn

Cần Python 3.10 trở lên:

```powershell
py -m pip install -r requirements.txt
py handy_button.py
```

Chạy thử: `py -m unittest`. Tạo bộ cài: `py packaging\build.py`. Ghi chú thêm: [docs/development.md](docs/development.md).

## Ghi công

[Handy](https://github.com/cjpais/Handy) lo phần nhận giọng nói. Tamu-Handy là dự án độc lập, không phải sản phẩm chính thức của Handy.
AI tuỳ chọn là [Qwen3.5-4B](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF), chạy bằng [llama.cpp](https://github.com/ggml-org/llama.cpp).
Chữ tên app dùng font [Baloo 2](https://github.com/EkType/Baloo2) ([SIL Open Font License](fonts/Baloo2-OFL.txt)).

## Giấy phép

[MIT](LICENSE). Thư viện, font chữ và AI giữ giấy phép riêng, ghi trong [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
