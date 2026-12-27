"""Dịch vụ nhỏ trên máy này: Handy gửi câu vừa nghe được, nhận lại câu đã đổi lệnh nói
thành dấu và dọn chỗ nói vấp.

Handy gọi nó như một nhà cung cấp AI "Custom"; mọi thứ chạy trên máy này, không gửi gì ra mạng.
"""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from spoken import action, convert

PORT = 47391
BASE_URL = f"http://127.0.0.1:{PORT}/v1"
MODEL = "lenh-noi"


class Server(ThreadingHTTPServer):
    allow_reuse_address = False        # trên Windows, True cho phép hai app cùng giành một cổng
    daemon_threads = True


def start(press_instead, tidy_up, port=PORT):
    """press_instead(lệnh, số lần) được gọi khi cả câu là lệnh bấm phím, không có chữ nào để Handy gõ.
    tidy_up(câu) trả về câu đã dọn chỗ nói vấp."""
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def reply(self, code, data):
            body = json.dumps(data).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            try:
                self.wfile.write(body)
            except OSError:            # Handy đã huỷ câu này
                pass

        def do_GET(self):
            self.reply(200, {"object": "list", "data": [{"id": MODEL, "object": "model"}]})

        def do_POST(self):
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            # trang web trong trình duyệt không được gọi vào đây
            if self.headers.get("Origin") or "json" not in (self.headers.get("Content-Type") or ""):
                return self.reply(403, {"error": "forbidden"})
            try:
                said = json.loads(body)["messages"][-1]["content"]
                typed = convert(said)
            except (ValueError, KeyError, IndexError, TypeError):
                return self.reply(400, {"error": "bad request"})
            if said.strip() and not typed.strip():
                press_instead("newline", typed.count("\n"))
            elif name := action(said):
                press_instead(name, 1)
            else:
                typed = tidy_up(typed)
            self.reply(200, {"object": "chat.completion", "model": MODEL, "choices": [
                {"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": typed}}]})

        def log_message(self, *args):  # pythonw không có stderr; cũng không ghi lại lời nói
            pass

    server = Server(("127.0.0.1", port), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server
