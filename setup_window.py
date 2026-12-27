"""Cửa sổ Cài đặt theo kiểu của Handy: thanh bên trái, thẻ bo góc, công tắc hồng, sáng tối theo Windows.

Tk không có góc bo hay công tắc, nên mọi thứ được vẽ lên một canvas: hình bằng PIL (vẽ to gấp 4 rồi thu nhỏ),
chữ bằng Tk, icon trong icons.py. Có gì đổi thì vẽ lại cả trang. Màu và kích thước lấy theo theme.css và Sidebar.tsx của Handy.
"""
import ctypes
import os
import re
import threading
import tkinter as tk
import webbrowser
import winreg
from tkinter import filedialog, font as tkfont

from PIL import Image, ImageDraw, ImageFont, ImageTk

import ai_files
import connect_handy
import i18n
import icons
from app_paths import FONTS
from cleanup import SHOWN, SHOWN_EN
from i18n import _
from spoken import HELP_ALONE, HELP_ALONE_EN, HELP_INLINE, HELP_INLINE_EN

WIDTH, HEIGHT, SIDE, FOOT = 740, 600, 158, 36
LEFT, RIGHT = SIDE + 16, WIDTH - 20            # mép thẻ
PAGES = (("general", "Chung"), ("commands", "Lệnh nói"), ("clean", "Dọn câu"), ("about", "Giới thiệu"))      # icon: icons.py
HANDY_SITE = "https://github.com/cjpais/Handy"
S = 4


def mix(front, back, amount):
    a, b = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (front, back))
    return "#%02x%02x%02x" % tuple(round(x * amount + y * (1 - amount)) for x, y in zip(a, b))


def theme(dark):
    text, back = ("#fbfbfb", "#2c2b29") if dark else ("#0f0f0f", "#fbfbfb")
    return {"dark": dark, "text": text, "back": back, "pink": "#f28cbb" if dark else "#faa2ca", "strong": "#da5893",
            "ink": mix(text, back, 0.62), "line": mix("#808080", back, 0.2), "edge": mix("#808080", back, 0.8),
            "wash": mix("#808080", back, 0.1), "error": "#f87171" if dark else "#dc2626",
            "ok": "#86c9a4" if dark else "#2f7d5b"}


def windows_is_dark():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as k:
            return winreg.QueryValueEx(k, "AppsUseLightTheme")[0] == 0
    except OSError:
        return False


def gigabytes(count):
    number = f"{count / 1e9:.1f}"
    return (number if i18n.current() == "en" else number.replace(".", ",")) + " GB"


def short(path, limit=52):
    return path if len(path) <= limit else path[:18] + "…" + path[-(limit - 19):]


class SetupWindow:
    """app: những việc cửa sổ này nhờ handy_button.py làm (đổi màu, cỡ, ngôn ngữ, nhớ thư mục AI...)."""

    def __init__(self, root, app):
        self.root, self.app = root, app
        self.win = self.download = None
        self.page, self.list_open = "general", False
        self.folder = self.target = None       # AI đang dùng / nơi sẽ tải vào
        self.busy, self.handy_problem, self.ai_message = False, None, None
        self.images = {}
        self.sliding = False
        self.spoken = None                     # xem lệnh nói tiếng nào, None = theo ngôn ngữ giao diện

    def show(self, page=None, start=False):
        saved = self.app.saved
        self.folder, self.target = saved.get("ai_folder"), self.target or saved.get("ai_pending")
        self.page = page or self.page
        self.list_open = False
        if not self.is_open():
            self._build()
        if start:
            self.page = "clean"
            self._start()
        self.draw()
        self.win.deiconify()
        self.win.lift()
        self.win.focus_force()

    def is_open(self):
        return bool(self.win and self.win.winfo_exists())

    def _build(self):
        w = self.win = tk.Toplevel(self.root)
        w.withdraw()
        w.resizable(False, False)
        self.cv = tk.Canvas(w, width=WIDTH, height=HEIGHT, highlightthickness=0)
        self.cv.pack()
        self.colors = theme(windows_is_dark())
        self.fonts = {"text": tkfont.Font(w, family="Segoe UI", size=-13),
                      "bold": tkfont.Font(w, family="Segoe UI Semibold", size=-14),
                      "small": tkfont.Font(w, family="Segoe UI", size=-12),
                      "head": tkfont.Font(w, family="Segoe UI", size=-13),
                      "tiny": tkfont.Font(w, family="Segoe MDL2 Assets", size=-11)}
        w.bind("<FocusIn>", self._check_theme)
        w.bind("<Escape>", lambda e: w.destroy())
        self.cv.bind("<Button-1>", self._click_away)
        self.cv.bind("<B1-Motion>", self._drag_size)
        self.cv.bind("<ButtonRelease-1>", self._drop_size)
        w.update_idletasks()
        w.geometry(f"+{(w.winfo_screenwidth() - WIDTH) // 2}+{(w.winfo_screenheight() - HEIGHT) // 2 - 20}")

    def _check_theme(self, event):
        if event.widget is self.win and windows_is_dark() != self.colors["dark"]:
            self.colors = theme(windows_is_dark())
            self.draw()

    def _click_away(self, event):
        if self.list_open and "list" not in self.cv.gettags("current"):
            self.list_open = False
            self.root.after_idle(self.draw)

    # ---- các mảnh để vẽ

    def _image(self, key, make):
        if key not in self.images:
            self.images[key] = ImageTk.PhotoImage(make(), master=self.win)
        return self.images[key]

    def _box(self, w, h, r, fill, edge):
        def make():
            img = Image.new("RGBA", (w * S, h * S))
            ImageDraw.Draw(img).rounded_rectangle((0, 0, w * S - 1, h * S - 1), r * S, fill, edge, S if edge else 0)
            return img.resize((w, h), Image.LANCZOS)
        return self._image((w, h, r, fill, edge), make)

    def shape(self, x, y, w, h, r, fill, edge=None, command=None, hover=None, tag=""):
        """Hình bo góc; có command thì bấm được, hover = (nền, viền) lúc rê chuột."""
        w, h = round(w), round(h)
        item = self.cv.create_image(round(x), round(y), anchor="nw", image=self._box(w, h, r, fill, edge), tags=tag,
                                    state="normal" if command else "disabled")
        if command:
            if hover:
                self.cv.itemconfig(item, activeimage=self._box(w, h, r, *hover))
            self.cv.tag_bind(item, "<ButtonRelease-1>", lambda e: self.root.after_idle(command))
            self.cv.tag_bind(item, "<Enter>", lambda e: self.cv.config(cursor="hand2"))
            self.cv.tag_bind(item, "<Leave>", lambda e: self.cv.config(cursor=""))
        return item

    def text(self, x, y, text, font="text", color="text", anchor="w", width=0):
        # disabled: chữ nằm trên nút vẫn để chuột xuống tới nút
        return self.cv.create_text(x, y, text=text, font=self.fonts[font], fill=self.colors.get(color, color), anchor=anchor,
                                   width=width, state="disabled", disabledfill=self.colors.get(color, color))

    def button(self, right, middle, label, command, strong=False, enabled=True):
        """Nút, căn theo mép phải. Trả về mép trái."""
        c, w = self.colors, self.fonts["bold"].measure(label) + 28
        if strong and enabled:
            look, hover, ink = (c["strong"], None), (mix(c["strong"], c["back"], 0.85), None), "#ffffff"
        else:
            look, ink = (c["wash"], c["line"] if not enabled else c["edge"]), "text" if enabled else "edge"
            hover = (mix(c["pink"], c["back"], 0.25), c["pink"])
        self.shape(right - w, middle - 16, w, 32, 8, *look, command=command if enabled else None, hover=hover)
        self.text(right - w / 2, middle - 1, label, "bold", ink, "center")
        return right - w

    def chip(self, x, middle, label, fill=None, ink="text"):
        """Nhãn nhỏ bo góc. Trả về mép phải."""
        w = self.fonts["text"].measure(label) + 16
        self.shape(x, middle - 13, w, 26, 6, fill or self.colors["wash"])
        self.text(x + w / 2, middle - 1, label, "text", ink, "center")
        return x + w

    def switch(self, right, middle, on, command):
        c = self.colors
        self.shape(right - 40, middle - 11, 40, 22, 11, c["strong"] if on else c["line"], command=command)
        self.shape(right - (20 if on else 38), middle - 9, 18, 18, 9, "#ffffff", None if on else c["edge"])

    def card(self, y, title, rows):
        """Một nhóm như của Handy: tiêu đề nhỏ, thẻ bo góc, mỗi dòng (tên, giải thích, chỗ chừa bên phải, vẽ gì ở đó)."""
        self.text(LEFT + 15, y + 8, title.upper(), "head", "ink")
        top = y = y + 24
        for number, (name, note, room, draw) in enumerate(rows):
            if number:
                self.cv.create_line(LEFT + 1, y, RIGHT - 1, y, fill=self.colors["line"])
            width, start = RIGHT - LEFT - 32 - room, y
            y += 12 if name else 0
            for words, font, color in ((name, "bold", "text"), (note, "small", "ink")):
                if words:
                    y = self.cv.bbox(self.text(LEFT + 16, y, words, font, color, "nw", width))[3] + 1
            y = max(y + 11, start + 47)
            if draw:
                draw(RIGHT - 16, (start + y) // 2)
        back = self.shape(LEFT, top, RIGHT - LEFT, y - top, 8, self.colors["back"], self.colors["line"])
        self.cv.tag_lower(back)
        return y + 18

    # ---- khung chung

    def draw(self):
        if not self.is_open():
            return
        c, cv = self.colors, self.cv
        self.win.title(_("Cài đặt Tamu-Handy"))
        ctypes.windll.dwmapi.DwmSetWindowAttribute(ctypes.c_void_p(int(self.win.frame(), 16)), 20,
                                                   ctypes.byref(ctypes.c_int(c["dark"])), 4)       # thanh tiêu đề tối
        cv.delete("all")
        cv.config(bg=c["back"], cursor="")
        if len(self.images) > 300:             # thanh tiến trình tạo nhiều hình
            self.images.clear()
        cv.create_line(SIDE, 0, SIDE, HEIGHT - FOOT, fill=c["line"])
        cv.create_image(SIDE // 2, 36, image=self._image("logo" + c["pink"], self._logo), state="disabled")
        cv.create_line(8, 70, SIDE - 8, 70, fill=c["line"])
        for number, (page, name) in enumerate(PAGES):
            y, active = 79 + number * 43, page == self.page
            pink = mix(c["pink"], c["back"], 0.8)
            self.shape(8, y, SIDE - 16, 39, 8, pink if active else c["back"], command=lambda p=page: self._open(p),
                       hover=(pink if active else c["line"], None))
            ink = "#0f0f0f" if active else "text"
            look = ("#382731", "#ffffff", pink) if active else ("#fbfbfb", c["strong"], c["back"]) if c["dark"] else \
                ("#382731", c["pink"], c["back"])
            cv.create_image(28, y + 20, image=self._image((page, *look), lambda: icons.draw(page, *look)), state="disabled")
            self.text(49, y + 19, _(name), "bold", ink)
        cv.create_line(0, HEIGHT - FOOT, WIDTH, HEIGHT - FOOT, fill=c["line"])
        self.on = connect_handy.connected()
        self.shape(16, HEIGHT - FOOT // 2 - 4, 8, 8, 4, c["ok"] if self.on else c["edge"])
        self.text(31, HEIGHT - FOOT // 2 - 1, _("Đã nối với Handy") if self.on else _("Chưa nối với Handy"), "small", "ink")
        new = self.app.update.new
        label = _("Có bản mới {version}").format(version=new["version"]) if new else f"v{self.app.version}"
        width = self.fonts["small"].measure(label)
        self.shape(WIDTH - width - 28, HEIGHT - FOOT + 6, width + 20, FOOT - 12, 6, c["strong"] if new else c["back"],
                   command=lambda: self._open("about"), hover=(mix(c["strong"], c["back"], 0.85) if new else c["line"], None))
        self.text(WIDTH - 18, HEIGHT - FOOT // 2 - 1, label, "small", "#ffffff" if new else "ink", "e")
        self.overlay = None
        getattr(self, "_page_" + self.page)()
        if self.overlay:
            self.overlay()

    def _logo(self):
        """Tên app bằng font Baloo 2, cùng font với trang Lười kể chuyện."""
        face = ImageFont.truetype(os.path.join(FONTS, "Baloo2.ttf"), 23 * S)
        face.set_variation_by_axes([800])
        img = Image.new("RGBA", (144 * S, 46 * S))
        ImageDraw.Draw(img).text((72 * S, 24 * S), "Tamu-Handy", font=face, anchor="mm", fill=self.colors["pink"],
                                 stroke_width=round(1.5 * S), stroke_fill="#382731")
        return img.resize((144, 46), Image.LANCZOS)

    def _open(self, page):
        self.page, self.list_open = page, False
        self.draw()

    def _do(self, action, *args):
        action(*args)
        self.draw()

    # ---- trang Chung

    def _page_general(self):
        app = self.app
        note = _("Đang làm…") if self.busy else self.handy_problem or (
            _("Đã nối. Lệnh nói và phần dọn câu đang hoạt động.") if self.on else
            _("Chưa nối nên chưa có lệnh nói và dọn câu. Handy sẽ tắt rồi mở lại một lần, mục \"Xử lý sau\" của nó chuyển sang "
              "Tamu-Handy. Gỡ nối thì trở về như cũ."))
        y = self.card(18, "Handy", [(_("Nối với Handy"), note, 130, lambda x, m: self.button(
            x, m, _("Gỡ nối") if self.on else _("Nối"), self._switch_handy, strong=not self.on, enabled=not self.busy))])
        y = self.card(y, _("Giao diện"), [
            (_("Ngôn ngữ"), None, 200, self._language), (_("Màu nút"), None, 330, self._swatches),
            (_("Cỡ nút"), None, 400, self._sizes),
            (_("Hiện nút nổi"), _("Nút tròn luôn nằm trên màn hình, bấm để nói."), 60,
             lambda x, m: self.switch(x, m, app.saved["visible"], lambda: self._do(app.show, not app.saved["visible"])))])
        self.card(y, _("Khởi động"), [
            (_("Tự mở cùng Windows"), None, 60,
             lambda x, m: self.switch(x, m, app.autostart_on(), lambda: self._do(app.switch_autostart)))])

    def _language(self, right, middle):
        c, w, x = self.colors, 180, right - 180
        self.shape(x, middle - 16, w, 32, 6, c["wash"], c["pink"] if self.list_open else c["edge"], self._toggle_list,
                   (mix(c["pink"], c["back"], 0.15), c["pink"]), "list")
        self.text(x + 12, middle - 1, i18n.LANGUAGES[i18n.current()], "bold")
        self.text(right - 18, middle, "\ue70d", "tiny", "text", "center")
        if self.list_open:
            def overlay():
                self.shape(x, middle + 20, w, 8 + 32 * len(i18n.LANGUAGES), 8, c["back"], c["edge"])
                for number, (code, name) in enumerate(i18n.LANGUAGES.items()):
                    y, mine = middle + 24 + number * 32, code == i18n.current()
                    pink = mix(c["pink"], c["back"], 0.3)
                    self.shape(x + 4, y, w - 8, 32, 6, pink if mine else c["back"], None,
                               lambda code=code: self._pick_language(code), (pink if mine else c["line"], None), "list")
                    self.text(x + 14, y + 15, name, "bold")
            self.overlay = overlay

    def _toggle_list(self):
        self.list_open = not self.list_open
        self.draw()

    def _pick_language(self, code):
        self.list_open, self.handy_problem, self.ai_message = False, None, None
        self._do(self.app.set_language, code)

    def _swatches(self, right, middle):
        app, c = self.app, self.colors
        now, x = app.color(), self.button(right, middle, _("Màu khác…"), lambda: self._do(app.pick_color, self.win)) - 12
        for color in reversed(list(app.colors.values())):
            if color == now:                   # vòng quanh màu đang dùng
                self.shape(x - 26, middle - 13, 26, 26, 13, c["back"], c["text"])
            self.shape(x - 22, middle - 9, 18, 18, 9, color, command=lambda n=color: self._do(app.set_color, n),
                       hover=(mix(color, c["back"], 0.75), None))
            x -= 28

    def _sizes(self, right, middle):
        app, c = self.app, self.colors
        for name, size in reversed(list(app.sizes.items())):
            mine, w = size == app.saved["size"], self.fonts["bold"].measure(_(name)) + 26
            pink = mix(c["pink"], c["back"], 0.8)
            self.shape(right - w, middle - 15, w, 30, 8, pink if mine else c["wash"], None if mine else c["line"],
                       lambda n=size: self._do(app.set_size, n), (pink if mine else c["line"], None))
            self.text(right - w / 2, middle - 1, _(name), "bold", "#0f0f0f" if mine else "text", "center")
            right -= w + 6
        self.text(right - 6, middle - 1, f"{app.saved['size']} px", "text", "ink", "e")
        low, high = app.size_range
        self.track = x, width = right - 212, 150
        at = round((app.saved["size"] - low) / (high - low) * width)
        self.shape(x, middle - 3, width, 6, 3, c["line"])
        self.shape(x, middle - 3, max(6, at), 6, 3, c["strong"])
        self.shape(x + at - 9, middle - 9, 18, 18, 9, "#ffffff", c["strong"])
        # vùng bấm trong suốt, rộng hơn thanh kéo cho dễ trúng
        area = self.shape(x - 10, middle - 14, width + 20, 28, 4, "#00000000", command=lambda: None)
        self.cv.tag_bind(area, "<Button-1>", self._grab_size)

    def _grab_size(self, event):
        self.sliding = True
        self._drag_size(event)

    def _drag_size(self, event):
        if self.sliding:
            (low, high), (x, width) = self.app.size_range, self.track
            size = low + 2 * round(min(max((event.x - x) / width, 0), 1) * (high - low) / 2)
            if size != self.app.saved["size"]:
                self.root.after_idle(self.app.set_size, size)      # set_size tự vẽ lại cửa sổ

    def _drop_size(self, _event):
        self.sliding = False

    def _switch_handy(self):
        on, result = not self.on, []
        self.busy, self.handy_problem = True, None
        self.draw()
        work = threading.Thread(target=lambda: result.append(connect_handy.switch(on)), daemon=True)
        work.start()

        def wait():
            if work.is_alive():
                return self.root.after(100, wait)
            self.busy = False
            self.handy_problem = result[0] if result else _("Có lỗi, chưa làm được. Bạn thử lại nhé.")
            self.draw()
        wait()

    # ---- trang Lệnh nói

    def _page_commands(self):
        spoken, right, c = self.spoken or i18n.current(), RIGHT, self.colors
        for code, name in (("en", "English"), ("vi", "Tiếng Việt")):
            w = self.fonts["bold"].measure(name) + 22
            self.shape(right - w, 12, w, 26, 7, c["pink"] if code == spoken else c["wash"],
                       command=lambda n=code: self._show_spoken(n), hover=(mix(c["pink"], c["back"], 0.5), None))
            self.text(right - w / 2, 24, name, "bold", "#0f0f0f" if code == spoken else "text", "center")
            right -= w + 6
        inline, alone = (HELP_INLINE_EN, HELP_ALONE_EN) if spoken == "en" else (HELP_INLINE, HELP_ALONE)
        y = 18
        for title, rows in ((_("Nói liền trong câu"), inline), (_("Nói riêng một câu"), alone)):
            self.text(LEFT + 15, y + 8, title.upper(), "head", "ink")
            top = y = y + 24
            for number, (say, get) in enumerate(rows):
                if number:
                    self.cv.create_line(LEFT + 1, y, RIGHT - 1, y, fill=self.colors["line"])
                x = LEFT + 14
                for part in re.split(r", |( … )", say):
                    if part and part.strip() == "…":
                        self.text(x + 1, y + 18, "…", "text", "ink")
                        x += 18
                    elif part:
                        x = self.chip(x, y + 18, part) + 6
                self.text(RIGHT - 16, y + 17, _(get), "bold", "strong", "e")
                y += 37
            self.cv.tag_lower(self.shape(LEFT, top, RIGHT - LEFT, y - top, 8, self.colors["back"], self.colors["line"]))
            y += 14
        self.text(LEFT + 15, y, _("App tự nhận ra câu tiếng Anh hay tiếng Việt. Nhắc tới lệnh ({example}) thì không bị đổi. Muốn gõ "
                                  "nguyên văn: dùng phím tắt còn lại của Handy (thường là Ctrl+Shift+Space).").format(
                                      example='"add a comma"' if spoken == "en" else '"bấm nút xuống dòng"'), "small", "ink", "nw", RIGHT - LEFT - 30)

    def _show_spoken(self, code):
        self.spoken = code
        self.draw()

    # ---- trang Dọn câu

    def _page_clean(self):
        app = self.app
        y = self.card(18, _("Dọn câu"), [
            (_("Dọn câu nói vấp"), _("Bỏ chữ thừa và sửa chỗ nói sai trước khi gõ ra."), 60,
             lambda x, m: self.switch(x, m, app.saved["clean"], lambda: self._do(app.switch_clean)))])
        y = self.card(y, _("Ví dụ"), [(None, None, 0, lambda x, m, e=e: self._example(m, *e)) for e in (SHOWN_EN if i18n.current() == "en" else SHOWN)])
        loading = bool(self.download and self.download.state == "running")
        name, note, enough = self._ai_status(loading)
        if self.ai_message:
            note = f"{self.ai_message}\n{note}"
        rows = [(name, note, 270 if self.target and not loading else 160, lambda x, m: self._ai_buttons(x, m, loading, enough))]
        if loading:
            rows.append((None, None, 0, lambda x, m: self._progress(m, self.download.done / self.download.total)))
        rows.append((_("Riêng tư, chạy ngay trên máy"),
                     _("Không gửi gì ra mạng. Nên có card đồ hoạ còn trống khoảng 3 GB bộ nhớ."), 0, None))
        self.card(y, _("AI trên máy (không bắt buộc)"), rows)

    def _example(self, middle, said, typed, needs_ai):
        c = self.colors
        self.text(LEFT + 16, middle - 1, said, "text", "ink")
        self.text(LEFT + 222, middle - 1, "→", "bold", "strong")
        self.text(LEFT + 248, middle - 1, typed, "bold")
        label = _("Cần AI") if needs_ai else _("Luôn có")
        self.chip(RIGHT - 14 - self.fonts["text"].measure(label) - 16, middle, label, mix(c["pink"], c["back"], 0.35) if needs_ai else None)

    def _ai_buttons(self, right, middle, loading, enough):
        if loading:
            self.button(right, middle, _("Dừng tải"), self.download.cancel.set)
            return
        if self.target:
            right = self.button(right, middle, _("Tải về"), self._start, strong=True, enabled=enough) - 8
        self.button(right, middle, _("Đổi thư mục…") if self.target or self.folder else _("Chọn thư mục…"), self._choose)

    def _progress(self, middle, part):
        width = RIGHT - LEFT - 32
        self.shape(LEFT + 16, middle - 4, width, 8, 4, self.colors["line"])
        self.shape(LEFT + 16, middle - 4, max(8, width * part), 8, 4, self.colors["strong"])

    def _ai_status(self, loading):
        """(tên, giải thích, có đủ chỗ để tải không)"""
        if loading:
            done, total = self.download.done, self.download.total
            progress = f"{gigabytes(done)} / {gigabytes(total)}" if done < total else _("Đang kiểm tra…")
            return _("Đang tải AI"), f"{short(self.download.folder)}\n{progress}", True
        if self.target:
            need, free = ai_files.still_needed(self.target), ai_files.free_space(self.target)
            enough = free >= need + ai_files.SPARE
            note = short(self.target) + "\n" + _("Cần {need}, ổ này còn trống {free}.").format(need=gigabytes(need), free=gigabytes(free))
            return _("Sẵn sàng tải AI") if enough else _("Chưa có AI"), \
                note if enough else note + " " + _("Không đủ chỗ, bạn chọn thư mục khác nhé."), enough
        if ai_files.installed(self.folder):
            return _("AI đã sẵn sàng"), short(self.folder), True
        if self.folder:
            return _("Không thấy AI"), short(self.folder) + "\n" + _("Bạn chọn lại thư mục nhé."), True
        return _("Chưa có AI"), _("Chọn thư mục để tải về ({size}), hoặc thư mục đã có sẵn.").format(
            size=gigabytes(ai_files.MODEL[1] + ai_files.PROGRAM[1])), True

    def _choose(self):
        chosen = filedialog.askdirectory(parent=self.win, title=_("Chọn thư mục để AI"), mustexist=False)
        if chosen:
            self.ai_message = None
            self.use(os.path.normpath(chosen))
            self.draw()

    def use(self, chosen):
        """Thư mục đã có AI thì dùng luôn, chưa có thì nhớ làm nơi sẽ tải vào."""
        found = ai_files.find(chosen)
        if found:
            self.folder, self.target = found, None
            self.app.set_ai(found)
        else:
            self.target = ai_files.target(chosen)
        return found

    def _start(self):
        self.app.set_pending(self.target)
        self.ai_message, self.download = None, ai_files.Download(self.target)
        self.draw()
        self.root.after(200, self._watch, self.download)

    def _watch(self, download):
        if download.state == "running":
            self.root.after(250, self._watch, download)
        elif download.state == "ok":
            self.folder, self.target = download.folder, None
            self.app.set_ai(download.folder)
            self.ai_message = _("Tải xong, dùng được ngay.")
        else:
            self.ai_message = download.error or _("Đã dừng. Lần sau sẽ tải tiếp phần còn thiếu.")
        if self.page == "clean":
            self.draw()

    # ---- trang Giới thiệu

    def _update_status(self, update):
        """(tên, giải thích, chữ trên nút, việc nút làm)"""
        name = "Tamu-Handy " + self.app.version
        if update.state == "checking":
            return name, _("Đang kiểm tra…"), _("Kiểm tra"), None
        if update.state == "downloading":
            total = update.new["file"][1]
            return _("Đang tải bản {version}").format(version=update.new["version"]), \
                f"{update.done / 1e6:.0f} / {total / 1e6:.0f} MB", _("Dừng tải"), update.cancel.set
        if update.state == "installing":
            return _("Đang cài bản {version}").format(version=update.new["version"]), _("App sẽ tự đóng rồi mở lại."), None, None
        if update.new:
            notes = "\n".join(line[:70] for line in update.new["notes"].splitlines()[:3])
            return _("Có bản mới {version}").format(version=update.new["version"]), update.error or notes or None, \
                _("Cập nhật"), self.app.get_update
        note = update.error if update.state == "error" else _("Bạn đang dùng bản mới nhất.") if update.state == "latest" else None
        return name, note, _("Kiểm tra"), update.check

    def _page_about(self):
        update, c = self.app.update, self.colors
        name, note, label, command = self._update_status(update)
        rows = [(name, note, 170, (lambda x, m: self.button(x, m, label, command, strong=label == _("Cập nhật"),
                                                           enabled=bool(command))) if label else None)]
        if update.state == "downloading":
            rows.append((None, None, 0, lambda x, m: self._progress(m, update.done / update.new["file"][1])))
        rows.append((_("Tự kiểm tra bản mới"), _("Mỗi ngày hỏi GitHub một lần. Có bản mới thì báo, không tự cài."), 60,
                     lambda x, m: self.switch(x, m, self.app.saved["check_updates"], lambda: self._do(self.app.switch_updates))))
        y = self.card(18, _("Phiên bản"), rows)
        self.card(y, _("Giới thiệu"), [
            ("Tamu-Handy", _("Nút nổi, lệnh nói và dọn câu nói vấp, dùng kèm Handy."), 0, None),
            ("Handy", _("App nhận giọng nói mà Tamu-Handy dùng kèm. Tamu-Handy không phải sản phẩm chính thức của Handy."), 160,
             lambda x, m: self.button(x, m, _("Mở trang web"), lambda: webbrowser.open(HANDY_SITE))),
            (_("Riêng tư"), _("Lời bạn nói được xử lý trên máy này. App chỉ vào mạng để tải AI khi bạn bấm và để kiểm tra bản mới."), 0, None)])
