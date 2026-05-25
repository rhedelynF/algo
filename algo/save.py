import json

SAVE_FILE = "saves/save.json"

def save_game(level, score):
    data = {
        "level": level,
        "score": score
    }
    with open(SAVE_FILE, "w") as f:
        json.dump(data, f)

def load_game():
    try:
        with open(SAVE_FILE, "r") as f:
            return json.load(f)
    except:
        return {
            "level": 1,
            "score": 0
        }