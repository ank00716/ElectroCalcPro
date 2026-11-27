"""ElectroCalc Pro - persistence: settings (JSON) and calculation history (SQLite)."""
import json
import os
import sqlite3
import time
from pathlib import Path


def app_dir() -> Path:
    base = os.environ.get("APPDATA") or str(Path.home())
    p = Path(base) / "ElectroCalcPro"
    p.mkdir(parents=True, exist_ok=True)
    return p


class Storage:
    DEFAULTS = {"theme": "Dark", "favourites": [], "recent": []}

    def __init__(self, folder: Path | None = None):
        self.dir = folder or app_dir()
        self.settings_file = self.dir / "settings.json"
        self.db = sqlite3.connect(self.dir / "history.db")
        self.db.execute("""CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, key TEXT, name TEXT, inputs TEXT, summary TEXT)""")
        self.db.commit()
        self.settings = dict(self.DEFAULTS)
        try:
            self.settings.update(json.loads(self.settings_file.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            pass

    # ---- settings
    def save(self):
        try:
            self.settings_file.write_text(json.dumps(self.settings, indent=2), encoding="utf-8")
        except OSError:
            pass

    def set(self, key, value):
        self.settings[key] = value
        self.save()

    def is_fav(self, key) -> bool:
        return key in self.settings["favourites"]

    def toggle_fav(self, key) -> bool:
        favs = self.settings["favourites"]
        favs.remove(key) if key in favs else favs.append(key)
        self.save()
        return key in favs

    def push_recent(self, key):
        rec = [k for k in self.settings["recent"] if k != key]
        self.settings["recent"] = ([key] + rec)[:8]
        self.save()

    # ---- history
    def add_history(self, key, name, inputs: dict, summary: str):
        self.db.execute("INSERT INTO history (ts,key,name,inputs,summary) VALUES (?,?,?,?,?)",
                        (time.strftime("%Y-%m-%d %H:%M:%S"), key, name, json.dumps(inputs), summary))
        self.db.commit()

    def history(self, limit=200):
        cur = self.db.execute("SELECT id,ts,key,name,inputs,summary FROM history ORDER BY id DESC LIMIT ?", (limit,))
        return [dict(id=r[0], ts=r[1], key=r[2], name=r[3], inputs=json.loads(r[4]), summary=r[5]) for r in cur]

    def history_count(self) -> int:
        return self.db.execute("SELECT COUNT(*) FROM history").fetchone()[0]

    def clear_history(self):
        self.db.execute("DELETE FROM history")
        self.db.commit()
