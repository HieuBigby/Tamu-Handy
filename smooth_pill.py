"""Nút nổi viền mịn. Canvas của Tk không khử răng cưa, còn -transparentcolor chỉ có trong suốt
hoặc đặc, nên viền tròn bị rỗ. Ở đây vẽ bằng PIL ở cỡ 4x rồi thu nhỏ, và đưa lên một cửa sổ
"layered" (trong suốt theo từng điểm ảnh) đè đúng chỗ cửa sổ Tk. Cửa sổ Tk vẫn nhận chuột
như cũ, chỉ được làm gần như vô hình.
"""
import ctypes
import os
import tkinter as tk
from ctypes import wintypes as wt

from PIL import Image, ImageDraw, ImageFont

S = 4                                      # vẽ to gấp 4 rồi thu nhỏ để mịn viền
COL = {"idle": "#3ba55d", "rec": "#ed4245", "busy": "#faa61a"}


def _font(px):
    fonts = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    for name in ("seguisb.ttf", "segoeui.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(os.path.join(fonts, name), px)
        except OSError:
            pass
    return ImageFont.load_default()


def render(w, h, state, label, font, tick=0, hover_x=False):
    """Ảnh RGBA cỡ w x h. font là font đã nạp ở cỡ gấp S lần."""
    img = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def box(x1, y1, x2, y2):
        return [round(v * S) for v in (x1, y1, x2, y2)]

    def circle(x, y, r, **kw):
        d.ellipse(box(x - r, y - r, x + r, y + r), **kw)

    def line(x1, y1, x2, y2, fill, width=2):
        d.line(box(x1, y1, x2, y2), fill=fill, width=width * S)
        for x, y in ((x1, y1), (x2, y2)):              # bo tròn đầu nét
            circle(x, y, width / 2, fill=fill)

    def arc(x, y, r, start, end, fill, width=2):
        d.arc(box(x - r, y - r, x + r, y + r), start, end, fill=fill, width=width * S)

    d.rounded_rectangle(box(0, 0, w, h), radius=h / 2 * S, fill="#3a3c41")          # viền mảnh
    d.rounded_rectangle(box(1, 1, w - 1, h - 1), radius=(h / 2 - 1) * S, fill="#1e1f22")
    col = COL[state]
    cx, cy = 21, h / 2
    if state == "rec":                                 # vòng sáng lan ra khi đang thu
        circle(cx, cy, 12 + (tick % 16) / 16 * 4, outline=col, width=S)
    circle(cx, cy, 11, fill=col)
    if state == "idle":                                # biểu tượng mic
        d.rounded_rectangle(box(cx - 3, cy - 8, cx + 3, cy + 3), radius=3 * S, fill="white")
        arc(cx, cy, 6, 0, 180, "white")
        line(cx, cy + 5, cx, cy + 8, "white")
        line(cx - 3, cy + 8, cx + 3, cy + 8, "white")
    elif state == "rec":                               # ô vuông = dừng
        d.rounded_rectangle(box(cx - 4, cy - 4, cx + 4, cy + 4), radius=S, fill="white")
    else:                                              # vòng xoay khi đang xử lý
        start = (-tick * 24) % 360
        arc(cx, cy, 6.5, start, start + 250, "white")
    d.text((40 * S, cy * S), label, font=font, anchor="lm", fill="#f2f3f5")
    xc = w - 16                                        # nút ✕
    if hover_x:
        circle(xc, cy, 9, fill="#3a3c41")
    xcol = "#ffffff" if hover_x else "#8e9297"
    line(xc - 4, cy - 4, xc + 4, cy + 4, xcol)
    line(xc - 4, cy + 4, xc + 4, cy - 4, xcol)
    return img.resize((w, h), Image.LANCZOS)


class _BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [("biSize", wt.DWORD), ("biWidth", wt.LONG), ("biHeight", wt.LONG),
                ("biPlanes", wt.WORD), ("biBitCount", wt.WORD), ("biCompression", wt.DWORD),
                ("biSizeImage", wt.DWORD), ("biXPelsPerMeter", wt.LONG),
                ("biYPelsPerMeter", wt.LONG), ("biClrUsed", wt.DWORD), ("biClrImportant", wt.DWORD)]


class _BLEND(ctypes.Structure):
    _fields_ = [("op", wt.BYTE), ("flags", wt.BYTE), ("alpha", wt.BYTE), ("format", wt.BYTE)]


def _winapi():
    """Bản user32/gdi32 riêng để khai báo kiểu không đụng tới chỗ khác (pystray, pynput)."""
    u, g = ctypes.WinDLL("user32"), ctypes.WinDLL("gdi32")
    u.GetAncestor.restype, u.GetAncestor.argtypes = wt.HWND, [wt.HWND, wt.UINT]
    u.GetDC.restype, u.GetDC.argtypes = wt.HDC, [wt.HWND]
    u.ReleaseDC.argtypes = [wt.HWND, wt.HDC]
    u.GetWindowLongW.argtypes = [wt.HWND, ctypes.c_int]
    u.SetWindowLongW.argtypes = [wt.HWND, ctypes.c_int, wt.LONG]
    u.UpdateLayeredWindow.argtypes = [
        wt.HWND, wt.HDC, ctypes.POINTER(wt.POINT), ctypes.POINTER(wt.SIZE), wt.HDC,
        ctypes.POINTER(wt.POINT), wt.COLORREF, ctypes.POINTER(_BLEND), wt.DWORD]
    g.CreateCompatibleDC.restype, g.CreateCompatibleDC.argtypes = wt.HDC, [wt.HDC]
    g.CreateDIBSection.restype = wt.HBITMAP
    g.CreateDIBSection.argtypes = [wt.HDC, ctypes.c_void_p, wt.UINT,
                                   ctypes.POINTER(ctypes.c_void_p), wt.HANDLE, wt.DWORD]
    g.SelectObject.restype, g.SelectObject.argtypes = wt.HGDIOBJ, [wt.HDC, wt.HGDIOBJ]
    g.DeleteObject.argtypes = [wt.HGDIOBJ]
    g.DeleteDC.argtypes = [wt.HDC]
    return u, g


class SmoothPill:
    """Lớp hình đè lên cửa sổ `root`, tự đi theo khi root di chuyển / ẩn / hiện."""

    def __init__(self, root, w, h):
        self.root, self.w, self.h = root, w, h
        self.u, self.g = _winapi()
        px = round(10 * root.winfo_fpixels("1i") / 72)     # cỡ chữ 10pt như trước
        self.font = _font(px * S)
        self.win = tk.Toplevel(root)
        self.win.overrideredirect(True)
        self.win.attributes("-topmost", True)
        self.win.geometry(f"{w}x{h}+-10000+-10000")
        self.win.update_idletasks()
        self.hwnd = self.u.GetAncestor(self.win.winfo_id(), 2)
        # LAYERED | TRANSPARENT (chuột xuyên qua) | NOACTIVATE | TOOLWINDOW
        ex = self.u.GetWindowLongW(self.hwnd, -20)
        self.u.SetWindowLongW(self.hwnd, -20, ex | 0x80000 | 0x20 | 0x08000000 | 0x80)
        self.img = None
        for ev in ("<Configure>", "<Map>", "<Unmap>"):
            root.bind(ev, self._follow, add="+")

    def draw(self, state, label, tick=0, hover_x=False):
        self.img = render(self.w, self.h, state, label, self.font, tick, hover_x)
        self._push()
        self.root.attributes("-alpha", 0.01)   # chỉ làm mờ cửa sổ Tk khi đã vẽ được lớp mới

    def _follow(self, e):
        if e.widget is not self.root:
            return
        if e.type == tk.EventType.Unmap:
            self.win.withdraw()
            return
        if self.win.state() == "withdrawn":
            self.win.deiconify()
        self._push()

    def _push(self):
        if self.img is None:
            return
        u, g = self.u, self.g
        w, h = self.img.size
        r, gr, b, a = self.img.convert("RGBa").split()          # Windows cần BGRA đã nhân alpha
        data = Image.merge("RGBA", (b, gr, r, a)).tobytes()
        hdr = _BITMAPINFOHEADER(ctypes.sizeof(_BITMAPINFOHEADER), w, -h, 1, 32)
        screen = u.GetDC(None)
        mem = g.CreateCompatibleDC(screen)
        bits = ctypes.c_void_p()
        bmp = g.CreateDIBSection(screen, ctypes.byref(hdr), 0, ctypes.byref(bits), None, 0)
        try:
            ctypes.memmove(bits, data, len(data))
            old = g.SelectObject(mem, bmp)
            shown = self.root.winfo_ismapped()
            pos = wt.POINT(self.root.winfo_rootx(), self.root.winfo_rooty()) if shown \
                else wt.POINT(-10000, -10000)
            u.UpdateLayeredWindow(self.hwnd, screen, ctypes.byref(pos), ctypes.byref(wt.SIZE(w, h)),
                                  mem, ctypes.byref(wt.POINT(0, 0)), 0,
                                  ctypes.byref(_BLEND(0, 0, 255, 1)), 2)
            g.SelectObject(mem, old)
        finally:
            g.DeleteObject(bmp)
            g.DeleteDC(mem)
            u.ReleaseDC(None, screen)
