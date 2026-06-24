import pygame
import os

class SoundManager:
    def __init__(self):
        pygame.mixer.pre_init(frequency=44100, size=-16, channels=2, buffer=512)
        pygame.mixer.init()

        self.sounds   = {}
        self.sfx_on   = True
        self.music_on = True

        # Load all 4 sounds
        self._load("correct",  "assets/sounds/correct.mp3")
        self._load("wrong",    "assets/sounds/wrong.mp3")
        self._load("gameover", "assets/sounds/gameover.mp3")

        # Set volumes
        self._set_volume("correct",  0.7)
        self._set_volume("wrong",    0.6)
        self._set_volume("gameover", 0.8)

        self.music_file = "assets/sounds/menu_music.mp3"

    def _load(self, name, path):
        if os.path.exists(path):
            try:
                self.sounds[name] = pygame.mixer.Sound(path)
                print(f"✓ Loaded: {path}")
            except Exception as e:
                print(f"✗ Could not load '{name}': {e}")
                self.sounds[name] = None
        else:
            print(f"✗ File not found: {path}")
            self.sounds[name] = None

    def _set_volume(self, name, vol):
        if self.sounds.get(name):
            self.sounds[name].set_volume(vol)

    def play(self, name):
        if self.sfx_on and self.sounds.get(name):
            self.sounds[name].play()

    def play_music(self):
        if self.music_on and os.path.exists(self.music_file):
            try:
                pygame.mixer.music.load(self.music_file)
                pygame.mixer.music.set_volume(0.25)
                pygame.mixer.music.play(-1)
                print("✓ Music started")
            except Exception as e:
                print(f"✗ Music error: {e}")

    def stop_music(self):
        pygame.mixer.music.stop()

    def fadeout_music(self, ms=2000):
        pygame.mixer.music.fadeout(ms)