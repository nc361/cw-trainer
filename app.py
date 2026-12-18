import random
import threading
import time
import tkinter as tk
from audio import Sidetone
from morse import CHAR_TO_MORSE, ALPHABET_CHARS, CW_ABBREVIATIONS, COMMON_PHRASES, TimingTracker, decode_sequence

class CWTrainerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("CW Trainer - Amateur Radio Morse Practice")
        self.root.geometry("920x720")
        self.root.configure(bg="#12161f")
        self.sidetone = Sidetone(freq=650, volume=0.6)
        self.tracker = TimingTracker(initial_wpm=15.0)
        self.input_mode = tk.StringVar(value="straight")
        self.active_zone = tk.StringVar(value="practice")
        self.pool_mode = tk.StringVar(value="abbrev")
        self.key_is_down = False
        self.press_start_time = 0.0
        self.current_symbols = ""
        self.letter_timer = None
        self.word_timer = None
        self.paddle_active = False
        self.hint_playing = False
        self.free_text = ""
        self.current_word = ""
        self.current_meaning = ""
        self.meaning_revealed = False
        self.char_index = 0
        self.words_completed = 0
        self._build_ui()
        self._bind_events()
        self._load_next_word()

    def _build_ui(self):
        top = tk.Frame(self.root, bg="#12161f", padx=18, pady=12)
        top.pack(fill="x")
        tk.Label(top, text="CW MORSE TRAINER", bg="#12161f", fg="#58a6ff", font=("Monospace", 16, "bold")).pack(side="left")
        mode_frame = tk.Frame(top, bg="#12161f")
        mode_frame.pack(side="right")
        for label, val in [("Space: Straight Key", "straight"), ("Space / J: Paddles", "paddles"), ("Mouse Click Key", "mouse")]:
            tk.Radiobutton(mode_frame, text=label, variable=self.input_mode, value=val, command=self._on_mode_change, bg="#1b2230", fg="#e6edf3", selectcolor="#238636", indicatoron=False, padx=10, pady=5, font=("Sans", 10, "bold"), bd=0).pack(side="left", padx=4)

        sliders = tk.Frame(self.root, bg="#1b2230", padx=18, pady=10)
        sliders.pack(fill="x", padx=18, pady=(0, 12))
        tk.Label(sliders, text="Target WPM:", bg="#1b2230", fg="#c9d1d9", font=("Sans", 10, "bold")).pack(side="left")
        self.wpm_var = tk.IntVar(value=15)
        self.wpm_label = tk.Label(sliders, text="15 WPM", bg="#1b2230", fg="#3fb950", font=("Monospace", 11, "bold"), width=7)
        self.wpm_label.pack(side="left", padx=(4, 12))
        tk.Scale(sliders, from_=5, to=40, orient="horizontal", variable=self.wpm_var, command=self._on_wpm_slide, showvalue=False, bg="#1b2230", troughcolor="#0d1117", highlightthickness=0, length=130).pack(side="left", padx=(0, 18))

        tk.Label(sliders, text="Tone:", bg="#1b2230", fg="#c9d1d9", font=("Sans", 10, "bold")).pack(side="left")
        self.freq_var = tk.IntVar(value=650)
        self.freq_label = tk.Label(sliders, text="650 Hz", bg="#1b2230", fg="#79c0ff", font=("Monospace", 11, "bold"), width=7)
        self.freq_label.pack(side="left", padx=(4, 12))
        tk.Scale(sliders, from_=400, to=1000, orient="horizontal", variable=self.freq_var, command=self._on_freq_slide, showvalue=False, bg="#1b2230", troughcolor="#0d1117", highlightthickness=0, length=120).pack(side="left", padx=(0, 18))

        tk.Label(sliders, text="Vol:", bg="#1b2230", fg="#c9d1d9", font=("Sans", 10, "bold")).pack(side="left")
        self.vol_var = tk.IntVar(value=60)
        tk.Scale(sliders, from_=0, to=100, orient="horizontal", variable=self.vol_var, command=self._on_vol_slide, showvalue=False, bg="#1b2230", troughcolor="#0d1117", highlightthickness=0, length=100).pack(side="left")

        zone_bar = tk.Frame(self.root, bg="#12161f", padx=18)
        zone_bar.pack(fill="x", pady=(0, 8))
        tk.Label(zone_bar, text="Keying Target:", bg="#12161f", fg="#8b949e", font=("Sans", 10, "bold")).pack(side="left", padx=(0, 8))
        for z_label, z_val in [("Word Practice Zone", "practice"), ("Free-Key Sandbox", "free")]:
            tk.Radiobutton(zone_bar, text=z_label, variable=self.active_zone, value=z_val, command=self._update_zone_highlight, bg="#1b2230", fg="#e6edf3", selectcolor="#1f6feb", indicatoron=False, padx=12, pady=4, font=("Sans", 10, "bold"), bd=0).pack(side="left", padx=4)

        trail_frame = tk.Frame(self.root, bg="#0d1117", padx=16, pady=8, highlightbackground="#30363d", highlightthickness=1)
        trail_frame.pack(fill="x", padx=18, pady=(0, 12))
        tk.Label(trail_frame, text="LIVE KEY TRAIL:", bg="#0d1117", fg="#8b949e", font=("Monospace", 10, "bold")).pack(side="left")
        self.trail_label = tk.Label(trail_frame, text="Ready...", bg="#0d1117", fg="#f0883e", font=("Monospace", 18, "bold"))
        self.trail_label.pack(side="left", padx=14)
        self.key_indicator = tk.Label(trail_frame, text=" KEY UP ", bg="#21262d", fg="#8b949e", font=("Monospace", 10, "bold"), padx=8, pady=3)
        self.key_indicator.pack(side="right")

        self.practice_card = tk.Frame(self.root, bg="#1b2230", padx=20, pady=16, highlightbackground="#1f6feb", highlightthickness=2)
        self.practice_card.pack(fill="both", expand=True, padx=18, pady=(0, 12))
        p_top = tk.Frame(self.practice_card, bg="#1b2230")
        p_top.pack(fill="x")
        tk.Label(p_top, text="WORD PRACTICE", bg="#1b2230", fg="#79c0ff", font=("Sans", 12, "bold")).pack(side="left")
        for p_lbl, p_val in [("Alphabet", "alpha"), ("CW Abbreviations", "abbrev"), ("Common Phrases", "phrases")]:
            tk.Radiobutton(p_top, text=p_lbl, variable=self.pool_mode, value=p_val, command=self._load_next_word, bg="#0d1117", fg="#c9d1d9", selectcolor="#238636", indicatoron=False, padx=10, pady=3, font=("Sans", 9, "bold"), bd=0).pack(side="left", padx=(12, 0))
        self.practice_wpm_label = tk.Label(p_top, text="Active Speed: -- WPM  |  Completed: 0", bg="#1b2230", fg="#3fb950", font=("Monospace", 10, "bold"))
        self.practice_wpm_label.pack(side="right")

        self.meaning_btn = tk.Label(self.practice_card, text="Click here to reveal abbreviation meaning", bg="#0d1117", fg="#8b949e", font=("Sans", 11, "italic"), height=2, cursor="hand2")
        self.meaning_btn.pack(fill="x", pady=(12, 8))
        self.meaning_btn.bind("<Button-1>", lambda e: self._toggle_meaning())

        self.word_container = tk.Frame(self.practice_card, bg="#1b2230")
        self.word_container.pack(pady=10)
        self.char_labels = []

        p_controls = tk.Frame(self.practice_card, bg="#1b2230")
        p_controls.pack(pady=(8, 0))
        self.hint_btn = tk.Button(p_controls, text="Play Half-Speed Hint", command=self._play_half_speed_hint, bg="#21262d", fg="#e6edf3", font=("Sans", 10, "bold"), padx=14, pady=6, bd=0, cursor="hand2")
        self.hint_btn.pack(side="left", padx=6)
        tk.Button(p_controls, text="Skip Word ->", command=self._load_next_word, bg="#21262d", fg="#c9d1d9", font=("Sans", 10, "bold"), padx=14, pady=6, bd=0, cursor="hand2").pack(side="left", padx=6)

        self.free_card = tk.Frame(self.root, bg="#1b2230", padx=20, pady=14, highlightbackground="#30363d", highlightthickness=1)
        self.free_card.pack(fill="x", padx=18, pady=(0, 12))
        f_top = tk.Frame(self.free_card, bg="#1b2230")
        f_top.pack(fill="x")
        tk.Label(f_top, text="FREE-KEY SANDBOX", bg="#1b2230", fg="#79c0ff", font=("Sans", 12, "bold")).pack(side="left")
        self.adaptive_wpm_label = tk.Label(f_top, text="Adaptive Key Speed: 15.0 WPM", bg="#1b2230", fg="#d2a8ff", font=("Monospace", 10, "bold"))
        self.adaptive_wpm_label.pack(side="left", padx=16)
        tk.Button(f_top, text="Clear Text", command=self._clear_free_text, bg="#21262d", fg="#f85149", font=("Sans", 9, "bold"), padx=10, pady=2, bd=0, cursor="hand2").pack(side="right")

        self.free_output = tk.Label(self.free_card, text="(Click here to type Morse freely)", bg="#0d1117", fg="#e6edf3", font=("Monospace", 14, "bold"), anchor="w", justify="left", padx=12, pady=10, wraplength=840)
        self.free_output.pack(fill="x", pady=(8, 0))
        self.free_output.bind("<Button-1>", lambda e: self._select_zone("free"))
        self.practice_card.bind("<Button-1>", lambda e: self._select_zone("practice"))

        self.mouse_pad = tk.Label(self.root, text="STRAIGHT KEY ACTIVE (Hold Spacebar: Short = Dit '.', Long = Dah '-')", bg="#21262d", fg="#c9d1d9", font=("Sans", 11, "bold"), pady=14, cursor="hand2")
        self.mouse_pad.pack(fill="x", padx=18, pady=(0, 16))

    def _bind_events(self):
        self.root.bind("<KeyPress-space>", self._on_space_down)
        self.root.bind("<KeyRelease-space>", self._on_space_up)
        self.root.bind("<KeyPress-j>", self._on_j_down)
        self.root.bind("<KeyPress-J>", self._on_j_down)
        self.mouse_pad.bind("<ButtonPress-1>", self._on_mouse_down)
        self.mouse_pad.bind("<ButtonRelease-1>", self._on_mouse_up)
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _select_zone(self, zone: str):
        self.active_zone.set(zone)
        self._update_zone_highlight()

    def _update_zone_highlight(self):
        if self.active_zone.get() == "practice":
            self.practice_card.config(highlightbackground="#1f6feb", highlightthickness=2)
            self.free_card.config(highlightbackground="#30363d", highlightthickness=1)
        else:
            self.free_card.config(highlightbackground="#1f6feb", highlightthickness=2)
            self.practice_card.config(highlightbackground="#30363d", highlightthickness=1)

    def _on_mode_change(self):
        mode = self.input_mode.get()
        if mode == "straight":
            self.mouse_pad.config(text="STRAIGHT KEY ACTIVE (Hold Spacebar: Short = Dit '.', Long = Dah '-')", bg="#21262d", fg="#c9d1d9")
        elif mode == "paddles":
            self.mouse_pad.config(text="IAMBIC PADDLES ACTIVE (Tap/Hold Space = Dit '.' | Tap/Hold J = Dah '-')", bg="#21262d", fg="#c9d1d9")
        else:
            self.mouse_pad.config(text="CLICK & HOLD HERE WITH MOUSE (Short Click = Dit '.', Hold = Dah '-')", bg="#1f6feb", fg="#ffffff")

    def _on_wpm_slide(self, val):
        wpm = int(val)
        self.wpm_label.config(text=f"{wpm} WPM")
        self.tracker.set_wpm(wpm)
        self.adaptive_wpm_label.config(text=f"Adaptive Key Speed: {self.tracker.current_wpm:.1f} WPM")

    def _on_freq_slide(self, val):
        hz = int(val)
        self.freq_label.config(text=f"{hz} Hz")
        self.sidetone.set_tone(freq=hz)

    def _on_vol_slide(self, val):
        self.sidetone.set_tone(volume=int(val) / 100.0)

    def _on_space_down(self, event):
        mode = self.input_mode.get()
        if mode == "straight":
            self._start_straight_press()
        elif mode == "paddles":
            self._trigger_paddle(".")

    def _on_space_up(self, event):
        if self.input_mode.get() == "straight":
            self._end_straight_press()

    def _on_j_down(self, event):
        if self.input_mode.get() == "paddles":
            self._trigger_paddle("-")

    def _on_mouse_down(self, event):
        if self.input_mode.get() == "mouse":
            self._start_straight_press()

    def _on_mouse_up(self, event):
        if self.input_mode.get() == "mouse":
            self._end_straight_press()

    def _start_straight_press(self):
        if self.key_is_down or self.hint_playing:
            return
        self.key_is_down = True
        self.press_start_time = time.time()
        self._cancel_timers()
        self.sidetone.key_down()
        self.key_indicator.config(text=" KEY DOWN ", bg="#238636", fg="#ffffff")

    def _end_straight_press(self):
        if not self.key_is_down:
            return
        self.key_is_down = False
        duration = time.time() - self.press_start_time
        self.sidetone.key_up()
        self.key_indicator.config(text=" KEY UP ", bg="#21262d", fg="#8b949e")
        is_free = self.active_zone.get() == "free"
        symbol = self.tracker.classify_press(duration, adaptive=is_free, record_active=(not is_free and not self.hint_playing))
        self._register_symbol(symbol)

    def _trigger_paddle(self, symbol: str):
        if self.paddle_active or self.hint_playing:
            return
        self.paddle_active = True
        self._cancel_timers()
        dit_ms = int(self.tracker.dit_sec * 1000)
        dur_ms = dit_ms if symbol == "." else dit_ms * 3
        self.sidetone.key_down()
        self.key_indicator.config(text=f" PADDLE {'DIT' if symbol == '.' else 'DAH'} ", bg="#238636", fg="#ffffff")
        if self.active_zone.get() == "practice" and not self.hint_playing:
            self.tracker.active_dits.append(self.tracker.dit_sec)

        def finish_paddle():
            self.sidetone.key_up()
            self.key_indicator.config(text=" KEY UP ", bg="#21262d", fg="#8b949e")
            self.paddle_active = False
            self._register_symbol(symbol)

        self.root.after(dur_ms, finish_paddle)

    def _register_symbol(self, symbol: str):
        self.current_symbols += symbol
        self.trail_label.config(text=self.current_symbols)
        if self.active_zone.get() == "free":
            self.adaptive_wpm_label.config(text=f"Adaptive Key Speed: {self.tracker.current_wpm:.1f} WPM")
        else:
            pwpm = self.tracker.rolling_practice_wpm
            wpm_txt = f"{pwpm:.1f} WPM" if pwpm > 0 else "-- WPM"
            self.practice_wpm_label.config(text=f"Active Speed: {wpm_txt}  |  Completed: {self.words_completed}")
        self.letter_timer = self.root.after(int(self.tracker.dit_sec * 3200), self._commit_character)

    def _cancel_timers(self):
        if self.letter_timer:
            self.root.after_cancel(self.letter_timer)
            self.letter_timer = None
        if self.word_timer:
            self.root.after_cancel(self.word_timer)
            self.word_timer = None

    def _commit_character(self):
        if not self.current_symbols:
            return
        decoded = decode_sequence(self.current_symbols)
        seq_used = self.current_symbols
        self.current_symbols = ""
        if self.active_zone.get() == "free":
            self.free_text += decoded
            self.free_output.config(text=self.free_text)
            self.trail_label.config(text=f"{seq_used} -> {decoded}")
            self.word_timer = self.root.after(int(self.tracker.dit_sec * 4000), self._commit_free_space)
        else:
            self._evaluate_practice_char(decoded, seq_used)

    def _commit_free_space(self):
        if self.free_text and not self.free_text.endswith(" "):
            self.free_text += " "
            self.free_output.config(text=self.free_text)

    def _clear_free_text(self):
        self.free_text = ""
        self.current_symbols = ""
        self.trail_label.config(text="Cleared")
        self.free_output.config(text="")

    def _load_next_word(self):
        self._cancel_timers()
        self.current_symbols = ""
        self.char_index = 0
        self.meaning_revealed = False
        if self.pool_mode.get() == "alpha":
            word, meaning = random.choice(ALPHABET_CHARS)
            self.current_word = word
            self.current_meaning = meaning
            self.meaning_btn.config(text="Click here to reveal dit/dah pattern", fg="#8b949e", bg="#0d1117", font=("Sans", 11, "italic"))
        elif self.pool_mode.get() == "abbrev":
            word, meaning = random.choice(CW_ABBREVIATIONS)
            self.current_word = word
            self.current_meaning = meaning
            self.meaning_btn.config(text="Click here to reveal abbreviation meaning", fg="#8b949e", bg="#0d1117", font=("Sans", 11, "italic"))
        else:
            self.current_word = random.choice(COMMON_PHRASES)
            self.current_meaning = ""
            self.meaning_btn.config(text="Common Phrase Mode (No abbreviation definition)", fg="#484f58", bg="#0d1117", font=("Sans", 10, "italic"))
        self._render_word_characters()
        self._auto_skip_spaces()
        self.trail_label.config(text="Key the first letter...")

    def _toggle_meaning(self):
        if not self.current_meaning:
            return
        self.meaning_revealed = not self.meaning_revealed
        if self.meaning_revealed:
            self.meaning_btn.config(text=f"Meaning: {self.current_meaning}", fg="#ffa657", bg="#161b22", font=("Sans", 12, "bold"))
        else:
            self.meaning_btn.config(text="Click here to reveal abbreviation meaning", fg="#8b949e", bg="#0d1117", font=("Sans", 11, "italic"))

    def _render_word_characters(self):
        for lbl in self.char_labels:
            lbl.destroy()
        self.char_labels.clear()
        for ch in self.current_word:
            lbl = tk.Label(self.word_container, text=("   " if ch == " " else ch), bg="#1b2230", fg="#6e7681", font=("Monospace", 34, "bold"), padx=4)
            lbl.pack(side="left")
            self.char_labels.append(lbl)
        self._highlight_active_char()

    def _highlight_active_char(self):
        for i, lbl in enumerate(self.char_labels):
            if i < self.char_index:
                lbl.config(fg="#3fb950", bg="#1b2230")
            elif i == self.char_index:
                lbl.config(fg="#ffffff", bg="#263042")
            else:
                lbl.config(fg="#6e7681", bg="#1b2230")

    def _auto_skip_spaces(self):
        while self.char_index < len(self.current_word) and self.current_word[self.char_index] == " ":
            self.char_index += 1
        self._highlight_active_char()

    def _evaluate_practice_char(self, decoded: str, seq_used: str):
        if self.char_index >= len(self.current_word):
            return
        expected = self.current_word[self.char_index]
        if decoded == expected:
            self.trail_label.config(text=f"{seq_used} -> {decoded} [OK]")
            self.char_index += 1
            self._auto_skip_spaces()
            if self.char_index >= len(self.current_word):
                self.words_completed += 1
                pwpm = self.tracker.rolling_practice_wpm
                wpm_txt = f"{pwpm:.1f} WPM" if pwpm > 0 else "-- WPM"
                self.practice_wpm_label.config(text=f"Active Speed: {wpm_txt}  |  Completed: {self.words_completed}")
                self.trail_label.config(text=f"Completed '{self.current_word}'!")
                self.root.after(700, self._load_next_word)
        else:
            expected_morse = CHAR_TO_MORSE.get(expected, "")
            self.trail_label.config(text=f"Got {decoded} ({seq_used}) - Need {expected} ({expected_morse})")
            lbl = self.char_labels[self.char_index]
            lbl.config(fg="#f85149", bg="#3d1e24")
            self.root.after(450, self._highlight_active_char)

    def _play_half_speed_hint(self):
        if self.hint_playing or not self.current_word:
            return
        self.hint_playing = True
        self.hint_btn.config(text="Playing Hint...", state="disabled")
        word_snapshot = self.current_word
        slow_dit = self.tracker.dit_sec * 2.0

        def worker():
            for ch in word_snapshot:
                if ch == " ":
                    time.sleep(slow_dit * 4)
                    continue
                code = CHAR_TO_MORSE.get(ch, "")
                for sym in code:
                    self.sidetone.play_element(slow_dit * 3 if sym == "-" else slow_dit)
                    time.sleep(slow_dit)
                time.sleep(slow_dit * 2)

            def done():
                self.hint_playing = False
                self.hint_btn.config(text="Play Half-Speed Hint", state="normal")

            self.root.after(0, done)

        threading.Thread(target=worker, daemon=True).start()

    def _on_close(self):
        self._cancel_timers()
        self.sidetone.close()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = CWTrainerApp(root)
    root.mainloop()
