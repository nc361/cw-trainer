# CW Morse Trainer

A lightweight desktop Morse code (CW) practice application built with Python, `tkinter`, and `pygame` for amateur radio operators.

## Features
- **Three Input Modes:** Spacebar straight key, `Space` / `J` iambic paddles, and mouse click keyer.
- **Click-Free Sidetone Engine:** Real-time sine wave synthesis with anti-click fade envelopes and adjustable pitch (400–1000 Hz), volume, and WPM (5–40 WPM).
- **Word Practice Zone:** Practice **Alphabet & Numbers**, **CW Abbreviations** (Q-codes, `73`, `88`, etc. with a fixed-height click-to-reveal meaning banner), and **Common Phrases**.
- **Active-Only Rolling WPM:** Tracks keying speed excluding pauses and half-speed audio hints.
- **Free-Key Sandbox:** Real-time Morse decoding with adaptive WPM tracking.

## Quick Start
```bash
sudo apt install python3-tk python3-pygame
python3 app.py
```
