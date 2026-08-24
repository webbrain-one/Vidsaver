import json
import os
import threading

THEME_MODES = ("system", "light", "dark")


class AppSettings:
    def __init__(self, theme_mode: str = "system", auto_paste: bool = True):
        self.theme_mode = theme_mode if theme_mode in THEME_MODES else "system"
        self.auto_paste = bool(auto_paste)

    def to_dict(self) -> dict:
        return {"theme_mode": self.theme_mode, "auto_paste": self.auto_paste}


class SettingsRepository:
    """JSON persistence for user settings in the app data directory."""

    def __init__(self, path: str):
        self.path = path
        self._lock = threading.Lock()

    def load(self) -> AppSettings:
        with self._lock:
            raw = self._read_raw()
        return AppSettings(
            theme_mode=str(raw.get("theme_mode") or "system"),
            auto_paste=bool(raw.get("auto_paste", True)),
        )

    def save(self, settings: AppSettings) -> None:
        directory = os.path.dirname(self.path)
        if directory:
            os.makedirs(directory, exist_ok=True)
        with self._lock:
            tmp_path = f"{self.path}.tmp"
            with open(tmp_path, "w", encoding="utf-8") as f:
                json.dump(settings.to_dict(), f, ensure_ascii=False, indent=2)
            os.replace(tmp_path, self.path)

    def _read_raw(self) -> dict:
        if not os.path.exists(self.path):
            return {}
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except (json.JSONDecodeError, OSError):
            return {}
