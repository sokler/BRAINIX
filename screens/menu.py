"""Halaman Main Menu BRAINIX (logo, tombol MULAI, pilihan level 1-3, tombol QUIT)."""

import pygame
import settings
from screens import make_button
from screens.level_select import LevelSelectScreen


class MenuScreen:
    """Mengelola tampilan dan interaksi pada halaman Main Menu."""

    def __init__(self, screen, assets, progress_manager, levels_config):
        self.screen = screen
        self.btn_font = pygame.font.SysFont("arial", 28, bold=True)
        self.bg_image = assets.get_image("menu_bg", settings.IMAGE_SIZES["menu_bg"])
        self.logo_image = assets.get_image("logo", settings.IMAGE_SIZES["logo"])
        self.logo_rect = self.logo_image.get_rect(center=(settings.SCREEN_WIDTH // 2, 125))

        cx = settings.SCREEN_WIDTH // 2
        self.start_button = make_button(assets, "start_button", (cx, 295), self.btn_font, text=" ")
        self.quit_button = make_button(assets, "quit_button", (cx, 655), self.btn_font, text=" ")
        self.level_selector = LevelSelectScreen(screen, assets, progress_manager, levels_config)

    def refresh(self):
        self.level_selector.refresh_buttons()

    def handle_event(self, event):
        if self.start_button.is_clicked(event):
            return ("start_game", self.level_selector.selected_level)
        if self.quit_button.is_clicked(event):
            return ("quit", None)
        self.level_selector.handle_event(event)
        return None

    def draw(self):
        mouse_pos = pygame.mouse.get_pos()
        self.screen.blit(self.bg_image, (0, 0))
        self.screen.blit(self.logo_image, self.logo_rect)
        self.start_button.draw(self.screen, mouse_pos)
        self.level_selector.draw(mouse_pos)
        self.quit_button.draw(self.screen, mouse_pos)
