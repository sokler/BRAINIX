"""Pemilihan Level 1, 2, 3 dan pembacaan konfigurasi data/levels.json."""

import json
import os
import pygame
import settings
from screens import draw_panel, make_button


class LevelDataError(Exception):
    """Exception ketika file levels.json tidak ditemukan atau tidak valid."""


def load_levels_config(levels_file=None):
    """Membaca dan memvalidasi konfigurasi semua level dari data/levels.json."""
    path = levels_file or settings.LEVELS_FILE
    if not os.path.isfile(path):
        raise LevelDataError(f"File konfigurasi level tidak ditemukan: {path}")
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as err:
        raise LevelDataError(f"Format JSON pada {path} tidak valid: {err}") from err
    except OSError as err:
        raise LevelDataError(f"Gagal membaca file {path}: {err}") from err

    if not isinstance(data, dict):
        raise LevelDataError("Isi levels.json harus berupa objek JSON dengan kunci level_1, level_2, level_3.")

    required = (
        "level_number", "difficulty", "question_count", "time_per_question",
        "dino_hp", "dino_damage", "boss_name", "boss_hp", "boss_damage",
    )
    for key in ("level_1", "level_2", "level_3"):
        cfg = data.get(key)
        if not isinstance(cfg, dict):
            raise LevelDataError(f"Konfigurasi '{key}' tidak ditemukan di levels.json.")
        for field in required:
            if field not in cfg:
                raise LevelDataError(f"Field '{field}' belum ada pada '{key}' di levels.json.")
    return data


class LevelSelectScreen:
    """Komponen pemilihan Level 1, 2, 3 beserta status TERBUKA/SELESAI/TERKUNCI."""

    def __init__(self, screen, assets, progress_manager, levels_config):
        self.screen = screen
        self.assets = assets
        self.progress = progress_manager
        self.levels_config = levels_config
        self.selected_level = min(self.progress.data["highest_unlocked_level"], 3)
        self.notice_message = ""
        self.title_font = pygame.font.SysFont("arial", 24, bold=True)
        self.sub_font = pygame.font.SysFont("arial", 16, bold=True)
        self.info_font = pygame.font.SysFont("arial", 19)
        self.level_buttons = {}
        self.refresh_buttons()

    def refresh_buttons(self):
        """Memperbarui tombol Level 1, 2, dan 3 sesuai progres terbaru."""
        cx, cy = settings.SCREEN_WIDTH // 2, 435
        positions = {1: (cx - 280, cy), 2: (cx, cy), 3: (cx + 280, cy)}
        self.level_buttons = {
            lvl: make_button(
                self.assets,
                f"level_{lvl}_button",
                positions[lvl],
                self.title_font,
                text=" ",
                text_color=settings.COLORS["white"],
                enabled=self.progress.is_level_unlocked(lvl),
                selected=(lvl == self.selected_level),
                # subtext=self.progress.get_level_status_text(lvl),
                subtext_font=self.sub_font,
            )
            for lvl in (1, 2, 3)
        }

    def handle_event(self, event):
        """Menangani klik mouse pada pilihan Level 1, 2, dan 3."""
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return None
        for lvl, btn in self.level_buttons.items():
            if btn.rect.collidepoint(event.pos):
                if self.progress.is_level_unlocked(lvl):
                    self.selected_level = lvl
                    self.notice_message = ""
                    self.refresh_buttons()
                    return lvl
                self.notice_message = f"Level {lvl} masih terkunci! Selesaikan Level {lvl - 1} terlebih dahulu."
                return None
        return None

    def draw(self, mouse_pos):
        """Menggambar tombol level dan panel ringkasan level yang sedang dipilih."""
        for btn in self.level_buttons.values():
            btn.draw(self.screen, mouse_pos)

        cfg = self.levels_config[f"level_{self.selected_level}"]
        info_rect = pygame.Rect(settings.SCREEN_WIDTH // 2 - 410, 495, 820, 96)
        draw_panel(self.screen, info_rect, alpha=205)

        line1 = f"Level {cfg['level_number']} ({cfg['difficulty']})  |  Boss: {cfg['boss_name']} (HP {cfg['boss_hp']}, DMG {cfg['boss_damage']})"
        line2 = f"Jumlah Soal: {cfg['question_count']}  |  Waktu/Soal: {cfg['time_per_question']} detik  |  Total Menang: {self.progress.data['total_wins']}"
        for line, color, dy in ((line1, settings.COLORS["white"], 28), (line2, settings.COLORS["light_gray"], 60)):
            surf = self.info_font.render(line, True, color)
            self.screen.blit(surf, surf.get_rect(center=(info_rect.centerx, info_rect.top + dy)))

        if self.notice_message:
            warn_surf = self.info_font.render(self.notice_message, True, settings.COLORS["yellow"])
            self.screen.blit(warn_surf, warn_surf.get_rect(center=(settings.SCREEN_WIDTH // 2, 608)))
