"""Ra lệnh cho Handy đang chạy và biết nó đang làm gì.

Không mở thêm handy.exe để ra lệnh: mỗi lần mở, nó kiểm tra file log và khi log đủ lớn thì xoá mất
file mà Handy chính đang ghi. Thay vào đó gửi đúng tin nhắn mà handy.exe thứ hai sẽ gửi.
"""
import ctypes
import os
import subprocess
import winreg
from ctypes import wintypes



def _find_handy():
    """Nơi Handy đã cài: bộ cài của nó ghi lại trong Windows, người dùng có thể đã chọn chỗ khác."""
    for root in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        try:
            with winreg.OpenKey(root, r"Software\Microsoft\Windows\CurrentVersion\Uninstall\Handy") as k:
                path = os.path.join(winreg.QueryValueEx(k, "InstallLocation")[0].strip('"'), "handy.exe")
                if os.path.exists(path):
                    return path
        except OSError:
            pass
    places = [os.path.join(os.environ["LOCALAPPDATA"], "Handy", "handy.exe"),
              os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Handy", "handy.exe")]
    return next((p for p in places if os.path.exists(p)), places[0])


HANDY = _find_handy()
MIC_KEY = (r"Software\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\microphone"
           "\\NonPackaged\\" + HANDY.replace("\\", "#"))
WM_COPYDATA, SINGLE_INSTANCE = 0x4A, 1542      # số hiệu của tauri-plugin-single-instance

user32 = ctypes.WinDLL("user32")
user32.FindWindowW.restype = wintypes.HWND
user32.IsWindowVisible.argtypes = [wintypes.HWND]
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
user32.SendMessageTimeoutW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, ctypes.c_void_p,
                                       wintypes.UINT, wintypes.UINT, ctypes.c_void_p]
user32.SendMessageTimeoutW.restype = ctypes.c_ssize_t


class _CopyData(ctypes.Structure):
    _fields_ = [("dwData", ctypes.c_size_t), ("cbData", wintypes.DWORD), ("lpData", ctypes.c_char_p)]


def _window():
    return user32.FindWindowW("com.pais.handy-sic", "com.pais.handy-siw")


def _pid(hwnd):
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return pid.value


def running():
    return bool(_window())


def send(*args):
    """Gửi lệnh (vd "--cancel"), trả về True khi Handy đã làm xong. Handy chưa mở thì mở nó với lệnh đó."""
    hwnd = _window()
    if not hwnd:
        subprocess.Popen([HANDY, *args], close_fds=True)
        return False
    data = "|".join([os.path.dirname(HANDY), HANDY, *args]).encode() + b"\0"
    message = _CopyData(SINGLE_INSTANCE, len(data), data)
    user32.AllowSetForegroundWindow(_pid(hwnd))        # để Handy đưa được cửa sổ của nó lên trước
    return bool(user32.SendMessageTimeoutW(hwnd, WM_COPYDATA, 0, ctypes.byref(message), 2, 3000, None))


def close():
    """Tắt hẳn Handy (nó không có lệnh thoát từ ngoài). Trả về True khi đã tắt. Chỉ gọi khi Handy đang rảnh."""
    kernel32 = ctypes.WinDLL("kernel32")
    kernel32.OpenProcess.restype = wintypes.HANDLE
    hwnd = _window()
    if not hwnd:
        return True
    process = wintypes.HANDLE(kernel32.OpenProcess(0x100001, False, _pid(hwnd)))       # SYNCHRONIZE | TERMINATE
    if not process:
        return False
    kernel32.TerminateProcess(process, 0)
    gone = kernel32.WaitForSingleObject(process, 5000) == 0
    kernel32.CloseHandle(process)
    return gone


def _using_mic():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, MIC_KEY) as k:
            return winreg.QueryValueEx(k, "LastUsedTimeStop")[0] == 0      # 0 = vẫn đang dùng
    except OSError:
        return False


def state():
    """"rec" khi Handy đang mở micro, "busy" khi khung trạng thái của Handy còn hiện, còn lại "idle"."""
    hwnd = _window()
    if not hwnd:
        return "idle"
    if _using_mic():
        return "rec"
    overlay = user32.FindWindowW(None, "Recording")
    if overlay and user32.IsWindowVisible(overlay) and _pid(overlay) == _pid(hwnd):
        return "busy"
    return "idle"
