# Third-party notices

Tamu-Handy's own code is under the [MIT License](LICENSE). The parts below belong to other people and keep their own licenses.

## Included in the installer

The full license texts are in the `licenses` folder next to the installed app.

| Part | License | Source |
|---|---|---|
| Python 3.12, with Tcl/Tk, OpenSSL and the other libraries it ships with | PSF License and the licenses listed in the same file | https://www.python.org |
| pystray 0.19.5 | LGPL-3.0 | https://github.com/moses-palmer/pystray |
| Pillow | MIT-CMU, with its bundled libraries | https://github.com/python-pillow/Pillow |
| six | MIT | https://github.com/benjaminp/six |
| PyInstaller bootloader | GPL-2.0 with an exception that allows any app to be packaged with it | https://github.com/pyinstaller/pyinstaller |
| Baloo 2 font | SIL Open Font License 1.1 | https://github.com/EkType/Baloo2 |

pystray is used unmodified. To run Tamu-Handy with a different version of it, install that version and run the app from source, or rebuild the installer with `py packaging\build.py`.

The Vietnamese text of the installer (`packaging/Vietnamese.isl`) is a translation by memecoder for [Inno Setup](https://jrsoftware.org/isinfo.php).

## Downloaded only when you ask for the AI

| Part | License | Source |
|---|---|---|
| llama.cpp | MIT | https://github.com/ggml-org/llama.cpp |
| Qwen3.5-4B | Apache-2.0 | https://huggingface.co/unsloth/Qwen3.5-4B-GGUF |

## Used alongside, not included

[Handy](https://github.com/cjpais/Handy) is a separate app that you install yourself.
