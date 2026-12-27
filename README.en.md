<div align="center">

<img src="docs/images/logo.png" width="420" alt="Tamu-Handy">

**Voice typing on Windows in English and Vietnamese, with a floating button, voice commands and speech cleanup.**<br>
A companion app for [Handy](https://github.com/cjpais/Handy). Runs on your computer, works offline.

[Tiếng Việt](README.md) · **English**

[**Download for Windows**](https://github.com/HieuBigby/Tamu-Handy/releases/latest)

</div>

## What it does

| You say | It types |
|---|---|
| I I think um we should go | I think we should go |
| Meet on Thursday no wait Friday | Meet on Friday |
| Hello comma how are you question mark | Hello, how are you? |

- **Floating button.** Click to talk, click again to stop. Handy types into the window you are using.
- **Voice commands.** Say "new line", "comma" or "question mark", or say "send it" to press Enter.
- **Speech cleanup.** Removes filler words and repeats. An optional on-device AI also fixes slips of the tongue.
- **Yours to adjust.** Button colour and size, light and dark theme, Vietnamese or English interface.

<div align="center">
<img src="docs/images/button-en.png" width="300" alt="Pink: ready. Red: recording. Yellow: working.">
</div>

| Voice commands | Speech cleanup |
|---|---|
| ![List of voice commands](docs/images/commands-en.png) | ![Speech cleanup settings](docs/images/clean-en.png) |

## Install

You need Windows 10 or later, and [Handy](https://github.com/cjpais/Handy/releases/latest) installed and opened at least once.

1. Download and run [the installer](https://github.com/HieuBigby/Tamu-Handy/releases/latest).
   It is not code-signed yet, so Windows may warn you: click **More info**, then **Run anyway**.
2. Choose whether to download the AI (about 2.8 GB) and which folder to keep it in. You can also do this later.
3. Click **Connect to Handy**. Handy restarts once.
4. In Handy, set the speech language to the one you speak.

## Voice commands

The app tells English and Vietnamese sentences apart by itself. Other languages are typed as Handy hears them.

| Say | Result |
|---|---|
| new line, next line | new line |
| new paragraph | blank line between |
| bullet point | new line starting with `-` |
| period, full stop, comma, colon, semicolon | `.` `,` `:` `;` |
| ellipsis, question mark, exclamation mark | `…` `?` `!` |
| open bracket … close bracket | `( )` |
| open quote … close quote | `“ ”` |
| send it, send message, send the message *(on its own)* | presses Enter |
| undo that, scratch that, delete that *(on its own)* | presses Ctrl+Z |

Talking about a command does not trigger it: "add a comma" and "the trial period" stay as they are.

<details>
<summary><b>Vietnamese commands</b></summary>

| Say | Result |
|---|---|
| xuống dòng, xuống hàng | new line |
| xuống hai dòng, sang đoạn mới | blank line between |
| gạch đầu dòng | new line starting with `-` |
| dấu chấm, dấu phẩy, dấu hai chấm, dấu chấm phẩy | `.` `,` `:` `;` |
| dấu ba chấm, dấu chấm hỏi, dấu chấm than | `…` `?` `!` |
| mở ngoặc … đóng ngoặc | `( )` |
| mở ngoặc kép … đóng ngoặc kép | `“ ”` |
| gửi đi, gửi tin nhắn, gửi luôn *(on its own)* | presses Enter |
| xoá câu vừa rồi, bỏ câu vừa rồi, hoàn tác *(on its own)* | presses Ctrl+Z |

</details>

To type word for word, use Handy's other shortcut (usually Ctrl+Shift+Space).

## Questions

<details>
<summary><b>Is my voice sent anywhere?</b></summary>

Not by Tamu-Handy. Handy turns speech into text on your computer, and Tamu-Handy edits that text there too.
It goes online only to download the AI when you ask, and to check GitHub for a new version (you can turn that off).
</details>

<details>
<summary><b>Do I need the AI or a graphics card?</b></summary>

No. Commands, filler words and repeats work without them. Only slips of the tongue ("Thursday no wait Friday") need the AI.
It uses about 3 GB of graphics memory while loaded, and closes after 15 idle minutes.
</details>

<details>
<summary><b>Does it change Handy?</b></summary>

It changes Handy's shortcuts and "Post Processing" settings, and keeps a copy of the old ones. **Disconnect**, or uninstalling, puts them back.
</details>

## Run from source

Python 3.10 or later:

```powershell
py -m pip install -r requirements.txt
py handy_button.py
```

Tests: `py -m unittest`. Installer: `py packaging\build.py`. More notes (in Vietnamese): [docs/development.md](docs/development.md).

## Credits

[Handy](https://github.com/cjpais/Handy) does the speech recognition. Tamu-Handy is an independent project, not an official Handy product.
The optional AI is [Qwen3.5-4B](https://huggingface.co/unsloth/Qwen3.5-4B-GGUF) running on [llama.cpp](https://github.com/ggml-org/llama.cpp).
The name is set in [Baloo 2](https://github.com/EkType/Baloo2) ([SIL Open Font License](fonts/Baloo2-OFL.txt)).

## License

[MIT](LICENSE). Libraries, the font and the AI keep their own licenses, listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
