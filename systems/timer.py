"""Timer hitung mundur (countdown) untuk setiap pertanyaan."""

import math


class QuestionTimer:
    """Mengatur waktu hitung mundur per soal dan mendeteksi waktu habis."""

    def __init__(self, duration_seconds):
        self.duration_seconds = float(duration_seconds)
        self.remaining_seconds = float(duration_seconds)
        self.active = True

    def reset(self, duration_seconds=None):
        """Mengulang timer ke durasi penuh setiap soal baru."""
        if duration_seconds is not None:
            self.duration_seconds = float(duration_seconds)
        self.remaining_seconds = self.duration_seconds
        self.active = True

    def stop(self):
        """Menghentikan timer sementara."""
        self.active = False

    def update(self, dt_seconds):
        """Mengurangi sisa waktu berdasarkan dt (detik)."""
        if self.active:
            self.remaining_seconds = max(0.0, self.remaining_seconds - max(0.0, dt_seconds))

    def is_expired(self):
        """Mengembalikan True jika waktu habis."""
        return self.remaining_seconds <= 0.0

    def get_remaining_int(self):
        """Mengembalikan sisa waktu dalam detik (dibulatkan ke atas)."""
        return max(0, math.ceil(self.remaining_seconds))
