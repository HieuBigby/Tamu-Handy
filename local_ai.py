"""AI nhỏ chạy ngay trên máy này để dọn chỗ nói sai rồi sửa lại (llama.cpp + Qwen3.5 4B).

Tự mở khi bắt đầu nói, tự tắt sau vài phút không dùng để trả lại bộ nhớ card đồ hoạ.
"""
import ctypes
import json
import os
import secrets
import socket
import subprocess
import threading
import time
import urllib.request
from ctypes import wintypes

import ai_files
from cleanup import EXAMPLES, EXAMPLES_EN, PROMPT, PROMPT_EN
from language import english

KEEP_SECONDS = 15 * 60         # rảnh chừng này thì tắt
WAIT_SECONDS = 10              # chờ AI mở tối đa chừng này rồi gõ câu gốc
REPLY_SECONDS = 4              # AI đã mở thì chờ trả lời tối đa chừng này


def _die_with_us(process):
    """Gắn tiến trình vào "job" để nó tự tắt khi Tamu-Handy tắt, kể cả khi bị tắt đột ngột."""
    class Limits(ctypes.Structure):            # JOBOBJECT_EXTENDED_LIMIT_INFORMATION
        _fields_ = [("times", ctypes.c_int64 * 2), ("flags", wintypes.DWORD),
                    ("sizes", ctypes.c_size_t * 2), ("active", wintypes.DWORD), ("affinity", ctypes.c_size_t),
                    ("priority", wintypes.DWORD * 2), ("io", ctypes.c_uint64 * 6), ("memory", ctypes.c_size_t * 4)]
    k = ctypes.WinDLL("kernel32")
    k.CreateJobObjectW.restype = wintypes.HANDLE
    k.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    k.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    job, limits = k.CreateJobObjectW(None, None), Limits(flags=0x2000)       # KILL_ON_JOB_CLOSE
    k.SetInformationJobObject(job, 9, ctypes.byref(limits), ctypes.sizeof(limits))
    k.AssignProcessToJobObject(job, int(process._handle))
    return job


class LocalAI:
    def __init__(self, folder=None):
        self.folder = folder                   # nơi người dùng để AI, None = chưa có
        self.lock, self.process, self.job = threading.Lock(), None, None
        self.ready, self.last_used = threading.Event(), 0.0

    def warm(self):
        """Mở sẵn AI (không chờ), gọi lúc bắt đầu nói."""
        self.last_used = time.time()
        with self.lock:
            if not ai_files.installed(self.folder) or (self.process and self.process.poll() is None):
                return
            with socket.socket() as s:
                s.bind(("127.0.0.1", 0))
                port = s.getsockname()[1]
            self.url, self.key, self.ready = f"http://127.0.0.1:{port}", secrets.token_hex(16), threading.Event()
            self.process = subprocess.Popen(
                [ai_files.server_path(self.folder), "-m", ai_files.model_path(self.folder), "--host", "127.0.0.1", "--port", str(port), "-ngl", "99", "-c", "2048", "-np", "1",
                 "--no-webui"],
                # tắt coopmat: trên RTX 20 nó làm mỗi lần mở chậm thêm hơn 10 giây mà không nhanh hơn khi chạy
                env={**os.environ, "GGML_VK_DISABLE_COOPMAT": "1", "GGML_VK_DISABLE_COOPMAT2": "1",
                     "LLAMA_API_KEY": self.key},
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=0x08000000)
            self.job = _die_with_us(self.process)
            threading.Thread(target=self._prepare, args=(self.process, self.ready), daemon=True).start()

    def _prepare(self, process, ready):
        while process.poll() is None:
            try:
                urllib.request.urlopen(self.url + "/health", timeout=1).close()
                self._request("họp thứ hai à không thứ ba", 30)      # nạp sẵn phần hướng dẫn
                ready.set()
                return
            except OSError:
                time.sleep(0.1)

    def _request(self, text, timeout):
        prompt, examples = (PROMPT_EN, EXAMPLES_EN) if english(text) else (PROMPT, EXAMPLES)
        messages = [{"role": "system", "content": prompt}]
        for said, cleaned in examples:
            messages += [{"role": "user", "content": said}, {"role": "assistant", "content": cleaned}]
        body = {"messages": messages + [{"role": "user", "content": text}], "temperature": 0, "max_tokens": 400,
                "chat_template_kwargs": {"enable_thinking": False}}
        request = urllib.request.Request(self.url + "/v1/chat/completions", json.dumps(body).encode(),
                                         {"Content-Type": "application/json", "Authorization": "Bearer " + self.key})
        with urllib.request.urlopen(request, timeout=timeout) as reply:
            return json.load(reply)["choices"][0]["message"]["content"]

    def ask(self, text):
        """Câu đã dọn, hoặc None khi AI chưa có, chưa kịp mở, chậm hay lỗi."""
        self.warm()
        try:
            if self.process and self.ready.wait(WAIT_SECONDS):
                return self._request(text, REPLY_SECONDS)
        except (OSError, ValueError, KeyError, IndexError):
            pass
        return None

    def stop(self):
        with self.lock:
            if self.process:
                self.process.kill()
                self.process = None

    def stop_if_idle(self):
        if self.process and time.time() - self.last_used > KEEP_SECONDS:
            self.stop()
