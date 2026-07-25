"""Tiny local high-score persistence — a single JSON file, no server."""
import json
import os

import config


def load_high_score(path=config.HIGH_SCORE_FILE):
    if not os.path.exists(path):
        return 0
    try:
        with open(path) as f:
            return json.load(f).get("high_score", 0)
    except (json.JSONDecodeError, OSError):
        return 0


def save_high_score(score, path=config.HIGH_SCORE_FILE):
    with open(path, "w") as f:
        json.dump({"high_score": score}, f)
