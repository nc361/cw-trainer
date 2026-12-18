import math
import struct
import time
import pygame


class Sidetone:
    """Generates smooth, click-free CW sidetones using pygame.mixer."""

    def __init__(self, freq: int = 650, volume: float = 0.6, sample_rate: int = 44100):
        self.freq = freq
        self.volume = volume
        self.sample_rate = sample_rate
        self.channel = None
        self.tone = None

        pygame.mixer.pre_init(frequency=sample_rate, size=-16, channels=1, buffer=256)
        pygame.mixer.init()
        self._build_tone()

    def _build_tone(self):
        """Build a 1-second loopable sine wave with a smooth 5ms start ramp."""
        duration = 1.0
        num_samples = int(self.sample_rate * duration)
        ramp_samples = int(self.sample_rate * 0.005)  # 5ms anti-click envelope
        max_amp = int(32767 * max(0.0, min(1.0, self.volume)))

        buf = bytearray()
        for i in range(num_samples):
            env = (i / ramp_samples) if i < ramp_samples else 1.0
            val = int(max_amp * env * math.sin(2.0 * math.pi * self.freq * i / self.sample_rate))
            buf.extend(struct.pack("<h", val))

        self.tone = pygame.mixer.Sound(buffer=bytes(buf))

    def set_tone(self, freq: int = None, volume: float = None):
        """Update pitch (Hz) or volume (0.0 - 1.0)."""
        if freq is not None:
            self.freq = max(300, min(1200, int(freq)))
        if volume is not None:
            self.volume = max(0.0, min(1.0, float(volume)))
        self._build_tone()

    def key_down(self):
        """Start playing the continuous sidetone."""
        if self.channel is None or not self.channel.get_busy():
            self.channel = self.tone.play(loops=-1)

    def key_up(self):
        """Fade out over 8ms to prevent speaker pop."""
        if self.channel is not None and self.channel.get_busy():
            self.channel.fadeout(8)

    def play_element(self, duration_sec: float):
        """Play a single dit or dah for an exact duration."""
        self.key_down()
        time.sleep(duration_sec)
        self.key_up()

    def close(self):
        pygame.mixer.quit()


if __name__ == "__main__":
    s = Sidetone(freq=650, volume=0.6)
    dit = 0.08  # ~15 WPM
    dah = dit * 3
    # Play 'C' (-.-.) and 'Q' (--.-)
    for ch in ["-.-.", "--.-"]:
        for sym in ch:
            s.play_element(dah if sym == "-" else dit)
            time.sleep(dit)
        time.sleep(dit * 2)
    time.sleep(0.1)
    s.close()
    print("Audio test complete!")
