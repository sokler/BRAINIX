"""Halaman PEMBAHASAN SOAL untuk seluruh soal yang telah dikerjakan pemain."""

import pygame
import settings
from screens import draw_panel, draw_wrapped_text, make_button


class DiscussionScreen:
    """Mengelola tampilan pembahasan soal secara berhalaman."""

    def __init__(self, screen, assets, result_data):
        self.screen = screen
        self.result_data = result_data
        self.history = result_data.get("history", [])
        self.current_index = 0

        self.bg_image = assets.get_image("result_bg", settings.IMAGE_SIZES["result_bg"])
        self.title_font = pygame.font.SysFont("arial", 34, bold=True)
        self.question_font = pygame.font.SysFont("arial", 23, bold=True)
        self.detail_font = pygame.font.SysFont("arial", 21, bold=True)
        self.explain_font = pygame.font.SysFont("arial", 20)
        self.btn_font = pygame.font.SysFont("arial", 20, bold=True)

        y_btn = 648
        self.prev_button = make_button(assets, "prev_button", (200, y_btn), self.btn_font, text=" ")
        self.next_button = make_button(assets, "next_button", (450, y_btn), self.btn_font, text=" ")
        self.back_result_button = make_button(assets, "result_button", (830, y_btn), self.btn_font, text=" ")
        self.menu_button = make_button(assets, "menu_button", (1070, y_btn), self.btn_font, text=" ", size=(190, 56))
        self._update_nav_buttons()

    def _update_nav_buttons(self):
        self.prev_button.enabled = self.current_index > 0
        self.next_button.enabled = self.current_index < max(0, len(self.history) - 1)

    def _shift_page(self, delta):
        target = self.current_index + delta
        if 0 <= target < len(self.history):
            self.current_index = target
            self._update_nav_buttons()

    def handle_event(self, event):
        if self.prev_button.is_clicked(event):
            self._shift_page(-1)
        elif self.next_button.is_clicked(event):
            self._shift_page(1)
        elif self.back_result_button.is_clicked(event):
            return ("back_result", None)
        elif self.menu_button.is_clicked(event):
            return ("menu", None)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                self._shift_page(-1)
            elif event.key == pygame.K_RIGHT:
                self._shift_page(1)
        return None

    def draw(self):
        mouse_pos = pygame.mouse.get_pos()
        self.screen.blit(self.bg_image, (0, 0))

        total = len(self.history)
        header_text = f"PEMBAHASAN SOAL ({self.current_index + 1}/{total})" if total > 0 else "PEMBAHASAN SOAL"
        header_surf = self.title_font.render(header_text, True, settings.COLORS["white"])
        self.screen.blit(header_surf, header_surf.get_rect(center=(settings.SCREEN_WIDTH // 2, 46)))

        card = pygame.Rect(90, 86, settings.SCREEN_WIDTH - 180, 505)
        draw_panel(self.screen, card, alpha=225)

        if total == 0:
            empty = self.question_font.render("Belum ada soal yang dikerjakan pada sesi ini.", True, settings.COLORS["light_gray"])
            self.screen.blit(empty, empty.get_rect(center=card.center))
        else:
            item = self.history[self.current_index]
            is_correct = item["is_correct"]
            status_color = settings.COLORS["green"] if is_correct else settings.COLORS["red"]

            self.screen.blit(
                self.detail_font.render("STATUS: BENAR" if is_correct else "STATUS: SALAH", True, status_color),
                (card.left + 32, card.top + 24),
            )
            next_y = draw_wrapped_text(
                self.screen, f"Soal {item['number']}: {item['question']}", self.question_font,
                settings.COLORS["white"], pygame.Rect(card.left + 32, card.top + 64, card.width - 64, 145), line_spacing=6,
            )
            info_y = max(next_y + 18, card.top + 215)
            info_y = draw_wrapped_text(
                self.screen, f"Jawaban Kamu  : {item['selected_answer']}", self.detail_font,
                status_color, pygame.Rect(card.left + 32, info_y, card.width - 64, 48),
            )
            info_y = draw_wrapped_text(
                self.screen, f"Jawaban Benar : {item['correct_answer']}", self.detail_font,
                settings.COLORS["green"], pygame.Rect(card.left + 32, info_y + 8, card.width - 64, 48),
            )
            draw_wrapped_text(
                self.screen, f"Pembahasan: {item['explanation']}", self.explain_font,
                settings.COLORS["light_gray"],
                pygame.Rect(card.left + 32, info_y + 18, card.width - 64, card.bottom - (info_y + 34)), line_spacing=6,
            )

        for btn in (self.prev_button, self.next_button, self.back_result_button, self.menu_button):
            btn.draw(self.screen, mouse_pos)
