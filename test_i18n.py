"""Chạy: py -m unittest. Mọi câu hiện cho người dùng đều phải có bản tiếng Anh."""
import ast
import glob
import os
import re
import unittest

import i18n
from handy_button import IDLE_COLORS, SIZES
from setup_window import PAGES
from spoken import HELP_ALONE, HELP_ALONE_EN, HELP_INLINE, HELP_INLINE_EN

HERE = os.path.dirname(os.path.abspath(__file__))


def used():
    found = {*IDLE_COLORS, *SIZES, *(name for _, name in PAGES)}
    found |= {get for _, get in HELP_ALONE + HELP_INLINE + HELP_ALONE_EN + HELP_INLINE_EN if re.search(r"\w", get)}
    for path in glob.glob(os.path.join(HERE, "*.py")):
        with open(path, encoding="utf-8") as f:
            for node in ast.walk(ast.parse(f.read())):
                if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "_" and isinstance(node.args[0], ast.Constant):
                    found.add(node.args[0].value)
    return found


class English(unittest.TestCase):
    def test_nothing_missing_or_left_over(self):
        self.assertEqual(used() - set(i18n.EN), set())
        self.assertEqual(set(i18n.EN) - used(), set())

    def test_same_blanks(self):
        for vi, en in i18n.EN.items():
            self.assertEqual(set(re.findall(r"{\w+}", vi)), set(re.findall(r"{\w+}", en)), vi)


if __name__ == "__main__":
    unittest.main()
