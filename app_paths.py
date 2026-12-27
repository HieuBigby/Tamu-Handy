"""App đang nằm ở đâu và ghi dữ liệu của nó vào đâu."""
import os
import sys

FROZEN = getattr(sys, "frozen", False)         # đang chạy bản đã đóng gói thành .exe
HERE = os.path.dirname(os.path.abspath(sys.executable if FROZEN else __file__))
DATA = os.path.join(HERE, "Data") if FROZEN else HERE      # gỡ cài đặt sẽ xoá thư mục Data này
FONTS = os.path.join(getattr(sys, "_MEIPASS", HERE), "fonts")
os.makedirs(DATA, exist_ok=True)
