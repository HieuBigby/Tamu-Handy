# PyInstaller: đóng gói thành build/pyi/TamuHandy (TamuHandy.exe + _internal).
# Không gọi trực tiếp, dùng:  py packaging\build.py
import os

ROOT = os.path.abspath(os.path.join(SPECPATH, ".."))
a = Analysis([os.path.join(ROOT, "handy_button.py")], pathex=[ROOT], datas=[(os.path.join(ROOT, "fonts"), "fonts")],
             hiddenimports=["pystray._win32"],
             excludes=["numpy", "setuptools", "pip", "unittest", "pydoc", "test"])
exe = EXE(PYZ(a.pure), a.scripts, [], exclude_binaries=True, name="TamuHandy", console=False,
          icon=os.path.join(ROOT, "tamu_handy.ico"), version=os.path.join(ROOT, "build", "version_info.txt"),
          upx=False)                # UPX hay làm antivirus báo nhầm
coll = COLLECT(exe, a.binaries, a.datas, name="TamuHandy", upx=False)
