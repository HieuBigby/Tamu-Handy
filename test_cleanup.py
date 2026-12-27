import unittest

from cleanup import SHOWN, SHOWN_EN, clean, corrected, safe


def no_ai(text):
    raise AssertionError("không được gọi AI: " + text)


class CleanupTest(unittest.TestCase):
    def test_rules_need_no_ai(self):
        for said, typed in {
            "Hôm nay trời đẹp, mình đi chơi nhé.": "Hôm nay trời đẹp, mình đi chơi nhé.",
            "Ờ mai mình bận nhé.": "Mai mình bận nhé.",
            "Mình ờ mình không biết.": "Mình không biết.",
            "Mình nghĩ là mình nghĩ là nên đổi màu.": "Mình nghĩ là nên đổi màu.",
            "Ừm.": "Ừm.",
            "Ừ, được.": "Ừ, được.",
            "Màu này xanh xanh, cứ từ từ.": "Màu này xanh xanh, cứ từ từ.",
            "Không phải ai cũng thích.": "Không phải ai cũng thích.",
            "Um, I think we should uh meet on Friday.": "I think we should meet on Friday.",
            "I, I want to go to the the store.": "I want to go to the store.",
            "I don't I don't know.": "I don't know.",
            "I know that that is true, and he had had enough.": "I know that that is true, and he had had enough.",
            "Again and again and again.": "Again and again and again.",
            "Thank you, thank you.": "Thank you, thank you.",
            "I'm sorry to hear that.": "I'm sorry to hear that.",
            "You know what I mean by that.": "You know what I mean by that.",
            "There is no time to wait for them.": "There is no time to wait for them.",
            "Cây cối um tùm quá.": "Cây cối um tùm quá.",
            "Cần mua\n- Ờ sữa\n- Trứng\n": "Cần mua\n- Sữa\n- Trứng\n",
        }.items():
            with self.subTest(said):
                self.assertEqual(clean(said, no_ai), typed)

    def test_ai_only_for_corrections(self):
        self.assertTrue(corrected("Họp thứ năm à không thứ sáu"))
        self.assertEqual(clean("Họp thứ năm à không thứ sáu nhé", lambda t: "họp thứ sáu nhé"), "Họp thứ sáu nhé")

    def test_correction_then_said_again(self):
        said = "Ngày mai mình có cuộc họp vào lúc 6 giờ à hình như là à bảy giờ ngày mai có cuộc họp lúc 7 giờ"
        self.assertTrue(corrected(said))
        self.assertTrue(safe(said, "Ngày mai mình có cuộc họp vào lúc 7 giờ"))
        self.assertFalse(safe(said, "Ngày mai mình có cuộc họp vào lúc 6 giờ"))
        self.assertFalse(corrected("Mình thấy hình như là trời sắp mưa"))

    def test_particles_and_repeats_may_go_but_not_meaning(self):
        said = "Ngày ngày mai mình có một cuộc họp vào lúc 6 giờ à hình như là 7 giờ cơ ngày mai lúc 7 giờ"
        self.assertEqual(clean(said, lambda t: "Ngày mai mình có một cuộc họp vào lúc 7 giờ"),
                         "Ngày mai mình có một cuộc họp vào lúc 7 giờ")
        self.assertFalse(safe("Mình gọi cho Nam rồi à quên mình chưa gọi cho Nam", "Mình gọi cho Nam rồi"))
        self.assertFalse(safe("Mình không ăn được hải sản à hình như là chỉ tôm thôi", "Mình ăn được hải sản"))

    def test_examples_in_settings_are_true(self):
        for said, typed, needs_ai in SHOWN + SHOWN_EN:
            self.assertEqual(corrected(said), needs_ai)
            self.assertEqual(clean(said, lambda t: typed), typed)

    def test_english_answers(self):
        said = "Send it to John, I mean Peter."
        self.assertEqual(clean(said, lambda t: "Send it to Peter."), "Send it to Peter.")
        for answer in (None, "Send it to John.", "Send it to Mary.", "Sure! Send it to Peter."):
            self.assertEqual(clean(said, lambda t: answer), said)
        self.assertFalse(safe("I don't like it, I mean the colour", "I like the colour"))
        self.assertFalse(safe("We do not want this, sorry, we do not want that", "We want that"))

    def test_bad_answers_keep_the_sentence(self):
        said = "Họp thứ năm à không thứ sáu nhé"
        for answer in (None, "", "Họp thứ bảy nhé", "Họp thứ năm nhé", "Họp thứ năm thứ sáu nhé", "Dạ, họp thứ sáu nhé"):
            with self.subTest(answer):
                self.assertEqual(clean(said, lambda t: answer), said)

    def test_meaning_is_never_flipped(self):
        said = "Mình bận chứ không phải mình không thích"
        self.assertFalse(safe(said, "Mình bận chứ mình không thích"))
        self.assertFalse(safe("Không phải mình không thích mà là mình bận", "Mình không thích mà là mình bận"))


if __name__ == "__main__":
    unittest.main()
