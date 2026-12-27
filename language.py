"""Đoán một câu là tiếng Anh hay tiếng Việt, để dùng đúng bộ lệnh nói và cách dọn câu."""
import re
import unicodedata

_COMMON = set("the a an i you he she it we they is are was were be to of in on at for with and or but not this that my your "
              "have has do did will can would should please thanks".split())


def english(text):
    """Câu không có chữ nào mang dấu thì là tiếng Anh. Có vài chữ có dấu (tên riêng, "phở") thì phải thấy từ tiếng Anh hay gặp."""
    words = re.findall(r"\w+", unicodedata.normalize("NFC", text).lower())
    accented = sum(not w.isascii() for w in words)
    if not accented:
        return bool(words)
    return accented * 5 <= len(words) and sum(w in _COMMON for w in words) >= 2
