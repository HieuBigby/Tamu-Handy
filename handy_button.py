"""Nút nổi cho Handy: bấm để nói, bấm lần nữa để dừng.

Không sửa gì trong Handy: ra lệnh và xem trạng thái (chờ / đang thu / đang xử lý) qua handy_link.py,
nên bấm phím tắt của Handy thì nút cũng đổi theo.
Khi đã nối (connect_handy.py), Handy gửi câu vừa nghe sang server.py để đổi lệnh nói thành dấu
và dọn chỗ nói vấp (cleanup.py, có AI chạy trên máy trong local_ai.py).
"""
import ctypes
import json
import os
import queue
import re
import sys
import threading
import time
import tkinter as tk
import webbrowser
import winreg
from ctypes import wintypes
from tkinter import colorchooser
from types import SimpleNamespace

from PIL import Image, ImageDraw, ImageTk

import ai_files
import cleanup
import connect_handy
import handy_link
import i18n
import local_ai
import server
import updater
from app_paths import DATA, FROZEN
from i18n import _
from setup_window import SetupWindow
from smooth_pill import S, SmoothPill

APP_VERSION = "0.6.0"
STATE_PATH = os.path.join(DATA, "state.json")
CHOSEN_AI = os.path.join(DATA, "ai_folder.txt")        # bộ cài ghi lựa chọn của người dùng vào hai file này
CHOSEN_LANGUAGE = os.path.join(DATA, "language.txt")
HANDY_PAGE = "https://github.com/cjpais/Handy/releases/latest"
RUN_KEY, RUN_NAME = r"Software\Microsoft\Windows\CurrentVersion\Run", "Tamu-Handy"

SIZE = 40                      # cỡ gốc, mọi số đo trong render tính theo cỡ này
SIZES = {"Nhỏ": 30, "Vừa": SIZE, "Lớn": 56}
SIZE_RANGE = (24, 96)           # thanh kéo trong Cài đặt; luôn là số chẵn để tâm nút không lệch
COLORS = {"idle": "#faa2ca", "rec": "#ed4245", "busy": "#faa61a"}     # "idle" đổi được trong menu Màu nút
IDLE_COLORS = {"Hồng Handy": "#faa2ca", "Tím": "#6d4aff", "Xanh dương": "#2f80ed", "Xanh ngọc": "#12a594", "Xanh lá": "#3ba55d",
               "Hồng đậm": "#e64a9e", "Xám": "#6b7280"}

user32 = ctypes.WinDLL("user32")
user32.FindWindowW.restype = wintypes.HWND
user32.GetForegroundWindow.restype = wintypes.HWND
user32.SetForegroundWindow.argtypes = [wintypes.HWND]
user32.GetAncestor.restype, user32.GetAncestor.argtypes = wintypes.HWND, [wintypes.HWND, wintypes.UINT]
user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
user32.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.LONG]
user32.MonitorFromPoint.restype = ctypes.c_void_p


SHIFT, CTRL, ALT, ENTER, Z = 0x10, 0x11, 0x12, 0x0D, 0x5A
KEYS = {"newline": (SHIFT, ENTER), "undo": (CTRL, Z), "send": (ENTER,)}   # Enter không thôi sẽ gửi tin


def wait_until(ready, seconds):
    deadline = time.time() + seconds
    while not ready():
        if time.time() > deadline:
            return False
        time.sleep(0.02)
    return True


def press_instead(name, count):
    """Cả câu là một lệnh: bảo Handy bỏ câu này rồi tự bấm phím thay cho nó."""
    if not handy_link.send("--cancel"):
        return
    # người dùng có thể còn giữ Ctrl+Space: chờ nhả ra kẻo Enter thành Ctrl+Enter
    if not wait_until(lambda: not any(user32.GetAsyncKeyState(k) & 0x8000 for k in (SHIFT, CTRL, ALT)), 3):
        return
    for _ in range(count):
        for key in KEYS[name]:
            user32.keybd_event(key, 0, 0, 0)
        for key in reversed(KEYS[name]):
            user32.keybd_event(key, 0, 2, 0)
        time.sleep(0.02)


def ink(color):
    """Màu hình vẽ bên trong: trắng, hoặc đen khi nền quá sáng."""
    red, green, blue = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return "#1e1f22" if 0.299 * red + 0.587 * green + 0.114 * blue > 170 else "white"


def render(state, tick=0, hover=False, size=SIZE):
    k = size / SIZE * S                        # một đơn vị vẽ bằng mấy điểm ảnh
    thin, thick = round(k), round(2 * k)
    img = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = SIZE / 2

    def box(x1, y1, x2, y2):
        return [round(v * k) for v in (x1, y1, x2, y2)]

    def circle(r, **kw):
        d.ellipse(box(c - r, c - r, c + r, c + r), **kw)

    circle(18, fill="#1e1f22", outline="#6b6e76" if hover else "#3a3c41", width=thin)
    if state == "rec":                         # vòng sáng lan ra khi đang thu
        circle(14 + (tick % 16) / 16 * 4, outline=COLORS["rec"], width=thin)
    circle(13, fill=COLORS[state])
    if state == "idle":                        # biểu tượng mic
        pen = ink(COLORS["idle"])
        d.rounded_rectangle(box(c - 3, c - 8, c + 3, c + 3), radius=3 * k, fill=pen)
        d.arc(box(c - 6, c - 6, c + 6, c + 6), 0, 180, fill=pen, width=thick)
        d.line(box(c, c + 5, c, c + 9), fill=pen, width=thick)
    elif state == "rec":                       # ô vuông = dừng
        d.rounded_rectangle(box(c - 5, c - 5, c + 5, c + 5), radius=k, fill="white")
    else:                                      # vòng xoay khi đang xử lý
        start = (tick * 24) % 360
        d.arc(box(c - 7, c - 7, c + 7, c + 7), start, start + 250, fill="white", width=thick)
    return img.resize((size, size), Image.LANCZOS)


class RoundButton(SmoothPill):
    def draw(self, state, tick=0, hover=False):
        self.img = render(state, tick, hover, self.w)
        self._push()
        self.root.attributes("-alpha", 0.01)


def take(path):
    """Đọc một lựa chọn do bộ cài để lại rồi xoá file đó."""
    try:
        with open(path, encoding="utf-8-sig") as f:
            text = f.read().strip()
        os.remove(path)
        return text
    except OSError:
        return ""


def load_saved():
    try:
        with open(STATE_PATH, encoding="utf-8") as f:
            saved = json.load(f)
        return saved if isinstance(saved, dict) else {}
    except (OSError, ValueError):
        return {}


def save_state(saved):
    with open(STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(saved, f)


def launch_command():
    if FROZEN:
        return f'"{sys.executable}"'
    pythonw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    return f'"{pythonw}" "{os.path.abspath(__file__)}"'


def autostart_on():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            return winreg.QueryValueEx(k, RUN_NAME)[0] == launch_command()
    except OSError:
        return False


def set_autostart(on):
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
        if on:
            winreg.SetValueEx(k, RUN_NAME, 0, winreg.REG_SZ, launch_command())
        else:
            try:
                winreg.DeleteValue(k, RUN_NAME)
            except FileNotFoundError:
                pass


def on_screen(x, y):
    return bool(user32.MonitorFromPoint(wintypes.POINT(int(x) + SIZE // 2, int(y) + SIZE // 2), 0))


def close_running():
    """Bảo Tamu-Handy đang chạy thoát đàng hoàng (bộ cài gọi trước khi cập nhật hoặc gỡ)."""
    user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    # tìm cả theo loại cửa sổ (của Tk), để không đóng nhầm cửa sổ thư mục cùng tên
    def window():
        return user32.FindWindowW("TkTopLevel", "Tamu-Handy")

    hwnd = window()
    if hwnd:
        user32.PostMessageW(hwnd, 0x10, 0, 0)          # WM_CLOSE
        wait_until(lambda: not window(), 6)
        time.sleep(0.5)


def uninstall(silent):
    """Trả Handy về như cũ, và hỏi có xoá AI đã tải không."""
    close_running()
    saved = load_saved()
    i18n.use(saved.get("lang"))
    problem = connect_handy.switch(False)
    if silent:
        return
    if problem:
        user32.MessageBoxW(None, problem, _("Gỡ Tamu-Handy"), 0x40030)
    for folder in {saved.get("ai_folder"), saved.get("ai_pending")} - {None}:
        ours = os.path.basename(folder).lower() == ai_files.SUBFOLDER.lower() and os.path.isdir(folder)
        if ours and user32.MessageBoxW(None, _("Xoá luôn AI đã tải về?") + "\n\n" + folder, _("Gỡ Tamu-Handy"), 0x40024) == 6:
            ai_files.remove(folder)


def main():
    ctypes.WinDLL("kernel32").SetDllDirectoryW(None)      # để Handy và AI không nạp nhầm thư viện của app này
    if "--quit" in sys.argv:
        return close_running()
    if "--uninstall" in sys.argv:
        return uninstall("--silent" in sys.argv)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.CreateMutexW.restype = wintypes.HANDLE
    mutex = kernel32.CreateMutexW(None, False, "TamuHandyMutex")     # giữ tới khi thoát
    if not mutex or ctypes.get_last_error() == 183:
        return
    saved = {"visible": True, "clean": True, "check_updates": True, **load_saved()}
    saved["lang"] = take(CHOSEN_LANGUAGE) or saved.get("lang", "vi")
    i18n.use(saved["lang"])
    if not os.path.exists(handy_link.HANDY):
        if user32.MessageBoxW(None, _("Tamu-Handy dùng kèm Handy, nhưng máy này chưa cài Handy.\n\nMở trang tải Handy?"),
                              "Tamu-Handy", 0x40034) == 6:
            webbrowser.open(HANDY_PAGE)
        return

    if re.fullmatch(r"#[0-9a-fA-F]{6}", str(saved.get("color"))):
        COLORS["idle"] = saved["color"]
    if saved.get("size") not in range(SIZE_RANGE[0], SIZE_RANGE[1] + 1, 2):
        saved["size"] = SIZE
    ai = local_ai.LocalAI(saved.get("ai_folder"))

    def tidy_up(text):
        return cleanup.clean(text, ai.ask) if saved["clean"] else text

    try:
        server.start(press_instead, tidy_up)
    except OSError as e:
        user32.MessageBoxW(None, _("Lệnh nói (xuống dòng, dấu phẩy...) không chạy được:\n{error}").format(error=e), "Tamu-Handy", 0x30)

    root = tk.Tk()
    root.title("Tamu-Handy")
    icon = ImageTk.PhotoImage(render("idle", size=64))
    root.iconphoto(True, icon)
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    cv = tk.Canvas(root, width=saved["size"], height=saved["size"], bg="#1e1f22", highlightthickness=0, cursor="hand2")
    cv.pack()

    corner = [root.winfo_screenwidth() - 120, root.winfo_screenheight() - 140]
    saved.setdefault("pos", corner)
    if not on_screen(*saved["pos"]):
        saved["pos"] = corner
    root.geometry(f"+{saved['pos'][0]}+{saved['pos'][1]}")
    root.update_idletasks()

    # NOACTIVATE: bấm nút mà con trỏ vẫn ở lại ô đang gõ. TOOLWINDOW: không hiện ở thanh tác vụ.
    # Phải vẽ trước: lần đầu đặt -alpha, Tk dựng lại cửa sổ và làm mất các cờ này.
    button = RoundButton(root, saved["size"], saved["size"])
    button.draw("idle")
    root.update_idletasks()
    hwnd = user32.GetAncestor(root.winfo_id(), 2)
    user32.SetWindowLongW(hwnd, -20, user32.GetWindowLongW(hwnd, -20) | 0x08000000 | 0x80)

    cmds = queue.Queue()
    ui = {"state": handy_link.state(), "tick": 0, "hover": False}

    def draw():
        button.draw(ui["state"], ui["tick"], ui["hover"])

    def save():
        save_state(saved)

    def show(visible):
        saved["visible"] = visible
        root.deiconify() if visible else root.withdraw()
        save()
        tray.update_menu()

    def set_color(color):
        COLORS["idle"] = saved["color"] = color
        save()
        draw()
        tray.icon = render("idle")
        setup.draw()

    def pick_color(parent=root):
        color = colorchooser.askcolor(COLORS["idle"], parent=parent, title=_("Chọn màu nút"))[1]
        if color:
            set_color(color)

    def set_size(size):
        shift = (saved["size"] - size) // 2        # to nhỏ quanh tâm nút, không lệch chỗ
        saved["size"] = button.w = button.h = size
        saved["pos"] = [root.winfo_x() + shift, root.winfo_y() + shift]
        cv.config(width=size, height=size)
        root.geometry(f"{size}x{size}+{saved['pos'][0]}+{saved['pos'][1]}")
        root.update_idletasks()
        draw()
        save()
        setup.draw()

    def switch_clean():
        saved["clean"] = not saved["clean"]
        if not saved["clean"]:
            ai.stop()
        save()
        tray.update_menu()

    def set_ai(folder):
        ai.stop()
        ai.folder = saved["ai_folder"] = folder
        saved.pop("ai_pending", None)
        save()

    def set_pending(folder):
        saved["ai_pending"] = folder
        save()

    def set_language(code):
        saved["lang"] = code
        i18n.use(code)
        save()
        tray.update_menu()

    def switch_updates():
        saved["check_updates"] = not saved["check_updates"]
        save()

    def get_update():
        """Bản đã cài thì tự cập nhật; đang chạy từ mã nguồn thì mở trang tải."""
        update.install() if FROZEN else webbrowser.open(updater.PAGE)

    def watch_updates():
        if saved["check_updates"] and update.due():
            update.check(quiet=True)
        if update.changed:
            update.changed = False
            if update.state == "available" and saved.get("told_version") != update.new["version"]:
                saved["told_version"] = update.new["version"]       # mỗi bản chỉ báo một lần
                save()
                tray.notify(_("Mở Cài đặt, mục Giới thiệu để cập nhật."), _("Có Tamu-Handy {version}").format(version=update.new["version"]))
            setup.draw()

    update = updater.Updater(APP_VERSION)

    def switch_autostart():
        set_autostart(not autostart_on())
        tray.update_menu()

    setup = SetupWindow(root, SimpleNamespace(
        saved=saved, version=APP_VERSION, colors=IDLE_COLORS, sizes=SIZES, size_range=SIZE_RANGE, color=lambda: COLORS["idle"],
        set_color=set_color, pick_color=pick_color, set_size=set_size, show=show, switch_clean=switch_clean,
        autostart_on=autostart_on, switch_autostart=switch_autostart, set_language=set_language, set_ai=set_ai,
        set_pending=set_pending, update=update, get_update=get_update, switch_updates=switch_updates))

    def first_steps():
        """Lần đầu mở, hoặc vừa cài xong có chọn tải AI."""
        chosen = take(CHOSEN_AI)
        if chosen and not setup.use(chosen):
            setup.show(start=True)
        elif not connect_handy.connected() and not saved.get("welcomed"):
            setup.show("general")
        saved["welcomed"] = True
        save()

    def toggle_talk():
        # Handy chưa mở thì lệnh này mở Handy (ẩn cửa sổ) và thu luôn
        toggle = "--toggle-post-process" if connect_handy.connected() else "--toggle-transcription"
        handy_link.send(toggle, "--start-hidden")

    def quit_app():
        ai.stop()
        tray.stop()
        root.destroy()

    actions = {
        "show": lambda: show(not saved["visible"]),
        "open": handy_link.send,
        "autostart": switch_autostart,
        "clean": switch_clean,
        "setup": setup.show,
        "commands": lambda: setup.show("commands"),
        "quit": quit_app,
    }

    def loop():
        ui["tick"] += 1
        state = handy_link.state()
        if state == "rec" and ui["state"] != "rec" and saved["clean"]:
            threading.Thread(target=ai.warm, daemon=True).start()      # mở AI trong lúc đang nói
        if ui["tick"] % 200 == 0:
            ai.stop_if_idle()
        if ui["tick"] % 5 == 0 and ui["tick"] > 200:          # chờ app mở xong hẳn
            watch_updates()
        if state != ui["state"] or state != "idle":
            ui["state"] = state
            draw()
        if ui["tick"] % 60 == 0 and saved["visible"] and not on_screen(root.winfo_x(), root.winfo_y()):
            saved["pos"] = corner              # rút màn hình phụ: đưa nút về màn hình chính
            root.geometry(f"+{corner[0]}+{corner[1]}")
            save()
        while not cmds.empty():
            name = cmds.get()
            actions[name]()
            if name == "quit":
                return
            if setup.is_open() and name in ("show", "autostart", "clean"):
                setup.draw()               # đổi từ khay thì cửa sổ cũng đổi theo
        root.after(50, loop)

    # kéo để di chuyển, bấm nhẹ để nói / dừng
    drag = {}

    def press(e):
        drag.update(x=e.x_root, y=e.y_root, wx=root.winfo_x(), wy=root.winfo_y(), moved=False)

    def motion(e):
        dx, dy = e.x_root - drag["x"], e.y_root - drag["y"]
        if abs(dx) + abs(dy) > 5:
            drag["moved"] = True
        if drag["moved"]:
            root.geometry(f"+{drag['wx'] + dx}+{drag['wy'] + dy}")

    def release(e):
        if drag["moved"]:
            saved["pos"] = [root.winfo_x(), root.winfo_y()]
            save()
        else:
            toggle_talk()

    def menu(e):
        m = tk.Menu(root, tearoff=0)
        if ui["state"] != "idle":
            m.add_command(label=_("Huỷ, không gõ ra"), command=lambda: handy_link.send("--cancel"))
        m.add_command(label=_("Xem các lệnh nói"), command=lambda: cmds.put("commands"))
        m.add_command(label=_("Tắt dọn câu nói vấp") if saved["clean"] else _("Bật dọn câu nói vấp"), command=lambda: cmds.put("clean"))
        colors, now = tk.Menu(m, tearoff=0), tk.StringVar(value=COLORS["idle"])
        for name, color in IDLE_COLORS.items():
            colors.add_radiobutton(label=_(name), value=color, variable=now, command=lambda c=color: set_color(c))
        colors.add_separator()
        colors.add_command(label=_("Màu khác…"), command=lambda: root.after(50, pick_color))
        m.add_cascade(label=_("Màu nút"), menu=colors)
        sizes, chosen = tk.Menu(m, tearoff=0), tk.IntVar(value=saved["size"])
        for name, size in SIZES.items():
            sizes.add_radiobutton(label=_(name), value=size, variable=chosen, command=lambda n=size: set_size(n))
        sizes.add_command(label=_("Cỡ khác…"), command=lambda: setup.show("general"))
        m.add_cascade(label=_("Cỡ nút"), menu=sizes)
        m.add_command(label=_("Cài đặt…"), command=lambda: cmds.put("setup"))
        m.add_command(label=_("Mở cửa sổ Handy"), command=handy_link.send)
        m.add_command(label=_("Ẩn nút (mở lại ở icon khay)"), command=lambda: cmds.put("show"))
        m.add_separator()
        m.add_command(label=_("Thoát nút nổi"), command=lambda: cmds.put("quit"))
        # Windows chỉ tự đóng menu khi cửa sổ của nó đang được chọn: mượn focus lúc mở, đóng thì trả lại
        before = user32.GetForegroundWindow()
        user32.SetForegroundWindow(hwnd)
        m.tk_popup(e.x_root, e.y_root)         # chờ ở đây tới khi menu đóng
        if before and user32.GetForegroundWindow() == hwnd:
            user32.SetForegroundWindow(before)

    def hover(on):
        ui["hover"] = on
        draw()

    cv.bind("<ButtonPress-1>", press)
    cv.bind("<B1-Motion>", motion)
    cv.bind("<ButtonRelease-1>", release)
    cv.bind("<Button-3>", menu)
    cv.bind("<Enter>", lambda e: hover(True))
    cv.bind("<Leave>", lambda e: hover(False))

    import pystray
    item = pystray.MenuItem
    tray = pystray.Icon("handy_button", render("idle"), "Tamu-Handy", pystray.Menu(
        item(lambda i: _("Ẩn nút nổi") if saved["visible"] else _("Hiện nút nổi"),
             lambda: cmds.put("show"), default=True),
        item(lambda i: _("Xem các lệnh nói"), lambda: cmds.put("commands")),
        item(lambda i: _("Dọn câu nói vấp"), lambda: cmds.put("clean"), checked=lambda i: saved["clean"]),
        item(lambda i: _("Cài đặt…"), lambda: cmds.put("setup")),
        item(lambda i: _("Mở cửa sổ Handy"), lambda: cmds.put("open")),
        item(lambda i: _("Tự mở cùng Windows"), lambda: cmds.put("autostart"), checked=lambda i: autostart_on()),
        pystray.Menu.SEPARATOR,
        item(lambda i: _("Thoát nút nổi"), lambda: cmds.put("quit")),
    ))
    tray.run_detached()

    # được yêu cầu đóng từ bên ngoài thì thoát đàng hoàng, kẻo icon khay còn sót lại tới khi rê chuột qua
    for window in (root, button.win):          # lớp nhận chuột và lớp hình
        window.protocol("WM_DELETE_WINDOW", lambda: cmds.put("quit"))
    draw()
    if not saved["visible"]:
        root.withdraw()
    root.after(300, first_steps)
    loop()
    root.mainloop()


def make_icon(path):
    render("idle", size=256).save(path, sizes=[(n, n) for n in (16, 24, 32, 48, 64, 128, 256)])


if __name__ == "__main__":
    make_icon(sys.argv[2]) if "--make-icon" in sys.argv else main()
