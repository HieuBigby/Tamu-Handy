"""Dọn câu nói vấp. Tiếng ngập ngừng và chữ lặp thì bỏ bằng quy tắc; chỗ nói sai rồi sửa lại
("thứ năm à không thứ sáu") thì hỏi AI chạy trên máy (local_ai.py).

AI chỉ được xoá phần nói sai kết thúc đúng ở cụm sửa lời ("à không", "nhầm"...), hoặc phần nói lại y ý đã có
trong câu. Nó thêm, đổi hay xoá chỗ khác thì bỏ kết quả đó, dùng câu ban đầu: thà còn vấp chứ không để sai ý.
"""
import functools
import re

from language import english

_FILLER = re.compile(r"(?<!\w)(?:ờ+m*|ừm+|ưm+|ơ+m|ậm ờ)(?!\w)[,.…]*\s*", re.IGNORECASE)
# chữ lặp liền nhau chắc chắn là vấp; chữ khác thì có thể là từ láy ("xanh xanh", "từ từ", "ngày ngày")
_NEVER_DOUBLED = "mình|tôi|em|bạn|nó|họ|cái|con|một|hai|là|thì|mà|và|với|của|cho|để|những|các|này|rồi|được|không|có|nếu|tại|bị|lúc|vào|sẽ|đang|thứ|hôm|cuộc|trong|nên|vì|khi|ở|như|nhưng|muốn|phải"
_DOUBLED = re.compile(rf"(?<!\w)({_NEVER_DOUBLED})(?:,? (?:(?:à|ừ),? )?\1)+(?!\w)", re.IGNORECASE)
_DOUBLED_DAY = re.compile(r"(?<!\w)(ngày)(?:,? ngày)+(?= (?:mai|kia|mốt|hôm|thứ|\d))", re.IGNORECASE)
_DOUBLED_PHRASE = re.compile(r"(?<!\w)(\w+(?: \w+){1,4})(?:[,.…]* \1)+(?!\w)", re.IGNORECASE)
# Tiếng Anh. Không gộp "that that", "had had", "is is", "very very" vì có thể đúng ý; "thank you thank you" cũng để nguyên
_FILLER_EN = re.compile(r"(?<![\w'’-])(?:u+m+|u+h+m*|e+r+m+)(?![\w'’-])[,.…]*\s*", re.IGNORECASE)
_DOUBLED_EN = re.compile(r"(?<![\w'’])(the|an?|i|i['’]m|i['’]ll|i['’]ve|it['’]s|we|you|he|she|they|to|of|at|and|but|or|if|my|your|our|"
                         r"their|for|with|from|are|was|were)(?:[,.…]* \1)+(?![\w'’])", re.IGNORECASE)
_DOUBLED_PHRASE_EN = re.compile(r"(?<![\w'’])((?:i|we|you|he|she|it|they|the|a|my|there|this|in|on|at|to|for)(?:['’]\w+)?"
                                r"(?: [\w'’]+){1,4})(?:[,.…]* \1)+(?= \w)", re.IGNORECASE)
# "hình như là", "chắc là" thường là nội dung thật, chỉ coi là sửa lời khi có "à", "ủa"... đứng trước
_CORRECTION_WORDS = (
    r"(?:(?:à|ấy|ý|ơ|ủa) )?(?:không phải là|không phải|không không|nói nhầm|nhầm|nói lộn|lộn|nói lại là|nói lại|"
    r"đúng hơn là|ý (?:mình|tôi|em|anh|chị|tớ) là|ý là|xin lỗi)"
    r"|(?:à|ấy|ý|ơ|ủa) (?:mà )?(?:không|hình như là|hình như|chắc là|đúng rồi|quên)")
_CORRECTION = re.compile(rf"\w[,.…]* (?:{_CORRECTION_WORDS})(?!\w)[,.…]* \w", re.IGNORECASE)
_ENDS_CORRECTED = re.compile(rf"(?:^|(.*?) )(?:{_CORRECTION_WORDS})(?: à| ừ| là)*$")
_CORRECTION_WORDS_EN = (
    r"(?:oh |uh |um |ah )?(?:no wait|wait no|no no|no sorry|sorry no|no actually|actually no|no i mean(?:t)?|sorry i mean(?:t)?|"
    r"no make (?:that|it)|make that|or rather|scratch that|correction|i mean(?:t)?|sorry|wait|no)")
# "I'm sorry", "what I mean", "wait for" là nội dung thật
_CORRECTION_EN = re.compile(
    r"\w[,.…]* (?:(?:no|sorry|actually|wait|oh|uh|um|ah)[,.…]* )?(?:no,? wait|wait,? no|no,? no|no,? sorry|no,? actually|actually,? no|"
    r"(?:no|sorry),? i mean(?:t)?|make that|or rather|scratch that|correction|"
    r"(?<!what )(?<!if )(?<!do )(?<!that )(?<!when )(?<!know )i mean(?:t)?|"
    r"(?<!m )(?<!am )(?<!so )(?<!re )(?<!are )(?<!say )(?<!very )(?<!really )(?<!feel )(?<!was )sorry)(?!\w)[,.…]* \w", re.IGNORECASE)
_ENDS_CORRECTED_EN = re.compile(rf"(?:^|(.*?) )(?:{_CORRECTION_WORDS_EN})$")
_NUMBERS = {w: str(n) for n, w in enumerate("không một hai ba bốn năm sáu bảy tám chín mười".split()) if n}
_NUMBERS |= {w: str(n) for n, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split()) if n}
_NEGATIVES = {"không", "chưa", "chẳng", "đừng", "chả", "not", "no", "never", "t", "cannot", "without", "nothing", "none"}     # t: don't
_PARTICLES = set("à ừ ơ ờ ạ cơ ấy ý đấy thì là mà nha nhé nhỉ ủa oh well ah um uh ok okay".split())       # bỏ đi không mất ý

# Hiện trong cửa sổ Cài đặt: (câu nói, câu gõ ra, có cần AI không)
SHOWN = [("Mình mình đang ờ đi chợ", "Mình đang đi chợ", False), ("Họp thứ năm à không thứ sáu", "Họp thứ sáu", True)]
SHOWN_EN = [("I I think um we should go", "I think we should go", False), ("Meet on Thursday no wait Friday", "Meet on Friday", True)]

PROMPT = """Bạn dọn câu tiếng Việt được chép từ lời nói. Người nói có khi nói sai rồi sửa lại ngay bằng "à không", "nhầm", "không phải", "ý mình là"...
Khi đó hãy XOÁ phần nói sai cùng cụm sửa lời, giữ phần đã sửa. Nếu sau khi sửa người nói lặp lại cả ý lần nữa thì chỉ giữ một lần.
Tuyệt đối không thêm, không thay, không đảo chữ.
Nếu các cụm đó là nội dung thật của câu, không phải sửa lời, thì chép lại câu y nguyên. Không trả lời câu hỏi trong câu.
Chỉ viết ra câu đã dọn."""
EXAMPLES = [
    ("mai mình họp lúc hai giờ à không ba giờ chiều nhé", "mai mình họp lúc ba giờ chiều nhé"),
    ("Cái áo này không phải của mình đâu", "Cái áo này không phải của mình đâu"),
    ("Gửi cho Lan, nhầm, gửi cho Hương bản báo cáo tháng này", "Gửi cho Hương bản báo cáo tháng này"),
    ("Hôm qua mình bấm nhầm nút nên bị mất bài", "Hôm qua mình bấm nhầm nút nên bị mất bài"),
    ("Em ở quận bảy ý em là quận tám, đi thẳng là tới", "Em ở quận tám, đi thẳng là tới"),
    ("Tối nay mình ăn ở quán Hoa à hình như là quán Sen tối nay ăn ở quán Sen", "Tối nay mình ăn ở quán Sen"),
    ("Mình thấy hình như là máy in hết mực rồi", "Mình thấy hình như là máy in hết mực rồi"),
    ("Việc này không phải khó mà là mất thời gian", "Việc này không phải khó mà là mất thời gian"),
]

PROMPT_EN = """You clean up English sentences transcribed from speech. Speakers sometimes say something wrong and fix it right away with "no wait", "I mean", "sorry", "scratch that", "actually no"...
When they do, DELETE the wrong part and the correcting phrase, and keep the corrected part. If the speaker then repeats the whole idea, keep it only once.
Never add, change or reorder words.
If those phrases are real content and not a correction, copy the sentence unchanged. Never answer a question in the sentence.
Write only the cleaned sentence."""
EXAMPLES_EN = [
    ("let's meet at two no wait three in the afternoon", "let's meet at three in the afternoon"),
    ("I'm sorry I missed your call yesterday", "I'm sorry I missed your call yesterday"),
    ("Send it to Anna, sorry, send it to Maria before lunch", "Send it to Maria before lunch"),
    ("There was no way to fix it, I mean it was completely broken", "There was no way to fix it, I mean it was completely broken"),
    ("The red one I mean the blue one is on the table", "The blue one is on the table"),
    ("We need ten chairs, actually no, twelve chairs for the party", "We need twelve chairs for the party"),
    ("She said no, sorry, we are closed today", "She said no, sorry, we are closed today"),
    ("I want to buy milk and I want to buy bread", "I want to buy milk and I want to buy bread"),
]


def words(text):
    return re.findall(r"\w+", text.lower())


def tidy(text):
    """Phần dọn bằng quy tắc, không cần AI."""
    if english(text):
        out = _DOUBLED_PHRASE_EN.sub(r"\1", _DOUBLED_EN.sub(r"\1", _FILLER_EN.sub("", text)))
    else:
        out = _FILLER.sub("", text)
        out = _DOUBLED_PHRASE.sub(r"\1", _DOUBLED_DAY.sub(r"\1", _DOUBLED.sub(r"\1", out)))
    if not words(out):
        return text                                # cả câu chỉ là "Ừm." thì đó là câu trả lời
    out = re.sub(r"[ ,]+([.?!,])", r"\1", out).strip()
    return out[0].upper() + out[1:] if text[:1].isupper() else out


def _same(word):
    return _NUMBERS.get(word, word)


def corrected(text):
    """Có dấu hiệu nói sai rồi sửa, hoặc nói lại cả ý (một cụm 3 chữ, tiếng Anh thì 4, xuất hiện hai lần)."""
    w = [_same(x) for x in words(text)]
    size = 4 if english(text) else 3
    runs = [tuple(w[i:i + size]) for i in range(len(w) - size + 1)]
    return bool((_CORRECTION_EN if english(text) else _CORRECTION).search(text)) or len(set(runs)) < len(runs)


def safe(before, after):
    """after có đúng là before bỏ đi những đoạn được phép bỏ không."""
    old, new = words(before), words(after)
    kept = {_same(w) for w in new}
    ends_corrected = _ENDS_CORRECTED_EN if english(before) else _ENDS_CORRECTED
    if not new or len(new) >= len(old) or len(new) < len(old) * 0.25:
        return False

    def may_cut(start, end):
        block = old[start:end]
        fix = ends_corrected.match(" ".join(block))
        if fix and end < len(old):                 # "phần sai + cụm sửa lời", sau đó phải còn phần đúng
            wrong = (fix[1] or "").split()
            known = sum(_same(w) in kept for w in wrong)
            return bool(wrong) and (len(wrong) <= 6 or known >= len(wrong) * 0.6)
        # chữ đệm, hoặc chữ nói lại vẫn còn trong phần được giữ
        return not _NEGATIVES & set(block) and all(w in _PARTICLES or _same(w) in kept for w in block)

    @functools.lru_cache(None)
    def fits(i, j):
        if i == len(old):
            return j == len(new)
        if j < len(new) and old[i] == new[j] and fits(i + 1, j + 1):
            return True
        return any(may_cut(i, k) and fits(k, j) for k in range(i + 1, len(old) + 1))

    return fits(0, 0)


def clean(text, ask):
    """ask(câu) trả về câu AI đã dọn, hoặc None. Mỗi dòng dọn riêng để giữ đúng chỗ xuống dòng."""
    lines = []
    for line in text.split("\n"):
        mark, body = re.match(r"(- )?(.*)", line).groups()
        if words(body):
            body = tidy(body)
            if corrected(body):
                answer = (ask(body) or "").strip()
                if safe(body, answer):
                    body = answer[0].upper() + answer[1:] if body[0].isupper() else answer
        lines.append((mark or "") + body)
    return "\n".join(lines)
