"""Komponen antarmuka (UI) bersama untuk seluruh halaman game BRAINIX."""

import pygame
import settings


class ImageButton:
    """Tombol interaktif berbasis aset gambar dari folder assets/buttons/."""

    def __init__(self, image, center_pos, text="", font=None, text_color=None,
                 enabled=True, selected=False, subtext="", subtext_font=None):
        self.base_image = image
        self.rect = image.get_rect(center=center_pos)
        self.text, self.font = text, font
        self.text_color = text_color or settings.COLORS["white"]
        self.enabled, self.selected = enabled, selected
        self.subtext, self.subtext_font = subtext, subtext_font

    def is_hovered(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)

    def is_clicked(self, event):
        return (
            self.enabled
            and event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )

    def draw(self, surface, mouse_pos):
        img = self.base_image.copy()
        if not self.enabled:
            overlay = pygame.Surface(img.get_size(), pygame.SRCALPHA)
            overlay.fill((20, 20, 30, 155))
            img.blit(overlay, (0, 0))
        surface.blit(img, self.rect)

        if self.selected and self.enabled:
            pygame.draw.rect(surface, settings.COLORS["yellow"], self.rect, width=4, border_radius=12)

        show_main = settings.SHOW_BUTTON_TEXT and bool(self.text and self.font)
        show_sub = settings.SHOW_LEVEL_STATUS_TEXT and bool(self.subtext and self.subtext_font)
        color = self.text_color if self.enabled else settings.COLORS["light_gray"]

        if show_main and show_sub:
            t_surf = self.font.render(self.text, True, color)
            s_surf = self.subtext_font.render(self.subtext, True, color)
            surface.blit(t_surf, t_surf.get_rect(center=(self.rect.centerx, self.rect.centery - 13)))
            surface.blit(s_surf, s_surf.get_rect(center=(self.rect.centerx, self.rect.centery + 17)))
        elif show_main:
            t_surf = self.font.render(self.text, True, color)
            surface.blit(t_surf, t_surf.get_rect(center=self.rect.center))
        elif show_sub:
            s_surf = self.subtext_font.render(self.subtext, True, color)
            surface.blit(s_surf, s_surf.get_rect(center=(self.rect.centerx, self.rect.bottom - 14)))


def make_button(assets, key, center_pos, font, text=" ", size=None, **kwargs):
    """Helper ringkas untuk membuat ImageButton dari kunci aset."""
    img = assets.get_image(key, size or settings.IMAGE_SIZES[key])
    return ImageButton(image=img, center_pos=center_pos, text=text, font=font, **kwargs)


def draw_panel(surface, rect, alpha=210, fill_color=None, border_color=None, border_width=2, radius=14):
    """Menggambar panel semi-transparan dengan garis tepi opsional."""
    panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(panel, (*(fill_color or settings.COLORS["dark_panel"]), alpha), panel.get_rect(), border_radius=radius)
    surface.blit(panel, rect.topleft)
    if border_width > 0:
        pygame.draw.rect(surface, border_color or settings.COLORS["panel_border"], rect, width=border_width, border_radius=radius)


def wrap_text(text, font, max_width):
    """Memecah teks menjadi beberapa baris agar muat di dalam lebar maksimal."""
    lines, cur = [], ""
    for word in str(text).split(" "):
        for idx, part in enumerate(word.split("\n")):
            if idx > 0:
                lines.append(cur)
                cur = ""
            test = f"{cur} {part}".strip() if cur else part
            if font.size(test)[0] <= max_width:
                cur = test
            else:
                if cur:
                    lines.append(cur)
                cur = part
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped_text(surface, text, font, color, rect, line_spacing=6, center_x=False):
    """Menggambar teks multi-baris di dalam area rect dan mengembalikan posisi y akhir."""
    y = rect.top
    step = font.get_height() + line_spacing
    for line in wrap_text(text, font, rect.width):
        if y + font.get_height() > rect.bottom:
            break
        surf = font.render(line, True, color)
        pos = surf.get_rect(centerx=rect.centerx, top=y) if center_x else surf.get_rect(left=rect.left, top=y)
        surface.blit(surf, pos)
        y += step
    return y


def draw_hp_bar(surface, pos, size, current_hp, max_hp, label, font, bar_color):
    """Menggambar bar HP dengan nilai minimum 0 agar HP tidak pernah negatif."""
    x, y = pos
    w, h = size
    safe_hp = max(0, current_hp)
    ratio = max(0.0, min(1.0, safe_hp / max_hp if max_hp > 0 else 0.0))

    surface.blit(font.render(f"{label}  |  HP: {safe_hp}/{max_hp}", True, settings.COLORS["white"]), (x, y - 28))
    bg_rect = pygame.Rect(x, y, w, h)
    pygame.draw.rect(surface, settings.COLORS["black"], bg_rect, border_radius=8)
    if (fill_w := int(w * ratio)) > 0:
        pygame.draw.rect(surface, bar_color, pygame.Rect(x, y, fill_w, h), border_radius=8)
    pygame.draw.rect(surface, settings.COLORS["white"], bg_rect, width=2, border_radius=8)
