# ❤ Undertale Shutdown Timer

> *"SANS: hey buddy. set a timer. go touch grass."*

A shutdown timer app with Undertale RPG aesthetics — complete with character quotes, HP bar, battle buttons, and an optional jumpscare video.

![Platform](https://img.shields.io/badge/platform-Windows-blue)
![Python](https://img.shields.io/badge/python-3.8%2B-yellow)
![License](https://img.shields.io/badge/license-MIT-green)

---

## ✨ Features

- ⏱️ **Countdown timer** with hours, minutes, and seconds input
- ❤ **HP bar** that drains as time runs out
- 💬 **Character quotes** from Sans, Papyrus, Flowey, Undyne, Alphys, Toriel, Mettaton, and more
- 🎮 **Battle-style buttons** — FIGHT (start), ACT (pause), MERCY (cancel)
- ⚡ **Preset buttons** — 5m, 15m, 30m, 1h, 2h
- 💀 **Auto shutdown** when timer hits zero (optional)
- 😱 **Jumpscare video** at the end (optional)
- 🌟 Animated starfield background
- 🪟 Stays on top when time is almost up

---

## 📁 Project Structure

```
undertale_shutdown_timer/
├── undertale_shutdown_timer.py   # Main application
├── undertale_shutdown_timer.exe  # Pre-built Windows executable
├── RUN_TIMER.bat                 # Quick launcher (Windows)
├── heart.ico                     # App icon
├── heartbreak.mp4                # Jumpscare video
└── undertale_shutdown_timer.spec # PyInstaller build spec
```

---

## 🚀 How to Run

### Option 1 — Run the EXE (Windows, no install needed)
Double-click `undertale_shutdown_timer.exe` or run `RUN_TIMER.bat`.

### Option 2 — Run from Python source

**Requirements:**
- Python 3.8+
- pygame
- opencv-python *(optional, for jumpscare video)*

**Install dependencies:**
```bash
pip install pygame opencv-python
```

**Run:**
```bash
python undertale_shutdown_timer.py
```

> ⚠️ Make sure `heart.ico` and `heartbreak.mp4` are in the same folder as the script.

---

## 🔨 Build EXE from Source

Uses [PyInstaller](https://pyinstaller.org/):

```bash
pip install pyinstaller
pyinstaller undertale_shutdown_timer.spec
```

The compiled `.exe` will appear in the `dist/` folder.

---

## 🎮 How to Use

1. Set your desired time using the **H / M / S** input fields, or click a preset button.
2. Toggle **Shutdown when done** if you want your PC to shut down automatically.
3. Toggle **Jumpscare video** for a surprise at the end *(requires `heartbreak.mp4`)*.
4. Click **♥ FIGHT** to start the timer.
5. Click **» ACT** to pause, or **X MERCY** to cancel.

---

## ⚙️ Options

| Option | Description |
|---|---|
| **Shutdown when done** | Runs `shutdown /s /t 1` when timer reaches zero |
| **Jumpscare video** | Plays `heartbreak.mp4` in fullscreen at zero |

---

## 📝 Notes

- The shutdown feature uses the Windows `shutdown` command. **Use with caution** — save your work before starting!
- The jumpscare video (`heartbreak.mp4`) is included but can be replaced with any MP4 file of your choice.
- This app uses Windows-only APIs (`ctypes.windll`) for window focus management. It will not work on macOS or Linux without modifications.

---

## 🙏 Credits

Inspired by [Undertale](https://undertale.com/) by Toby Fox.  
All character names and dialogue are fan-made tributes.

---

*\* DETERMINATION.*
