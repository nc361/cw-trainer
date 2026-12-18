from collections import deque

CHAR_TO_MORSE = {
    "A": ".-",    "B": "-...",  "C": "-.-.",  "D": "-..",   "E": ".",
    "F": "..-.",  "G": "--.",   "H": "....",  "I": "..",    "J": ".---",
    "K": "-.-",   "L": ".-..",  "M": "--",    "N": "-.",    "O": "---",
    "P": ".--.",  "Q": "--.-",  "R": ".-.",   "S": "...",   "T": "-",
    "U": "..-",   "V": "...-",  "W": ".--",   "X": "-..-",  "Y": "-.--",
    "Z": "--..",
    "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-",
    "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.",
    "?": "..--..", "/": "-..-.", ".": ".-.-.-", ",": "--..--", "=": "-...-",
}

MORSE_TO_CHAR = {v: k for k, v in CHAR_TO_MORSE.items()}

CW_ABBREVIATIONS = [
    ("CQ", "Calling any station"),
    ("DE", "From / This is"),
    ("K", "Over / Go ahead (any station)"),
    ("KN", "Over to named station only"),
    ("AR", "End of message"),
    ("SK", "End of contact / Clear"),
    ("73", "Best regards"),
    ("88", "Love and kisses"),
    ("TU", "Thank you"),
    ("TNX", "Thanks"),
    ("FB", "Fine business / Great"),
    ("OM", "Old man (friendly operator)"),
    ("YL", "Young lady (female operator)"),
    ("RST", "Readability, Strength, Tone"),
    ("QTH", "What is your location? / My location is"),
    ("QSL", "Do you acknowledge? / I acknowledge"),
    ("QRZ", "Who is calling me?"),
    ("QRM", "Man-made interference"),
    ("QRN", "Natural static / noise"),
    ("QSB", "Your signal is fading"),
    ("QSY", "Change frequency"),
    ("QRP", "Low power operation"),
    ("QRO", "Increase transmitter power"),
    ("ANT", "Antenna"),
    ("RIG", "Radio transceiver / setup"),
    ("WX", "Weather"),
    ("HW?", "How copy?"),
    ("AGN?", "Again? / Please repeat"),
    ("UR", "Your / You are"),
    ("ES", "And"),
]

COMMON_PHRASES = [
    "THE", "AND", "FOR", "YOU", "ARE", "WITH", "THIS", "HAVE", "FROM",
    "GOOD", "COPY", "HERE", "NAME", "CALL", "SIGNAL", "CLEAR", "RADIO",
    "TEST", "OVER", "THANKS", "HELLO", "YES", "NO", "OK", "WHAT?",
    "HOW?", "WHERE?", "READY?", "SOLID COPY", "GOOD SIGNAL", "THANK YOU",
    "MY NAME IS", "MY QTH IS", "HOW COPY?", "CALL AGAIN?", "SEE YOU",
]


def text_to_morse(text: str) -> str:
    """Convert plain text into space-separated Morse sequences."""
    words = text.upper().strip().split()
    encoded_words = []
    for word in words:
        letters = [CHAR_TO_MORSE[ch] for ch in word if ch in CHAR_TO_MORSE]
        if letters:
            encoded_words.append(" ".join(letters))
    return "   ".join(encoded_words)


def decode_sequence(seq: str) -> str:
    """Decode a single dit/dah sequence like '.-' into 'A' (or '?' if unknown)."""
    return MORSE_TO_CHAR.get(seq.strip(), "?")


class TimingTracker:
    """Tracks adaptive dit timing for Free-Key mode and active-only WPM for practice."""

    def __init__(self, initial_wpm: float = 15.0):
        self.dit_sec = 1.2 / initial_wpm
        self.recent_dits = deque(maxlen=16)
        self.active_dits = deque(maxlen=40)

    @property
    def current_wpm(self) -> float:
        return round(1.2 / max(0.025, self.dit_sec), 1)

    @property
    def rolling_practice_wpm(self) -> float:
        if not self.active_dits:
            return 0.0
        avg_dit = sum(self.active_dits) / len(self.active_dits)
        return round(1.2 / max(0.025, avg_dit), 1)

    def set_wpm(self, wpm: float):
        wpm = max(5.0, min(45.0, float(wpm)))
        self.dit_sec = 1.2 / wpm
        self.recent_dits.clear()

    def classify_press(self, duration_sec: float, adaptive: bool = True, record_active: bool = False) -> str:
        """Classify a key-down duration as '.' or '-' and optionally update WPM."""
        threshold = self.dit_sec * 2.0
        if duration_sec < threshold:
            symbol = "."
            inferred_dit = max(0.025, min(0.30, duration_sec))
        else:
            symbol = "-"
            inferred_dit = max(0.025, min(0.30, duration_sec / 3.0))

        if adaptive:
            self.recent_dits.append(inferred_dit)
            avg = sum(self.recent_dits) / len(self.recent_dits)
            self.dit_sec = (self.dit_sec * 0.6) + (avg * 0.4)

        if record_active:
            self.active_dits.append(inferred_dit)

        return symbol


if __name__ == "__main__":
    t = TimingTracker(15.0)
    print("73 in Morse:", text_to_morse("73"))
    print("HW? in Morse:", text_to_morse("HW?"))
    print("Decoded -.-.:", decode_sequence("-.-."))
    print("Initial WPM:", t.current_wpm)

ALPHABET_CHARS = [
    (ch, f"Morse code: {code}")
    for ch, code in CHAR_TO_MORSE.items()
    if ch.isalnum() or ch in ("?", "/")
]
