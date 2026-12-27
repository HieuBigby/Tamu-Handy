"""Chạy: py -m unittest. Thử tải AI bằng một máy chủ giả trên máy này, và nối / gỡ Handy trên file giả."""
import copy
import hashlib
import io
import json
import os
import tempfile
import threading
import unittest
import zipfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from unittest import mock

import ai_files
import connect_handy

MODEL = os.urandom(3_000_000)
_zip = io.BytesIO()
with zipfile.ZipFile(_zip, "w") as z:
    for name in ("llama-server.exe", "ggml.dll", "LICENSE-X", "llama-cli.exe"):
        z.writestr("build/" + name, name)
FILES = {"/model": MODEL, "/zip": _zip.getvalue()}


class Handler(BaseHTTPRequestHandler):
    asked = []

    def do_GET(self):
        data, wanted = FILES[self.path], self.headers.get("Range")
        self.asked.append((self.path, wanted))
        start = int(wanted[6:-1]) if wanted else 0
        self.send_response(206 if wanted else 200)
        self.send_header("Content-Length", str(len(data) - start))
        self.end_headers()
        self.wfile.write(data[start:])

    def log_message(self, *args):
        pass


class Download(unittest.TestCase):
    def setUp(self):
        web = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=web.serve_forever, daemon=True).start()
        self.addCleanup(web.server_close)
        self.addCleanup(web.shutdown)
        source = lambda p: (f"http://127.0.0.1:{web.server_port}{p}", len(FILES[p]), hashlib.sha256(FILES[p]).hexdigest())
        for name, path in (("MODEL", "/model"), ("PROGRAM", "/zip")):
            patch = mock.patch.object(ai_files, name, source(path))
            patch.start()
            self.addCleanup(patch.stop)
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.chosen = os.path.join(temp.name, "Thư mục của tôi")
        self.folder = ai_files.target(self.chosen)
        Handler.asked.clear()

    def get(self, cancel=None):
        got = []
        ai_files.download(self.folder, got.append, cancel or threading.Event())
        return sum(got)

    def test_downloads_into_own_subfolder(self):
        self.assertIsNone(ai_files.find(self.chosen))
        self.assertEqual(self.get(), sum(map(len, FILES.values())))
        self.assertEqual(ai_files.find(self.chosen), self.folder)
        self.assertEqual(ai_files.find(self.folder), self.folder)
        self.assertEqual(ai_files.target(self.folder), self.folder)
        self.assertEqual(sorted(os.listdir(os.path.join(self.folder, "bin"))), ["LICENSE-X", "ggml.dll", "llama-server.exe"])
        self.assertEqual(sorted(os.listdir(self.folder)), ["bin", "models"])

    def test_stop_then_continue(self):
        part = ai_files.model_path(self.folder) + ".part"
        os.makedirs(os.path.dirname(part))
        with open(part, "wb") as f:
            f.write(MODEL[:1_000_000])
        self.assertEqual(self.get(), sum(map(len, FILES.values())))
        self.assertEqual(Handler.asked[0], ("/model", "bytes=1000000-"))
        stopped = threading.Event()
        stopped.set()
        os.remove(ai_files.model_path(self.folder))
        with self.assertRaises(ai_files.Cancelled):
            self.get(stopped)

    def test_damaged_file_is_not_used(self):
        part = ai_files.model_path(self.folder) + ".part"
        os.makedirs(os.path.dirname(part))
        with open(part, "wb") as f:
            f.write(b"x" * 1_000_000)
        with self.assertRaises(OSError):
            self.get()
        self.assertFalse(os.path.exists(part) or ai_files.installed(self.folder))

    def test_no_room(self):
        with mock.patch.object(ai_files, "free_space", return_value=1000), self.assertRaises(OSError):
            self.get()

    def test_remove_only_touches_own_folder(self):
        self.get()
        mine = os.path.join(self.folder, "ghi chú.txt")
        open(mine, "w").close()
        self.assertFalse(ai_files.remove(self.chosen))
        self.assertTrue(ai_files.remove(self.folder))
        self.assertEqual(os.listdir(self.folder), ["ghi chú.txt"])


class Connect(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = os.path.join(temp.name, "settings.json")
        self.settings = {"settings": {
            "post_process_enabled": False, "post_process_provider_id": "openai", "post_process_selected_prompt_id": None,
            "post_process_prompts": [{"id": "x", "name": "x", "prompt": "x"}], "post_process_models": {},
            "post_process_providers": [{"id": "custom", "base_url": "http://localhost:11434/v1"}],
            "bindings": {"transcribe": {"current_binding": "ctrl+space"},
                         "transcribe_with_post_process": {"current_binding": "ctrl+shift+space"}}}}
        self.calls = []
        for target, name, value in (
                (connect_handy, "SETTINGS", self.path), (connect_handy, "BEFORE", os.path.join(temp.name, "before.json")),
                (connect_handy.handy_link, "running", lambda: True), (connect_handy.handy_link, "state", lambda: "idle"),
                (connect_handy.handy_link, "close", lambda: self.calls.append("close") or True),
                (connect_handy.handy_link, "send", lambda *a: self.calls.append(a))):
            patch = mock.patch.object(target, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    def write(self, data):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f)

    def test_connect_then_undo(self):
        self.write(self.settings)
        self.assertIsNone(connect_handy.switch(True))
        self.assertTrue(connect_handy.connected())
        self.assertEqual(connect_handy.read()[1]["bindings"]["transcribe_with_post_process"]["current_binding"], "ctrl+space")
        self.assertIsNone(connect_handy.switch(False))
        expected = copy.deepcopy(self.settings)
        expected["settings"]["post_process_models"]["custom"] = ""
        self.assertEqual(connect_handy.read()[0], expected)
        self.assertEqual(self.calls, ["close", ("--start-hidden",)] * 2)

    def test_old_handy_is_left_alone(self):
        self.write({"settings": {"bindings": {}}})
        self.assertIn("cập nhật Handy", connect_handy.switch(True))
        self.assertEqual(connect_handy.read()[0], {"settings": {"bindings": {}}})
        self.assertEqual(self.calls[-1], ("--start-hidden",))

    def test_does_not_interrupt_talking(self):
        self.write(self.settings)
        with mock.patch.object(connect_handy.handy_link, "state", lambda: "rec"):
            self.assertIn("Chờ xong", connect_handy.switch(True))
        self.assertEqual(self.calls, [])


if __name__ == "__main__":
    unittest.main()
