"""Đổi lệnh nói trong câu ("xuống dòng", "dấu phẩy"...) thành ký tự thật."""
import re
import unicodedata

from language import english

# lệnh nói -> (loại, ký tự)
COMMANDS = {
    "xuống dòng": ("line", "\n"), "xuống hàng": ("line", "\n"),
    "xuống rồng": ("line", "\n"),                         # Handy hay nghe nhầm
    "xuống hai dòng": ("line", "\n\n"), "xuống 2 dòng": ("line", "\n\n"), "sang đoạn mới": ("line", "\n\n"),
    "gạch đầu dòng": ("line", "\n- "),
    "dấu chấm": ("mark", "."), "dấu phẩy": ("mark", ","),
    "dấu chấm hỏi": ("mark", "?"), "dấu hỏi chấm": ("mark", "?"), "dấu hỏi": ("mark", "?"),
    "dấu chấm than": ("mark", "!"), "dấu hai chấm": ("mark", ":"), "dấu 2 chấm": ("mark", ":"),
    "dấu chấm phẩy": ("mark", ";"), "dấu ba chấm": ("mark", "…"), "dấu 3 chấm": ("mark", "…"),
    "mở ngoặc kép": ("open", "\u201c"), "đóng ngoặc kép": ("close", "\u201d"),
    "mở ngoặc": ("open", "("), "đóng ngoặc": ("close", ")"),
}
# Chỉ dùng trong câu tiếng Anh, để câu tiếng Việt có chen "comma", "new line" không bị đổi
ENGLISH = {
    "new line": ("line", "\n"), "newline": ("line", "\n"), "next line": ("line", "\n"),
    "new paragraph": ("line", "\n\n"), "bullet point": ("line", "\n- "),
    "period": ("mark", "."), "full stop": ("mark", "."), "comma": ("mark", ","),
    "question mark": ("mark", "?"), "exclamation mark": ("mark", "!"), "exclamation point": ("mark", "!"),
    "colon": ("mark", ":"), "semicolon": ("mark", ";"), "semi colon": ("mark", ";"),
    "ellipsis": ("mark", "…"), "dot dot dot": ("mark", "…"),
    "open quote": ("open", "\u201c"), "open quotes": ("open", "\u201c"),
    "close quote": ("close", "\u201d"), "close quotes": ("close", "\u201d"), "end quote": ("close", "\u201d"),
    "open parenthesis": ("open", "("), "open parentheses": ("open", "("), "open bracket": ("open", "("),
    "close parenthesis": ("close", ")"), "close parentheses": ("close", ")"), "close bracket": ("close", ")"),
}
# Chỉ có tác dụng khi CẢ CÂU là lệnh, để không gửi hay xoá nhầm. Câu dài hơn một chút dễ được nghe đúng hơn.
ACTIONS = {
    "undo": {"hoàn tác", "hoàn tác đi", "hoàn tác câu vừa rồi", "xoá câu vừa rồi", "xoá câu vừa nãy", "bỏ câu vừa rồi",
             "hoàn tất câu vừa rồi",                        # Handy hay nghe "tác" thành "tất"
             "undo", "undo that", "scratch that", "delete that", "delete the last sentence"},
    "send": {"gửi", "gửi đi", "gửi luôn", "gửi luôn đi", "gửi tin nhắn", "gửi tin nhắn đi",
             "người đi", "người tin nhắn", "người tin nhắn đi",    # Handy hay nghe "gửi" thành "người"
             "send", "send it", "send message", "send the message"},
}
# Đứng ngay trước / sau thì là đang NHẮC TỚI chứ không ra lệnh: "cái nút xuống dòng", "dấu chấm câu"
MENTION_BEFORE = {"lệnh", "nút", "chữ", "từ", "cụm", "phím", "tính năng", "chức năng", "cái", "thêm", "bỏ",
                  "xoá", "xóa", "gõ", "đặt", "dùng", "như", "như là", "kiểu", "các", "những", "tự", "tự động"}
MENTION_AFTER = {"câu", "ngã", "này", "đó", "kia"}

# "a comma", "add a new line" / "comma key", "new line of products"
ENGLISH_BEFORE = {"a", "an", "the", "each", "every", "any", "another", "my", "your", "our", "their", "its", "word", "phrase",
                  "add", "insert", "type", "press", "use", "say", "oxford", "serial"}
ENGLISH_AFTER = {"key", "button", "command", "character", "symbol", "sign", "separated", "delimited", "splice", "of",
                 "cancer", "surgery", "manager", "managers"}
# "period" còn là "thời kỳ": "the trial period", "a two week period", "during this period", "period between"
_PERIOD_BEFORE = re.compile(
    r"(?:\b(?:trial|time|grace|long|longer|short|shorter|brief|difficult|tough|busy|quiet|waiting|notice|holding|same|whole|entire|"
    r"first|second|third|last|previous|current|probation|probationary|training|testing|transition|transitional|recovery|"
    r"payment|billing|tax|reporting|review|cooling|cooldown|historical|medieval|victorian|colonial|menstrual)"
    r"|\b(?:\d+|two|three|four|five|six|seven|ten|twelve|thirty|ninety)[ -](?:minute|hour|day|week|month|year)"
    r"|\b(?:during|in|for|over|after|before|throughout|within) (?:this|that))$", re.IGNORECASE)
_PERIOD_AFTER = {"between", "during", "when", "where", "was", "is", "has", "ends", "ended", "starts", "started", "from"}


def _pattern(commands):
    phrases = "|".join(re.escape(p) for p in sorted(commands, key=len, reverse=True)).replace(r"\ ", r"\s+")
    return re.compile(rf"(?<!\w)({phrases})(?!\w)([,.;:!?…]*)", re.IGNORECASE)


_VIETNAMESE_ONLY, _BOTH = _pattern(COMMANDS), _pattern(COMMANDS | ENGLISH)


def action(text):
    """"undo" / "send" nếu cả câu đúng là lệnh đó, không thì None."""
    said = " ".join(re.findall(r"\w+", unicodedata.normalize("NFC", text).lower())).replace("xóa", "xoá")
    return next((name for name, phrases in ACTIONS.items() if said in phrases), None)


# Hiện trong cửa sổ Cài đặt: (cách nói, ra gì)
HELP_INLINE = [("xuống dòng, xuống hàng", "sang dòng mới"), ("xuống hai dòng, sang đoạn mới", "cách một dòng trống"),
               ("gạch đầu dòng", "dòng mới có dấu -"), ("dấu chấm, dấu phẩy, dấu hai chấm, dấu chấm phẩy", ".  ,  :  ;"),
               ("dấu ba chấm, dấu chấm hỏi, dấu chấm than", "…  ?  !"),
               ("mở ngoặc … đóng ngoặc", "( )"), ("mở ngoặc kép … đóng ngoặc kép", "“ ”")]
HELP_ALONE = [("gửi đi, gửi tin nhắn, gửi luôn", "bấm Enter"),
              ("xoá câu vừa rồi, bỏ câu vừa rồi, hoàn tác", "bấm Ctrl+Z")]


# Bản tiếng Anh của hai danh sách trên, cùng thứ tự
HELP_INLINE_EN = [("new line, next line", "sang dòng mới"), ("new paragraph", "cách một dòng trống"),
                  ("bullet point", "dòng mới có dấu -"), ("period, full stop, comma, colon, semicolon", ".  ,  :  ;"),
                  ("ellipsis, question mark, exclamation mark", "…  ?  !"),
                  ("open bracket … close bracket", "( )"), ("open quote … close quote", "“ ”")]
HELP_ALONE_EN = [("send it, send message, send the message", "bấm Enter"), ("undo that, scratch that, delete that", "bấm Ctrl+Z")]


def _mentioned_english(phrase, before, after, trailing):
    before = before.rstrip(" ")
    if before.lower().split(" ")[-1] in ENGLISH_BEFORE or phrase == "period" and _PERIOD_BEFORE.search(before):
        return True
    following = re.match(r"[ -]*(\w+)", after)
    return not trailing and bool(following) and (
        following[1] in ENGLISH_AFTER or phrase == "period" and following[1] in _PERIOD_AFTER)


def _mentioned(before, after, trailing):
    words = before.rstrip(" ").lower().split(" ")
    if words[-1] in MENTION_BEFORE or " ".join(words[-2:]) in MENTION_BEFORE:
        return True
    following = re.match(r"\s*(\w+)", after)
    return not trailing and bool(following) and following[1].lower() in MENTION_AFTER


def convert(text):
    text = unicodedata.normalize("NFC", text)
    out, pos, last, last_trailing = "", 0, None, ""

    def add(words):
        """Nối phần chữ thường vào sau lệnh vừa rồi: đúng dấu cách và chữ hoa."""
        nonlocal out
        if last is None:
            out += words
            return
        words = words.lstrip()
        if not words:
            return
        kind, char = last
        if kind == "line" or char in ".?!":
            words = words[0].upper() + words[1:]
        elif kind != "close" and re.search(r"[.?!]", last_trailing):
            # model tưởng hết câu nên viết hoa; giữ nguyên nếu là tên riêng ("Hà Nội") hay viết tắt
            w = words.split()
            if not (len(w) > 1 and w[1][0].isupper()) and not w[0][1:].isupper() and not re.match(r"I\b", w[0]):
                words = words[0].lower() + words[1:]
        if kind in ("mark", "close") and words[0] not in ",.;:!?…)":
            out += " "
        out += words

    for m in (_BOTH if english(text) else _VIETNAMESE_ONLY).finditer(text):
        phrase, around = re.sub(r"\s+", " ", m[1].lower()), (text[pos:m.start()], text[m.end():], m[2])
        if _mentioned(*around) if phrase in COMMANDS else _mentioned_english(phrase, *around):
            continue
        add(text[pos:m.start()])
        kind, char = COMMANDS.get(phrase) or ENGLISH[phrase]
        if kind == "line":
            just_said = last and last[0] == "mark" and not text[pos:m.start()].strip()     # "Chào anh dấu phẩy xuống dòng"
            out = out.rstrip(" " if just_said else " ,;")
        elif kind == "open":
            out = out.rstrip(" ,")
            if out and out[-1] not in "\n(\u201c" and not out.endswith("\n-"):
                out += " "
            elif out.endswith("\n-"):
                out += " "
        elif not out.endswith("\n- "):
            out = out.rstrip(" ,;:.!?…")
        out += char
        if kind == "close":
            out += "".join(c for c in m[2] if c in ".?!")
        last, last_trailing, pos = (kind, char), m[2], m.end()
    add(text[pos:])
    return out
