"""Logika pertarungan (serangan & evaluasi menang/kalah) pada Quiz Battle."""


class BattleSystem:
    """Mengatur mekanisme serangan dan status menang/kalah dalam pertarungan."""

    def __init__(self, dino, boss, total_questions):
        self.dino = dino
        self.boss = boss
        self.total_questions = total_questions
        self.last_action_text = ""

    def resolve_turn(self, is_correct, timed_out=False):
        """Memproses satu giliran serangan setelah pemain menjawab atau waktu habis."""
        if is_correct:
            damage = self.dino.attack(self.boss)
            self.last_action_text = f"BENAR! {self.dino.name} menyerang {self.boss.name} (-{damage} HP)"
            return {"attacker": "dino", "damage": damage, "message": self.last_action_text}

        damage = self.boss.attack(self.dino)
        prefix = "WAKTU HABIS!" if timed_out else "SALAH!"
        self.last_action_text = f"{prefix} {self.boss.name} menyerang {self.dino.name} (-{damage} HP)"
        return {"attacker": "boss", "damage": damage, "message": self.last_action_text}

    def check_outcome(self, answered_count):
        """Mengembalikan (status, alasan) saat battle berakhir, atau (None, '') jika lanjut."""
        if not self.dino.is_alive():
            return ("DEFEAT", f"HP {self.dino.name} telah habis")
        if not self.boss.is_alive():
            return ("VICTORY", f"{self.boss.name} berhasil dikalahkan")
        if answered_count >= self.total_questions:
            return ("DEFEAT", f"Semua soal selesai, tetapi {self.boss.name} masih memiliki {self.boss.hp} HP.")
        return (None, "")
