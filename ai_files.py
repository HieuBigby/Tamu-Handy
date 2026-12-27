"""Hai thứ AI cần: phần mềm chạy (llama.cpp) và model. Người dùng chọn thư mục, app chỉ tải khi được bấm.

Link trỏ tới đúng một phiên bản và có mã kiểm tra, nên file tải về luôn là file đã thử.
"""
import hashlib
import os
import shutil
import subprocess
import threading
import urllib.request
import zipfile

from i18n import _

MODEL_NAME = "Qwen3.5-4B-Q4_K_M.gguf"
PROGRAM = ("https://github.com/ggml-org/llama.cpp/releases/download/b13729/llama-b13729-bin-win-vulkan-x64.zip",
           31196067, "7d44fb73f38344cdcf69d92e1617586d34074e32ac7ec53c9c27d924f772edb2")
MODEL = ("https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/resolve/e87f176479d0855a907a41277aca2f8ee7a09523/" + MODEL_NAME,
         2740937888, "00fe7986ff5f6b463e62455821146049db6f9313603938a70800d1fb69ef11a4")
SUBFOLDER = "Tamu-Handy-AI"        # tải vào thư mục con riêng để không lẫn với file sẵn có của người dùng
SPARE = 200 * 1024 * 1024          # chỗ trống chừa thêm để giải nén


class Cancelled(Exception):
    pass


def server_path(folder):
    return os.path.join(folder, "bin", "llama-server.exe")


def model_path(folder):
    return os.path.join(folder, "models", MODEL_NAME)


def installed(folder):
    return bool(folder) and os.path.exists(server_path(folder)) and os.path.exists(model_path(folder))


def find(chosen):
    """AI đã có sẵn trong thư mục được chọn (hoặc thư mục con của app trong đó) thì trả về chỗ đó."""
    return next((f for f in (chosen, os.path.join(chosen, SUBFOLDER)) if installed(f)), None)


def target(chosen):
    """Nơi sẽ tải vào nếu người dùng chọn thư mục này."""
    chosen = os.path.normpath(chosen)
    return chosen if os.path.basename(chosen).lower() == SUBFOLDER.lower() else os.path.join(chosen, SUBFOLDER)


def _size(path):
    return os.path.getsize(path) if os.path.exists(path) else 0


def still_needed(folder):
    """Còn phải tải bao nhiêu byte vào folder."""
    left = 0
    if not os.path.exists(server_path(folder)):
        left += PROGRAM[1]
    if not os.path.exists(model_path(folder)):
        left += max(0, MODEL[1] - _size(model_path(folder) + ".part"))
    return left


def free_space(folder):
    while not os.path.isdir(folder):
        parent = os.path.dirname(folder)
        if parent == folder:
            return 0                   # ổ đĩa không có
        folder = parent
    return shutil.disk_usage(folder).free


def fetch(source, path, on_bytes, cancel):
    """Tải về path. Đang dở thì lần sau tải tiếp từ path.part."""
    url, size, sha = source
    part, digest = path + ".part", hashlib.sha256()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if _size(part) > size:
        os.remove(part)
    done = 0
    if os.path.exists(part):
        with open(part, "rb") as f:
            while chunk := f.read(1 << 20):
                if cancel.is_set():
                    raise Cancelled
                digest.update(chunk)
                done += len(chunk)
    on_bytes(done)
    if done < size:
        headers = {"User-Agent": "Tamu-Handy", **({"Range": f"bytes={done}-"} if done else {})}
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as reply:
            if done and reply.status != 206:           # máy chủ không cho tải tiếp: làm lại từ đầu
                on_bytes(-done)
                done, digest = 0, hashlib.sha256()
            with open(part, "ab" if done else "wb") as f:
                while chunk := reply.read(1 << 18):
                    if cancel.is_set():
                        raise Cancelled
                    f.write(chunk)
                    digest.update(chunk)
                    done += len(chunk)
                    on_bytes(len(chunk))
    if done < size:
        raise OSError(_("Mạng bị ngắt giữa chừng. Bấm tải lại để tải tiếp phần còn thiếu."))
    if digest.hexdigest() != sha:
        os.remove(part)
        raise OSError(_("File tải về bị hỏng nên đã xoá. Bấm tải lại để thử lần nữa."))
    os.replace(part, path)


def download(folder, on_bytes, cancel):
    """Tải những gì còn thiếu vào folder. on_bytes(n) được gọi với số byte vừa có thêm."""
    if free_space(folder) < still_needed(folder) + SPARE:
        raise OSError(_("Ổ đĩa này không đủ chỗ trống."))
    if not os.path.exists(model_path(folder)):
        fetch(MODEL, model_path(folder), on_bytes, cancel)
    else:
        on_bytes(MODEL[1])
    if not os.path.exists(server_path(folder)):
        packed = os.path.join(folder, "llama.zip")
        fetch(PROGRAM, packed, on_bytes, cancel)
        _unpack(packed, os.path.dirname(server_path(folder)))
        os.remove(packed)
    else:
        on_bytes(PROGRAM[1])


def _unpack(packed, folder):
    """Chỉ lấy llama-server.exe, các thư viện của nó và giấy phép."""
    os.makedirs(folder, exist_ok=True)
    with zipfile.ZipFile(packed) as z:
        names = [n for n in z.namelist() if n.lower().endswith((".dll", "llama-server.exe")) or "LICENSE" in n]
        for name in sorted(names, key=lambda n: n.endswith("llama-server.exe")):   # .exe sau cùng: có nó là đã đủ
            with z.open(name) as src, open(os.path.join(folder, os.path.basename(name)), "wb") as out:
                shutil.copyfileobj(src, out)


def problem(folder):
    """None nếu phần mềm AI mở được trên máy này, không thì câu giải thích."""
    try:
        code = subprocess.run([server_path(folder), "--version"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                              stderr=subprocess.DEVNULL, timeout=30, creationflags=0x08000000).returncode
    except (OSError, subprocess.SubprocessError) as e:
        return _("Không mở được AI: {error}").format(error=e)
    if code & 0xFFFFFFFF == 0xC0000135:                    # thiếu DLL
        return _("Máy thiếu Microsoft Visual C++. Cài từ aka.ms/vs/17/release/vc_redist.x64.exe rồi mở lại app.")
    return _("AI không chạy được trên máy này (mã {code}).").format(code=hex(code & 0xFFFFFFFF)) if code else None


def remove(folder):
    """Xoá AI do app tải về. Chỉ xoá trong thư mục riêng của app, không đụng thư mục có sẵn của người dùng."""
    if os.path.basename(os.path.normpath(folder)).lower() != SUBFOLDER.lower():
        return False
    for name in ("bin", "models"):
        shutil.rmtree(os.path.join(folder, name), ignore_errors=True)
    for name in ("llama.zip", "llama.zip.part"):
        if os.path.exists(os.path.join(folder, name)):
            os.remove(os.path.join(folder, name))
    try:
        os.rmdir(folder)               # còn file khác của người dùng thì giữ lại
    except OSError:
        pass
    return True


class Download:
    """Một lần tải chạy nền; cửa sổ cài đặt chỉ việc đọc các số ở đây."""

    def __init__(self, folder):
        self.folder, self.done, self.total = folder, 0, MODEL[1] + PROGRAM[1]
        self.state, self.error, self.cancel = "running", "", threading.Event()      # running / ok / cancelled / error
        threading.Thread(target=self._run, daemon=True).start()

    def _add(self, count):
        self.done += count

    def _run(self):
        try:
            download(self.folder, self._add, self.cancel)
            self.error = problem(self.folder) or ""
            self.state = "error" if self.error else "ok"
        except Cancelled:
            self.state = "cancelled"
        except (OSError, zipfile.BadZipFile) as e:
            self.error, self.state = str(e), "error"
