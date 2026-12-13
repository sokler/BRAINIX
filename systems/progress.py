"""Penyimpanan dan pembacaan progres pemain secara permanen di data/progress.json."""

from datetime import datetime
import json
import os


class ProgressManager:
    """Mengatur pembacaan dan penyimpanan progres level pemain dalam format JSON."""

    def __init__(self, progress_file):
        self.progress_file = progress_file
        self.data = self.load()

    def _default_data(self):
        return {"highest_unlocked_level": 1, "completed_levels": [], "total_wins": 0, "history": []}

    def load(self):
        """Membaca data progres JSON atau membuat data default jika belum ada/rusak."""
        if not os.path.isfile(self.progress_file):
            data = self._default_data()
            self.save(data)
            return data
        try:
            with open(self.progress_file, "r", encoding="utf-8") as f:
                raw = json.load(f)
            if not isinstance(raw, dict):
                raise ValueError("Format root progress.json harus berupa objek JSON.")
            return self._normalize(raw)
        except (OSError, json.JSONDecodeError, ValueError) as err:
            print(f"[PERINGATAN PROGRES] Gagal membaca {self.progress_file}: {err}")
            print("[PERINGATAN PROGRES] Menggunakan progres awal default tanpa menghapus file lama.")
            return self._default_data()

    def _normalize(self, raw):
        highest = raw.get("highest_unlocked_level", 1)
        highest = min(3, highest) if isinstance(highest, int) and highest >= 1 else 1
        completed = raw.get("completed_levels", [])
        completed = sorted({l for l in completed if isinstance(l, int) and 1 <= l <= 3}) if isinstance(completed, list) else []
        for lvl in completed:
            if lvl < 3:
                highest = max(highest, lvl + 1)
        total_wins = raw.get("total_wins", 0)
        history = raw.get("history", [])
        return {
            "highest_unlocked_level": highest,
            "completed_levels": completed,
            "total_wins": total_wins if isinstance(total_wins, int) and total_wins >= 0 else 0,
            "history": history if isinstance(history, list) else [],
        }

    def save(self, data=None):
        """Menyimpan data progres ke file JSON secara permanen."""
        if data is not None:
            self.data = self._normalize(data)
        os.makedirs(os.path.dirname(self.progress_file), exist_ok=True)
        with open(self.progress_file, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)

    def is_level_unlocked(self, level_number):
        return level_number == 1 or level_number <= self.data["highest_unlocked_level"]

    def is_level_completed(self, level_number):
        return level_number in self.data["completed_levels"]

    # def get_level_status_text(self, level_number):
    #     if self.is_level_completed(level_number):
    #         return "SELESAI"
    #     return "TERBUKA" if self.is_level_unlocked(level_number) else "TERKUNCI"

    def record_result(self, level_number, won, correct_count, wrong_count):
        """Mencatat hasil permainan dan membuka level berikutnya saat menang."""
        if won:
            if level_number not in self.data["completed_levels"]:
                self.data["completed_levels"] = sorted(self.data["completed_levels"] + [level_number])
            self.data["total_wins"] += 1
            if level_number < 3:
                self.data["highest_unlocked_level"] = max(self.data["highest_unlocked_level"], level_number + 1)
        self.data["history"].append({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "level": level_number,
            "status": "VICTORY" if won else "DEFEAT",
            "correct": correct_count,
            "wrong": wrong_count,
        })
        self.save()
