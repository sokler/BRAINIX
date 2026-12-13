"""Halaman hasil permainan setelah pertarungan selesai (VICTORY atau DEFEAT)."""

import pygame
import settings
from screens import draw_panel, draw_wrapped_text, make_button


class ResultScreen:
    """Mengelola tampilan hasil VICTORY / DEFEAT dan navigasi setelah battle."""

    def __init__(self, screen, assets, result_data):
        self.screen = screen
        self.result_data = result_data
        self.bg_image = assets.get_image("result_bg", settings.IMAGE_SIZES["result_bg"])
        self.title_font = pygame.font.SysFont("arial", 58, bold=True)
        self.info_font = pygame.font.SysFont("arial", 24, bold=True)
        self.reason_font = pygame.font.SysFont("arial", 21)
        self.btn_font = pygame.font.SysFont("arial", 22, bold=True)

        assets.play_sound("sound_victory" if result_data["won"] else "sound_defeat")

        cx, y_btn = settings.SCREEN_WIDTH // 2, 585
        primary_key = "continue_button" if result_data["won"] else "retry_button"
        self.primary_button = make_button(assets, primary_key, (cx - 270, y_btn), self.btn_font, text=" ")
        self.discussion_button = make_button(assets, "discussion_button", (cx, y_btn), self.btn_font, text=" ")
        self.menu_button = make_button(assets, "menu_button", (cx + 270, y_btn), self.btn_font, text=" ")

    def handle_event(self, event):
        lvl = self.result_data["level_number"]
        if self.primary_button.is_clicked(event):
            if self.result_data["won"]:
                return ("start_game", lvl + 1) if lvl < 3 else ("discussion", None)
            return ("start_game", lvl)
        if self.discussion_button.is_clicked(event):
            return ("discussion", None)
        if self.menu_button.is_clicked(event):
            return ("menu", None)
        return None

    def draw(self):
        mouse_pos = pygame.mouse.get_pos()
        self.screen.blit(self.bg_image, (0, 0))

        won = self.result_data["won"]
        panel_rect = pygame.Rect(settings.SCREEN_WIDTH // 2 - 390, 90, 780, 420)
        border_color = settings.COLORS["green"] if won else settings.COLORS["red"]
        draw_panel(self.screen, panel_rect, alpha=220, border_color=border_color, border_width=3)

        title_surf = self.title_font.render("VICTORY" if won else "DEFEAT", True, border_color)
        self.screen.blit(title_surf, title_surf.get_rect(center=(panel_rect.centerx, 155)))

        lvl, diff = self.result_data["level_number"], self.result_data["difficulty"]
        status_line = f"Level {lvl} ({diff}) {'Berhasil Diselesaikan!' if won else 'Gagal Diselesaikan'}"
        lines = [
            (status_line, settings.COLORS["white"]),
            (f"Lawan: {self.result_data['boss_name']}  (Sisa HP Boss: {self.result_data['boss_hp_remaining']})", settings.COLORS["light_gray"]),
            (f"Jawaban Benar: {self.result_data['correct_count']}", settings.COLORS["green"]),
            (f"Jawaban Salah: {self.result_data['wrong_count']}", settings.COLORS["red"]),
        ]
        for idx, (text, color) in enumerate(lines):
            surf = self.info_font.render(text, True, color)
            self.screen.blit(surf, surf.get_rect(center=(panel_rect.centerx, 225 + idx * 45)))

        reason_rect = pygame.Rect(panel_rect.left + 45, 412, panel_rect.width - 90, 75)
        draw_wrapped_text(self.screen, self.result_data["reason"], self.reason_font, settings.COLORS["yellow"], reason_rect, center_x=True)

        self.primary_button.draw(self.screen, mouse_pos)
        self.discussion_button.draw(self.screen, mouse_pos)
        self.menu_button.draw(self.screen, mouse_pos)
