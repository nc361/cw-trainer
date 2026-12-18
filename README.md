# CW Morse Trainer

A lightweight desktop Morse code (CW) practice application built with Python, `tkinter`, and `pygame` for amateur radio operators.

## Windows Quick Start (No Installation Required)
1. Go to the **[Releases](https://github.com)** section on the right side of this page and download **`CW-Trainer.exe`**.
2. Double-click **`CW-Trainer.exe`** to launch (runs directly from your desktop or a USB drive).
3. *Note:* Because the executable is unsigned, Windows Defender SmartScreen may show a **"Windows protected your PC"** prompt on first launch—click **More info** -> **Run anyway**.

## Features
- **Three Input Modes:**
  - **Spacebar Straight Key:** Hold `Space` (`short = dit`, `long = dah`).
  - **Iambic Paddles:** Tap or hold `Space` (`dit`) and `J` (`dah`) at your target WPM.
  - **Mouse Click Key:** Click and hold the on-screen key pad.
- **Click-Free Sidetone Engine:** Smooth sine-wave audio with anti-click fade envelopes and live sliders for WPM (5–40), Pitch (400–1000 Hz), and Volume.
- **Word Practice Zone:** Practice **Alphabet & Numbers**, **CW Abbreviations** (Q-codes, `73`, `88`, etc. with a click-to-reveal meaning banner), and **Common Phrases**.
- **Active-Only Rolling WPM:** Tracks keying speed excluding pauses and half-speed audio hints.
- **Free-Key Sandbox:** Real-time Morse decoding with adaptive WPM tracking.

## Run From Source (Linux / Mac / Windows)
```bash
pip install pygame
python3 app.py
```
*(On Debian/Ubuntu/Linux Mint, you can also install via `sudo apt install python3-tk python3-pygame`.)*
