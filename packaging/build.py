"""Tạo bộ cài Tamu-Handy:  py packaging\\build.py  ->  dist/Tamu-Handy-<phiên bản>-Setup.exe

Số phiên bản lấy từ APP_VERSION trong handy_button.py. Cần:
  py -m venv .venv  rồi  .venv\\Scripts\\python -m pip install -r requirements.txt pyinstaller
  Inno Setup 6:  winget install JRSoftware.InnoSetup
"""
import glob
import hashlib
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BUILD = os.path.join(ROOT, "build")
PYTHON = os.path.join(ROOT, ".venv", "Scripts", "python.exe")

VERSION_INFO = """VSVersionInfo(
  ffi=FixedFileInfo(filevers={nums}, prodvers={nums}),
  kids=[StringFileInfo([StringTable('040904B0', [
      StringStruct('FileDescription', 'Tamu-Handy'), StringStruct('FileVersion', '{ver}'),
      StringStruct('OriginalFilename', 'TamuHandy.exe'), StringStruct('ProductName', 'Tamu-Handy'),
      StringStruct('ProductVersion', '{ver}')])]),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])])
"""


def find_iscc():
    places = [shutil.which("ISCC")] + [os.path.join(os.environ.get(root, ""), *sub, "Inno Setup 6", "ISCC.exe") for root, sub in
              (("LOCALAPPDATA", ["Programs"]), ("ProgramFiles(x86)", []), ("ProgramFiles", []))]
    return next((p for p in places if p and os.path.exists(p)), None) or sys.exit("Chưa có Inno Setup 6.")


def run(*command):
    subprocess.run(command, check=True, cwd=ROOT)


def collect_licenses():
    """Chép giấy phép của các thư viện nằm trong bộ cài vào build/licenses. Thiếu file nào thì dừng."""
    out = os.path.join(BUILD, "licenses")
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    base = subprocess.run([PYTHON, "-c", "import sys; print(sys.base_prefix)"], check=True, capture_output=True, text=True).stdout.strip()
    shutil.copy(os.path.join(base, "LICENSE.txt"), os.path.join(out, "Python.txt"))
    shutil.copy(os.path.join(base, "tcl", "tk8.6", "license.terms"), os.path.join(out, "TclTk.txt"))
    shutil.copy(os.path.join(ROOT, "fonts", "Baloo2-OFL.txt"), out)
    packages = os.path.join(ROOT, ".venv", "Lib", "site-packages")
    for name in ("pystray", "pillow", "six", "pyinstaller"):
        found = [f for f in glob.glob(os.path.join(packages, f"{name}-*.dist-info", "**", "*"), recursive=True)
                 if os.path.isfile(f) and os.path.basename(f).upper().startswith(("LICENSE", "COPYING"))]
        if not found:
            sys.exit(f"Không thấy giấy phép của {name}.")
        for f in found:
            stem = os.path.basename(f).removesuffix(".txt")
            shutil.copy(f, os.path.join(out, f"{name}-{stem}.txt"))


def main():
    if not os.path.exists(PYTHON):
        sys.exit(__doc__)
    with open(os.path.join(ROOT, "handy_button.py"), encoding="utf-8") as f:
        version = re.search(r'^APP_VERSION = "([\d.]+)"', f.read(), re.M)[1]
    os.makedirs(BUILD, exist_ok=True)
    with open(os.path.join(BUILD, "version_info.txt"), "w", encoding="utf-8") as f:
        f.write(VERSION_INFO.format(nums=tuple(map(int, version.split("."))) + (0,), ver=version))
    collect_licenses()
    run(PYTHON, "handy_button.py", "--make-icon", os.path.join(ROOT, "tamu_handy.ico"))
    run(PYTHON, "-m", "PyInstaller", "--noconfirm", "--clean", "--log-level", "WARN", "--distpath", os.path.join(BUILD, "pyi"),
        "--workpath", os.path.join(BUILD, "work"), os.path.join(ROOT, "packaging", "TamuHandy.spec"))
    run(find_iscc(), "/Qp", f"/DAppVersion={version}", os.path.join(ROOT, "packaging", "installer.iss"))
    out = os.path.join(ROOT, "dist", f"Tamu-Handy-{version}-Setup.exe")
    with open(out, "rb") as f:
        print(f"{out}\n{os.path.getsize(out) / 1e6:.1f} MB, SHA-256 {hashlib.sha256(f.read()).hexdigest()}")


if __name__ == "__main__":
    main()
