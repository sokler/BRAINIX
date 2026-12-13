"""Konfigurasi utama game BRAINIX dan AssetManager untuk membaca aset."""

import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

QUESTIONS_FILE = os.path.join(DATA_DIR, "questions.json")
LEVELS_FILE = os.path.join(DATA_DIR, "levels.json")
PROGRESS_FILE = os.path.join(DATA_DIR, "progress.json")

GAME_TITLE = "BRAINIX - Educational Quiz Battle"
SCREEN_WIDTH, SCREEN_HEIGHT, FPS = 1280, 720, 60

DINO_NAME = "Kesatria"

# Ubah SHOW_BUTTON_TEXT ke False jika PNG tombol Anda sudah memiliki tulisan sendiri
SHOW_BUTTON_TEXT = True
SHOW_LEVEL_STATUS_TEXT = True

# Pengaturan pengacakan soal & pilihan jawaban
SHUFFLE_QUESTIONS = True
SHUFFLE_OPTIONS = True

COLORS = {
    "white": (255, 255, 255),
    "black": (15, 18, 28),
    "gray": (150, 158, 175),
    "light_gray": (215, 220, 232),
    "dark_panel": (22, 28, 48),
    "panel_border": (90, 140, 220),
    "green": (46, 204, 113),
    "dark_green": (27, 130, 72),
    "red": (231, 76, 60),
    "dark_red": (150, 42, 32),
    "yellow": (241, 196, 15),
    "orange": (230, 126, 34),
    "blue": (52, 152, 219),
    "dark_blue": (32, 95, 150),
    "locked": (95, 100, 115),
}

_ASSET_SPECS = {
    "logo": ("logo", "brainix_logo.png"),
    "menu_bg": ("background", "menu_bg.png"),
    "game_bg": ("background", "game_bg.png"),
    "result_bg": ("background", "result_bg.png"),
    "dino": ("characters", "dino.png"),
    "boss_level_1": ("characters", "boss_level_1.png"),
    "boss_level_2": ("characters", "boss_level_2.png"),
    "boss_level_3": ("characters", "boss_level_3.png"),
    "start_button": ("buttons", "start_button.png"),
    "quit_button": ("buttons", "quit_button.png"),
    "level_1_button": ("buttons", "level_1_button.png"),
    "level_2_button": ("buttons", "level_2_button.png"),
    "level_3_button": ("buttons", "level_3_button.png"),
    "continue_button": ("buttons", "continue_button.png"),
    "retry_button": ("buttons", "retry_button.png"),
    "discussion_button": ("buttons", "discussion_button.png"),
    "menu_button": ("buttons", "menu_button.png"),
    "prev_button": ("buttons", "prev_button.png"),
    "next_button": ("buttons", "next_button.png"),
    "result_button": ("buttons", "result_button.png"),
    "sound_attack": ("sounds", "attack.wav"),
    "sound_victory": ("sounds", "victory.wav"),
    "sound_defeat": ("sounds", "defeat.wav"),
}

ASSET_PATHS = {k: os.path.join(ASSETS_DIR, folder, fn) for k, (folder, fn) in _ASSET_SPECS.items()}
REQUIRED_VISUAL_ASSETS = [k for k in ASSET_PATHS if not k.startswith("sound_")]
SOUND_ASSETS = [k for k in ASSET_PATHS if k.startswith("sound_")]

IMAGE_SIZES = {
    "logo": (460, 240),
    "menu_bg": (SCREEN_WIDTH, SCREEN_HEIGHT),
    "game_bg": (SCREEN_WIDTH, SCREEN_HEIGHT),
    "result_bg": (SCREEN_WIDTH, SCREEN_HEIGHT),
    "dino": (220, 220),
    "boss_level_1": (210, 210),
    "boss_level_2": (300, 300),
    "boss_level_3": (350, 350),
    "start_button": (300, 104),
    "quit_button": (220, 64),
    "level_1_button": (240, 86),
    "level_2_button": (240, 86),
    "level_3_button": (240, 86),
    "continue_button": (230, 62),
    "retry_button": (230, 62),
    "discussion_button": (230, 62),
    "menu_button": (230, 62),
    "prev_button": (210, 56),
    "next_button": (210, 56),
    "result_button": (210, 56),
}


class AssetLoadError(Exception):
    """Exception ketika file aset visual wajib tidak ditemukan atau rusak."""

    def __init__(self, missing_files):
        self.missing_files = missing_files
        daftar = "\n".join(f"  - {item}" for item in missing_files)
        super().__init__(
            "Aset visual berikut belum tersedia atau gagal dimuat.\n"
            "Silakan masukkan file gambar Anda ke folder assets/ sesuai nama berikut:\n"
            f"{daftar}"
        )


class AssetManager:
    """Membaca aset gambar dan suara dari folder assets/ tanpa membuat pengganti."""

    def __init__(self):
        self.images, self.sounds, self.missing_sounds = {}, {}, []
        self.sound_enabled = False

    def load_all(self):
        """Memuat semua aset visual wajib dan suara."""
        import pygame

        missing = []
        for key in REQUIRED_VISUAL_ASSETS:
            path = ASSET_PATHS[key]
            rel_path = os.path.relpath(path, BASE_DIR).replace("\\", "/")
            if not os.path.isfile(path):
                missing.append(rel_path)
                continue
            try:
                surf = pygame.image.load(path)
                if pygame.display.get_surface() is not None:
                    surf = surf.convert_alpha()
                if key in IMAGE_SIZES:
                    surf = pygame.transform.smoothscale(surf, IMAGE_SIZES[key])
                self.images[key] = surf
            except pygame.error as err:
                missing.append(f"{rel_path} (gagal dibaca: {err})")

        if missing:
            raise AssetLoadError(missing)
        self._load_sounds(pygame)

    def _load_sounds(self, pygame):
        """Memuat efek suara (.wav) secara aman jika mixer tersedia."""
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self.sound_enabled = True
        except pygame.error:
            self.sound_enabled = False
            print("[PERINGATAN] Sistem audio tidak tersedia. Game berjalan tanpa suara.")
            return

        self.missing_sounds = []
        for key in SOUND_ASSETS:
            path = ASSET_PATHS[key]
            rel_path = os.path.relpath(path, BASE_DIR).replace("\\", "/")
            if not os.path.isfile(path):
                self.missing_sounds.append(rel_path)
                continue
            try:
                self.sounds[key] = pygame.mixer.Sound(path)
            except pygame.error as err:
                self.missing_sounds.append(f"{rel_path} (gagal dibaca: {err})")

        if self.missing_sounds:
            print("[INFO ASET SUARA] File suara berikut belum tersedia (opsional):")
            for file_path in self.missing_sounds:
                print(f"  - {file_path}")

    def get_image(self, key, size=None):
        """Mengambil gambar yang sudah dimuat berdasarkan kunci aset."""
        import pygame

        if key not in self.images:
            rel_path = os.path.relpath(ASSET_PATHS.get(key, key), BASE_DIR).replace("\\", "/")
            raise AssetLoadError([rel_path])
        img = self.images[key]
        return pygame.transform.smoothscale(img, size) if size and img.get_size() != size else img

    def play_sound(self, key):
        """Memutar efek suara jika file suara tersedia dan mixer aktif."""
        if self.sound_enabled and key in self.sounds:
            self.sounds[key].play()
