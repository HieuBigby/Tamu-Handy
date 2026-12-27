"""Cập nhật app: hỏi GitHub Releases xem có bản mới, tải bộ cài, kiểm tra SHA-256 rồi chạy nó im lặng.
Bộ cài tự đóng app, cài đè và mở lại; thư mục Data (cài đặt, bản ghi của Handy) giữ nguyên.
"""
import json
import os
import shutil
import subprocess
import threading
import time
import urllib.error
import urllib.request

import ai_files
import i18n
from app_paths import DATA, HERE
from i18n import _

REPO = "HieuBigby/Tamu-Handy"
API = f"https://api.github.com/repos/{REPO}/releases/latest"
PAGE = f"https://github.com/{REPO}/releases/latest"
DOWNLOADS = f"https://github.com/{REPO}/releases/download/"      # chỉ nhận bộ cài nằm ở đây
FOLDER = os.path.join(DATA, "update")
EVERY = 24 * 3600


def numbers(version):
    """"v0.10.2" -> (0, 10, 2). Không đúng dạng thì coi như bản 0."""
    parts = version.strip().lstrip("vV").split(".")
    return tuple(int(p) for p in parts) if all(p.isdigit() for p in parts) else (0,)


def read_release(data):
    """Lấy phần cần dùng từ câu trả lời của GitHub, None nếu bản đó thiếu bộ cài hoặc thiếu mã kiểm tra."""
    for asset in data.get("assets", []):
        kind, _sep, sha = (asset.get("digest") or "").partition(":")
        if asset["name"].endswith("-Setup.exe") and asset["browser_download_url"].startswith(DOWNLOADS) and kind == "sha256":
            return {"version": data["tag_name"].lstrip("vV"), "notes": (data.get("body") or "").strip(),
                    "file": (asset["browser_download_url"], asset["size"], sha.lower())}
    return None


class Updater:
    """state: idle, checking, latest, available, downloading, installing, error. changed = cần vẽ lại cửa sổ."""

    def __init__(self, version):
        self.version, self.state, self.error, self.changed = version, "idle", "", False
        self.new, self.done, self.last_check = None, 0, 0.0
        self.cancel = threading.Event()
        shutil.rmtree(FOLDER, ignore_errors=True)          # bộ cài của lần cập nhật trước

    def _set(self, state, error=""):
        self.error, self.state, self.changed = error, state, True

    def due(self):
        return self.state in ("idle", "latest", "error") and time.time() - self.last_check > EVERY

    def check(self, quiet=False):
        """quiet: lần tự kiểm tra, không có mạng thì thôi, không báo lỗi."""
        if self.state in ("checking", "downloading", "installing"):
            return
        self.last_check = time.time()
        self._set("checking")
        threading.Thread(target=self._check, args=(quiet,), daemon=True).start()

    def _check(self, quiet):
        try:
            request = urllib.request.Request(API, headers={"User-Agent": "Tamu-Handy", "Accept": "application/vnd.github+json"})
            with urllib.request.urlopen(request, timeout=20) as reply:
                new = read_release(json.load(reply))
            self.new = new if new and numbers(new["version"]) > numbers(self.version) else None
            self._set("available" if self.new else "latest")
        except urllib.error.HTTPError as e:
            if e.code == 404:                              # chưa đăng bản nào
                self._set("latest")
            else:
                self._failed(quiet, e)
        except (OSError, ValueError, KeyError) as e:
            self._failed(quiet, e)

    def _failed(self, quiet, error):
        self._set("idle") if quiet else self._set("error", _("Không kiểm tra được: {error}").format(error=error))

    def install(self):
        if self.new and self.state in ("available", "error"):
            self.done = 0
            self.cancel.clear()
            self._set("downloading")
            threading.Thread(target=self._install, daemon=True).start()

    def _add(self, count):
        self.done += count
        self.changed = True

    def _install(self):
        path = os.path.join(FOLDER, f"Tamu-Handy-{self.new['version']}-Setup.exe")
        try:
            ai_files.fetch(self.new["file"], path, self._add, self.cancel)
            self._set("installing")
            # !autostart, !desktopicon: không bật lại thứ người dùng đã tắt hay xoá sau khi cài
            subprocess.Popen([path, "/SILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/RELAUNCH=1", f"/DIR={HERE}",
                              "/MERGETASKS=!autostart,!desktopicon", f"/LANG={i18n.current()}"], close_fds=True)
        except ai_files.Cancelled:
            self._set("available")
        except OSError as e:
            self._set("error", str(e))
