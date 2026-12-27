"""Ngôn ngữ giao diện. Chữ tiếng Việt viết ngay trong code: _("Đóng"); bản tiếng Anh tra ở bảng dưới.
Thiếu câu nào thì test_i18n.py báo."""
LANGUAGES = {"vi": "Tiếng Việt", "en": "English"}
_now = "vi"

EN = {
    # nút nổi, menu, khay
    "Tím": "Purple", "Hồng Handy": "Handy pink", "Xanh dương": "Blue", "Xanh ngọc": "Teal", "Xanh lá": "Green",
    "Hồng đậm": "Hot pink", "Xám": "Grey", "Nhỏ": "Small", "Vừa": "Medium", "Lớn": "Large",
    "Huỷ, không gõ ra": "Cancel, type nothing",
    "Xem các lệnh nói": "Voice commands",
    "Tắt dọn câu nói vấp": "Turn off speech cleanup", "Bật dọn câu nói vấp": "Turn on speech cleanup",
    "Dọn câu nói vấp": "Speech cleanup",
    "Màu nút": "Button colour", "Màu khác…": "Other colour…", "Chọn màu nút": "Choose the button colour",
    "Cỡ nút": "Button size", "Cỡ khác…": "Other size…", "Cài đặt…": "Settings…", "Mở cửa sổ Handy": "Open Handy",
    "Ẩn nút (mở lại ở icon khay)": "Hide button (bring back from the tray)",
    "Thoát nút nổi": "Quit", "Ẩn nút nổi": "Hide floating button", "Hiện nút nổi": "Show floating button",
    "Tự mở cùng Windows": "Start with Windows",
    "Tamu-Handy dùng kèm Handy, nhưng máy này chưa cài Handy.\n\nMở trang tải Handy?":
        "Tamu-Handy works alongside Handy, but Handy is not installed on this computer.\n\nOpen the Handy download page?",
    "Lệnh nói (xuống dòng, dấu phẩy...) không chạy được:\n{error}": "Voice commands (new line, comma...) could not start:\n{error}",
    "Gỡ Tamu-Handy": "Uninstall Tamu-Handy", "Xoá luôn AI đã tải về?": "Also delete the downloaded AI?",
    # cửa sổ cài đặt
    "Cài đặt Tamu-Handy": "Tamu-Handy settings",
    "Chung": "General", "Lệnh nói": "Commands", "Dọn câu": "Cleanup", "Giới thiệu": "About",
    "Giao diện": "Appearance", "Khởi động": "Startup", "Ngôn ngữ": "Language",
    "Nối với Handy": "Connect to Handy", "Gỡ nối": "Disconnect", "Nối": "Connect", "Đang làm…": "Working…",
    "Đã nối. Lệnh nói và phần dọn câu đang hoạt động.": "Connected. Voice commands and speech cleanup are active.",
    "Chưa nối nên chưa có lệnh nói và dọn câu. Handy sẽ tắt rồi mở lại một lần, mục \"Xử lý sau\" của nó chuyển sang "
    "Tamu-Handy. Gỡ nối thì trở về như cũ.":
        "Not connected, so no voice commands or cleanup yet. Handy will restart once and its \"Post Processing\" will use "
        "Tamu-Handy. Disconnecting puts everything back.",
    "Có lỗi, chưa làm được. Bạn thử lại nhé.": "Something went wrong. Please try again.",
    "Đã nối với Handy": "Connected to Handy", "Chưa nối với Handy": "Not connected to Handy",
    "Nút tròn luôn nằm trên màn hình, bấm để nói.": "The round button that stays on screen. Click it to talk.",
    "Nói liền trong câu": "Say these within a sentence", "Nói riêng một câu": "Say these on their own",
    "sang dòng mới": "new line", "cách một dòng trống": "blank line between", "dòng mới có dấu -": "new line starting with -",
    "bấm Enter": "presses Enter", "bấm Ctrl+Z": "presses Ctrl+Z",
    "App tự nhận ra câu tiếng Anh hay tiếng Việt. Nhắc tới lệnh ({example}) thì không bị đổi. Muốn gõ nguyên văn: dùng phím tắt còn lại của Handy (thường là Ctrl+Shift+Space).":
        "The app tells English and Vietnamese sentences apart. Talking about a command ({example}) does not trigger it. To type word for word, use Handy's other shortcut (usually Ctrl+Shift+Space).",
    "Bỏ chữ thừa và sửa chỗ nói sai trước khi gõ ra.": "Removes filler words and fixes slips of the tongue before typing.",
    "Ví dụ": "Examples", "Luôn có": "Built in", "Cần AI": "Needs AI",
    "AI trên máy (không bắt buộc)": "On-device AI (optional)",
    "AI đã sẵn sàng": "AI is ready", "Chưa có AI": "No AI yet", "Đang tải AI": "Downloading the AI",
    "Không thấy AI": "AI not found", "Sẵn sàng tải AI": "Ready to download the AI",
    "Riêng tư, chạy ngay trên máy": "Private, runs on this computer",
    "Không gửi gì ra mạng. Nên có card đồ hoạ còn trống khoảng 3 GB bộ nhớ.":
        "Nothing is sent online. A graphics card with about 3 GB of free memory is recommended.",
    "Đang kiểm tra…": "Checking…",
    "Cần {need}, ổ này còn trống {free}.": "Needs {need}, this drive has {free} free.",
    "Không đủ chỗ, bạn chọn thư mục khác nhé.": "Not enough space, please choose another folder.",
    "Bạn chọn lại thư mục nhé.": "Please choose the folder again.",
    "Chọn thư mục để tải về ({size}), hoặc thư mục đã có sẵn.": "Choose a folder to download it to ({size}), or one that already has it.",
    "Chọn thư mục…": "Choose folder…", "Đổi thư mục…": "Change folder…", "Chọn thư mục để AI": "Choose the AI folder", "Dừng tải": "Stop", "Tải về": "Download",
    "Tải xong, dùng được ngay.": "Downloaded and ready to use.",
    "Đã dừng. Lần sau sẽ tải tiếp phần còn thiếu.": "Stopped. Next time it will continue where it left off.",
    "Phiên bản": "Version", "Kiểm tra": "Check", "Cập nhật": "Update",
    "Tự kiểm tra bản mới": "Check for updates automatically",
    "Mỗi ngày hỏi GitHub một lần. Có bản mới thì báo, không tự cài.": "Asks GitHub once a day. Tells you about a new version, never installs it by itself.",
    "Bạn đang dùng bản mới nhất.": "You have the latest version.",
    "Có bản mới {version}": "New version {version}", "Có Tamu-Handy {version}": "Tamu-Handy {version} is available",
    "Mở Cài đặt, mục Giới thiệu để cập nhật.": "Open Settings, About to update.",
    "Đang tải bản {version}": "Downloading version {version}", "Đang cài bản {version}": "Installing version {version}",
    "App sẽ tự đóng rồi mở lại.": "The app will close and reopen by itself.",
    "Không kiểm tra được: {error}": "Could not check: {error}",
    "Nút nổi, lệnh nói và dọn câu nói vấp, dùng kèm Handy.": "A floating button, voice commands and speech cleanup for Handy.",
    "App nhận giọng nói mà Tamu-Handy dùng kèm. Tamu-Handy không phải sản phẩm chính thức của Handy.":
        "The speech-to-text app Tamu-Handy works with. Tamu-Handy is not an official Handy product.",
    "Mở trang web": "Open website", "Riêng tư": "Privacy",
    "Lời bạn nói được xử lý trên máy này. App chỉ vào mạng để tải AI khi bạn bấm và để kiểm tra bản mới.":
        "What you say is processed on this computer. The app only goes online to download the AI when you ask, and to check for updates.",
    # nối Handy
    "Không còn bản ghi cài đặt cũ của Handy. Bạn tắt \"Xử lý sau\" trong Handy giúp nhé.":
        "The record of Handy's old settings is gone. Please turn off \"Post Processing\" in Handy.",
    "Chưa thấy cài đặt của Handy. Bạn mở Handy, làm xong phần chào mừng của nó rồi thử lại.":
        "Handy's settings were not found. Open Handy, finish its welcome steps, then try again.",
    "Handy đang nghe hoặc đang xử lý. Chờ xong câu này rồi thử lại.": "Handy is listening or working. Wait until it is done, then try again.",
    "Không tắt được Handy. Bạn thoát Handy ở khay hệ thống rồi thử lại.": "Handy could not be closed. Quit it from the system tray, then try again.",
    "Bản Handy này chưa có mục \"Xử lý sau\". Bạn cập nhật Handy rồi thử lại.":
        "This version of Handy has no \"Post Processing\". Update Handy, then try again.",
    "Không sửa được cài đặt của Handy: {error}": "Handy's settings could not be changed: {error}",
    # tải AI
    "Mạng bị ngắt giữa chừng. Bấm tải lại để tải tiếp phần còn thiếu.": "The connection dropped. Press download to continue where it left off.",
    "File tải về bị hỏng nên đã xoá. Bấm tải lại để thử lần nữa.": "The downloaded file was damaged and has been deleted. Press download to try again.",
    "Ổ đĩa này không đủ chỗ trống.": "This drive does not have enough free space.",
    "Không mở được AI: {error}": "The AI could not be started: {error}",
    "Máy thiếu Microsoft Visual C++. Cài từ aka.ms/vs/17/release/vc_redist.x64.exe rồi mở lại app.":
        "Microsoft Visual C++ is missing. Install it from aka.ms/vs/17/release/vc_redist.x64.exe, then reopen the app.",
    "AI không chạy được trên máy này (mã {code}).": "The AI cannot run on this computer (code {code}).",
}


def use(language):
    global _now
    _now = language if language in LANGUAGES else "vi"


def current():
    return _now


def _(text):
    return EN.get(text, text) if _now == "en" else text
