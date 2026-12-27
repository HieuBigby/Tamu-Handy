import re
import unittest

from spoken import (ACTIONS, COMMANDS, ENGLISH, HELP_ALONE, HELP_ALONE_EN, HELP_INLINE, HELP_INLINE_EN, action,
                    convert)

CASES = {
    # câu thường: không đụng tới
    "Hôm nay trời đẹp, mình đi chơi nhé.": "Hôm nay trời đẹp, mình đi chơi nhé.",
    "Giáo viên chấm điểm bài phẩy tay.": "Giáo viên chấm điểm bài phẩy tay.",
    # xuống dòng
    "Chào bạn xuống dòng hôm nay mình bận.": "Chào bạn\nHôm nay mình bận.",
    "Chào bạn, xuống dòng. Hôm nay mình bận.": "Chào bạn\nHôm nay mình bận.",
    "Chào bạn. Xuống dòng, hôm nay mình bận.": "Chào bạn.\nHôm nay mình bận.",
    "Xong chưa? Xuống hàng. Rồi.": "Xong chưa?\nRồi.",
    "Phần một xuống hai dòng phần hai": "Phần một\n\nPhần hai",
    "Chào bạn xuống dòng.": "Chào bạn\n",
    "Xuống dòng.": "\n",
    "Xuống rồng": "\n",
    "Xuống dòng, xuống dòng.": "\n\n",
    "Cần mua gạch đầu dòng sữa gạch đầu dòng trứng.": "Cần mua\n- Sữa\n- Trứng.",
    # dấu câu
    "Chào bạn dấu phẩy mình là Nam dấu chấm hôm nay vui": "Chào bạn, mình là Nam. Hôm nay vui",
    "Bạn khoẻ không dấu chấm hỏi": "Bạn khoẻ không?",
    "Bạn khoẻ không? Dấu chấm hỏi.": "Bạn khoẻ không?",
    "Tuyệt quá dấu chấm than.": "Tuyệt quá!",
    "Gồm có dấu hai chấm. Táo": "Gồm có: táo",
    "Mình ở dấu phẩy. Hà Nội": "Mình ở, Hà Nội",
    "Chờ chút dấu ba chấm": "Chờ chút…",
    "Anh Nam mở ngoặc trưởng nhóm đóng ngoặc đã đến.": "Anh Nam (trưởng nhóm) đã đến.",
    "Nó nói mở ngoặc kép đi thôi đóng ngoặc kép.": "Nó nói \u201cđi thôi\u201d.",
    "Hết dấu chấm xuống dòng tiếp": "Hết.\nTiếp",
    "Chào anh dấu phẩy xuống dòng em gửi file": "Chào anh,\nEm gửi file",
    # chỉ nhắc tới, không ra lệnh
    "Thêm tính năng như là xuống dòng nhé.": "Thêm tính năng như là xuống dòng nhé.",
    "Bấm nút xuống dòng đi.": "Bấm nút xuống dòng đi.",
    "Bạn thêm dấu phẩy vào đây.": "Bạn thêm dấu phẩy vào đây.",
    "Dấu chấm câu rất quan trọng.": "Dấu chấm câu rất quan trọng.",
    # tiếng Anh
    "Hello comma how are you question mark": "Hello, how are you?",
    "Hi John comma, new line, thanks for the update period. New paragraph. See you tomorrow.":
        "Hi John,\nThanks for the update.\n\nSee you tomorrow.",
    "I like this comma. I really do period": "I like this, I really do.",
    "We went to the office period then we left": "We went to the office. Then we left",
    "We need colon bullet point milk bullet point eggs": "We need:\n- Milk\n- Eggs",
    "He said open quote let's go close quote and left full stop": "He said \u201clet's go\u201d and left.",
    "The report open bracket final version close bracket is ready": "The report (final version) is ready",
    "Send it to Nguyễn comma and tell him it is ready period": "Send it to Nguyễn, and tell him it is ready.",
    "Dear team xuống dòng thank you for the report": "Dear team\nThank you for the report",
    # nhắc tới, hoặc nghĩa thường
    "Please add a comma here.": "Please add a comma here.",
    "Press the new line button.": "Press the new line button.",
    "They launched a new line of shoes.": "They launched a new line of shoes.",
    "The trial period ends on Friday.": "The trial period ends on Friday.",
    "It was a difficult period.": "It was a difficult period.",
    "It takes a two week period.": "It takes a two week period.",
    "Use a comma separated list.": "Use a comma separated list.",
    "He has colon cancer.": "He has colon cancer.",
    # câu tiếng Việt chen tiếng Anh: không đổi
    "Bạn thêm new line vào file này nhé.": "Bạn thêm new line vào file này nhé.",
    "Hết trial period rồi, comma này bỏ đi.": "Hết trial period rồi, comma này bỏ đi.",
}


class SpokenTest(unittest.TestCase):
    def test_cases(self):
        for said, typed in CASES.items():
            with self.subTest(said):
                self.assertEqual(convert(said), typed)

    def test_actions_need_the_whole_sentence(self):
        for said, name in {
            "Hoàn tác.": "undo", "Hoàn tất câu vừa rồi": "undo", "Xóa câu vừa rồi.": "undo", "Xoá câu vừa rồi": "undo", "Gửi đi!": "send", "gửi tin nhắn": "send",
            "người đi": "send", "Người tin nhắn": "send", "Người đi đường.": None,
            "Gửi đi cho anh Nam nhé.": None, "Mình muốn hoàn tác.": None, "Hoàn tất.": None, "Send it.": "send", "Send message": "send", "Scratch that.": "undo", "Send it to John.": None,
            "I want to undo that.": None, "Xuống dòng.": None, "": None,
        }.items():
            with self.subTest(said):
                self.assertEqual(action(said), name)

    def test_help_lists_only_real_commands(self):
        for say, _ in HELP_INLINE + HELP_ALONE + HELP_INLINE_EN + HELP_ALONE_EN:
            for phrase in re.split(r", | … ", say):
                with self.subTest(phrase):
                    self.assertTrue(phrase in COMMANDS | ENGLISH or any(phrase in p for p in ACTIONS.values()))

    def test_decomposed_unicode(self):
        import unicodedata
        self.assertEqual(convert(unicodedata.normalize("NFD", "Một xuống dòng hai")), "Một\nHai")


if __name__ == "__main__":
    unittest.main()
