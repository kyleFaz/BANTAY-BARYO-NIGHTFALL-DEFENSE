import math
import random
import pygame


class Audio:
    def __init__(self, save):
        self.save = save
        self.ready = False
        try:
            pygame.mixer.init()
            self.ready = True
        except pygame.error:
            return

    def tone(self, frequency, duration=0.08, volume=0.15):
        self._play_tones(((frequency, 1.0),), duration, volume)

    def defender_attack(self, defender):
        sounds = {
            "archer": (((740, 1.0),), 0.045, 0.025),
            "garlic": (((392, 0.65), (523, 0.35)), 0.10, 0.024),
            "parol": (((659, 0.7), (988, 0.3)), 0.12, 0.022),
            "bell": (((440, 0.7), (660, 0.3)), 0.14, 0.025),
            "cracker": (((220, 0.8), (330, 0.2)), 0.065, 0.03),
            "shaman": (((587, 0.5), (784, 0.3), (1175, 0.2)), 0.11, 0.022),
        }
        tones, duration, volume = sounds[defender]
        self._play_tones(tones, duration, volume)

    def _play_tones(self, tones, duration, volume):
        if not self.ready or self.save.data["mute"]:
            return
        try:
            sample_rate = 44100
            count = int(sample_rate * duration)
            samples = bytearray(count * 2)
            scale = volume * self.save.data["effects"]
            attack_samples = max(1, int(sample_rate * 0.006))
            release_samples = max(1, int(sample_rate * 0.025))
            for i in range(count):
                envelope = min(1.0, i / attack_samples, (count - i) / release_samples)
                wave = sum(
                    weight * math.sin(2 * math.pi * frequency * i / sample_rate)
                    for frequency, weight in tones
                )
                value = int(32767 * scale * envelope * wave)
                samples[i * 2:i * 2 + 2] = value.to_bytes(2, "little", signed=True)
            sound = pygame.mixer.Sound(buffer=bytes(samples))
            sound.play()
        except (pygame.error, ValueError, OverflowError):
            pass

    def shoot(self):
        self.defender_attack("archer")

    def hit(self):
        self.tone(random.choice((90, 110, 130)), 0.06, 0.10)

