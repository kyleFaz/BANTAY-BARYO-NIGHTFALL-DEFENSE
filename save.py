import json
import os

SAVE_PATH = os.path.join(os.path.expanduser("~"), ".bantay_baryo_save.json")


class SaveData:
    def __init__(self):
        self.data = {
            "barya": 150,
            "owned": ["archer"],
            "stars": {},
            "unlocked": 1,
            "volume": 0.7,
            "effects": 0.8,
            "mute": False,
            "fullscreen": False,
        }
        self.load()

    def load(self):
        try:
            with open(SAVE_PATH, "r", encoding="utf-8") as handle:
                stored = json.load(handle)
            self.data.update(stored)
        except (OSError, json.JSONDecodeError):
            pass

    def save(self):
        try:
            with open(SAVE_PATH, "w", encoding="utf-8") as handle:
                json.dump(self.data, handle, indent=2)
        except OSError:
            pass

    def reset(self):
        self.data = {
            "barya": 150,
            "owned": ["archer"],
            "stars": {},
            "unlocked": 1,
            "volume": 0.7,
            "effects": 0.8,
            "mute": False,
            "fullscreen": False,
        }
        self.save()

