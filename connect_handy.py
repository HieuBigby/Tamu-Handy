"""Nối lệnh nói tiếng Việt vào Handy, hoặc gỡ ra. Handy ghi đè cài đặt khi đang chạy, nên
nếu nó đang mở thì được tắt đi rồi mở lại.

    py connect_handy.py          nối
    py connect_handy.py --undo   trả các cài đặt đó về như trước khi nối
"""
import json
import os
import sys
import time

import handy_link
import server
from app_paths import DATA
from i18n import _

SETTINGS = os.path.join(os.environ["APPDATA"], "com.pais.handy", "settings_store.json")
BEFORE = os.path.join(DATA, "handy_before.json")       # giá trị cũ của đúng những mục đã đổi
PROMPT_ID = "handy_button_spoken_commands"
PLAIN, SPOKEN = "transcribe", "transcribe_with_post_process"
SIMPLE = ("post_process_enabled", "post_process_provider_id", "post_process_selected_prompt_id")


def read():
    with open(SETTINGS, encoding="utf-8") as f:
        store = json.load(f)
    return store, store.get("settings", store)


def custom(s):
    return next(p for p in s["post_process_providers"] if p["id"] == "custom")


def connected():
    """Handy có đang gửi câu nói qua Tamu-Handy không."""
    try:
        s = read()[1]
        return bool(s["post_process_enabled"] and s["post_process_provider_id"] == "custom"
                    and custom(s)["base_url"] == server.BASE_URL
                    and s["post_process_selected_prompt_id"] == PROMPT_ID)
    except (OSError, ValueError, KeyError, StopIteration):
        return False


def connect(s):
    old = {k: s[k] for k in SIMPLE}
    old["base_url"], old["model"] = custom(s)["base_url"], s["post_process_models"].get("custom", "")
    old["keys"] = {b: s["bindings"][b]["current_binding"] for b in (PLAIN, SPOKEN)}
    s["post_process_enabled"], s["post_process_provider_id"] = True, "custom"
    s["post_process_selected_prompt_id"] = PROMPT_ID
    s["post_process_prompts"] = [p for p in s["post_process_prompts"] if p["id"] != PROMPT_ID] + [
        {"id": PROMPT_ID, "name": "Lệnh nói tiếng Việt", "prompt": "${output}"}]
    custom(s)["base_url"], s["post_process_models"]["custom"] = server.BASE_URL, server.MODEL
    # phím đang quen dùng sẽ đi qua lệnh nói; phím còn lại gõ nguyên văn
    s["bindings"][SPOKEN]["current_binding"] = old["keys"][PLAIN]
    s["bindings"][PLAIN]["current_binding"] = old["keys"][SPOKEN]
    return old


def undo(s, old):
    for k in SIMPLE:
        s[k] = old[k]
    s["post_process_prompts"] = [p for p in s["post_process_prompts"] if p["id"] != PROMPT_ID]
    custom(s)["base_url"], s["post_process_models"]["custom"] = old["base_url"], old["model"]
    for b, key in old["keys"].items():
        s["bindings"][b]["current_binding"] = key


def write(path, data):
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(path + ".tmp", path)


def switch(on):
    """Nối hoặc gỡ, kể cả khi Handy đang mở: tắt nó, sửa cài đặt rồi mở lại. Trả về None nếu xong, không thì lý do."""
    if on == connected():
        return None
    if not on and not os.path.exists(BEFORE):
        return _("Không còn bản ghi cài đặt cũ của Handy. Bạn tắt \"Xử lý sau\" trong Handy giúp nhé.")
    if not os.path.exists(SETTINGS):
        return _("Chưa thấy cài đặt của Handy. Bạn mở Handy, làm xong phần chào mừng của nó rồi thử lại.")
    was_open = handy_link.running()
    if was_open:
        if handy_link.state() != "idle":
            return _("Handy đang nghe hoặc đang xử lý. Chờ xong câu này rồi thử lại.")
        if not handy_link.close():
            return _("Không tắt được Handy. Bạn thoát Handy ở khay hệ thống rồi thử lại.")
        time.sleep(0.5)
    try:
        store, s = read()
        if on:
            write(BEFORE, connect(s))
            write(SETTINGS, store)
        else:
            with open(BEFORE, encoding="utf-8") as f:
                undo(s, json.load(f))
            write(SETTINGS, store)
            os.remove(BEFORE)
        return None
    except (KeyError, StopIteration, TypeError):
        return _("Bản Handy này chưa có mục \"Xử lý sau\". Bạn cập nhật Handy rồi thử lại.")
    except (OSError, ValueError) as e:
        return _("Không sửa được cài đặt của Handy: {error}").format(error=e)
    finally:
        if was_open:
            handy_link.send("--start-hidden")


def main():
    problem = switch("--undo" not in sys.argv)
    print(problem or "Xong.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
