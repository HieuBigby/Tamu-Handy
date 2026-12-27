"""Chạy: py -m unittest. Đọc câu trả lời của GitHub và quyết định có cập nhật không, không vào mạng."""
import io
import json
import unittest
import urllib.error
from unittest import mock

import updater

SHA = "ab" * 32


def release(tag="v0.10.0", url=updater.DOWNLOADS + "v0.10.0/Tamu-Handy-0.10.0-Setup.exe", digest="sha256:" + SHA):
    return {"tag_name": tag, "body": "Mới", "assets": [
        {"name": "ghi-chu.txt", "browser_download_url": updater.DOWNLOADS + "x.txt", "size": 1, "digest": digest},
        {"name": "Tamu-Handy-0.10.0-Setup.exe", "browser_download_url": url, "size": 5, "digest": digest}]}


class UpdaterTest(unittest.TestCase):
    def check(self, version, answer, quiet=False):
        u = updater.Updater(version)
        with mock.patch("urllib.request.urlopen", side_effect=[answer if isinstance(answer, Exception)
                                                                else io.BytesIO(json.dumps(answer).encode())]):
            u._check(quiet)
        return u

    def test_versions(self):
        self.assertEqual(self.check("0.9.9", release()).state, "available")
        self.assertEqual(self.check("0.10.0", release()).state, "latest")
        self.assertEqual(self.check("1.0.0", release()).state, "latest")
        self.assertEqual(self.check("0.9.9", release(tag="thu-nghiem")).state, "latest")

    def test_refuses_unknown_source_or_missing_checksum(self):
        self.assertEqual(self.check("0.1.0", release(url="https://example.com/Tamu-Handy-0.10.0-Setup.exe")).state, "latest")
        self.assertEqual(self.check("0.1.0", release(digest=None)).state, "latest")

    def test_errors(self):
        nothing_yet = urllib.error.HTTPError("", 404, "", {}, None)
        self.assertEqual(self.check("0.1.0", nothing_yet).state, "latest")
        self.assertEqual(self.check("0.1.0", OSError("x")).state, "error")
        self.assertEqual(self.check("0.1.0", OSError("x"), quiet=True).state, "idle")


if __name__ == "__main__":
    unittest.main()
