"""Halaman utama Quiz Battle antara Dino dan Boss."""

import pygame
import settings
from characters.boss import Boss
from characters.dino import Dino
from screens import draw_hp_bar, draw_panel, draw_wrapped_text
from systems.battle import BattleSystem
from systems.timer import QuestionTimer


class GameScreen:
    """Mengelola tampilan dan alur pertarungan kuis pada satu level."""

    FEEDBACK_DELAY = 0.75
    KEY_MAP = {
        pygame.K_1: 0, pygame.K_a: 0,
        pygame.K_2: 1, pygame.K_b: 1,
        pygame.K_3: 2, pygame.K_c: 2,
        pygame.K_4: 3, pygame.K_d: 3,
    }

    def __init__(self, screen, assets, level_config, question_manager):
        self.screen = screen
        self.assets = assets
        self.level_config = level_config
        self.question_manager = question_manager
        self.bg_image = assets.get_image("game_bg", settings.IMAGE_SIZES["game_bg"])

        self.dino = Dino(
            max_hp=level_config["dino_hp"],
            attack_damage=level_config["dino_damage"],
            name=level_config.get("dino_name", settings.DINO_NAME),
        )
        self.dino.load_sprite(assets)
        self.boss = Boss.from_level_config(level_config, assets)

        question_manager.start_level(
            level_number=level_config["level_number"],
            question_count=level_config["question_count"],
            shuffle=settings.SHUFFLE_QUESTIONS,
            shuffle_options=settings.SHUFFLE_OPTIONS,
        )
        self.battle = BattleSystem(self.dino, self.boss, question_manager.total_questions())
        self.timer = QuestionTimer(level_config["time_per_question"])

        self.header_font = pygame.font.SysFont("arial", 22, bold=True)
        self.hp_font = pygame.font.SysFont("arial", 20, bold=True)
        self.timer_font = pygame.font.SysFont("arial", 26, bold=True)
        self.question_font = pygame.font.SysFont("arial", 23, bold=True)
        self.option_font = pygame.font.SysFont("arial", 19, bold=True)
        self.feedback_font = pygame.font.SysFont("arial", 22, bold=True)

        self.option_rects = [
            pygame.Rect(140, 505, 480, 78), pygame.Rect(660, 505, 480, 78),
            pygame.Rect(140, 600, 480, 78), pygame.Rect(660, 600, 480, 78),
        ]
        self.option_labels = ["A", "B", "C", "D"]
        self.in_feedback = False
        self.feedback_timer = 0.0
        self.feedback_message = ""
        self.feedback_color = settings.COLORS["white"]
        self.selected_option_index = None
        self.pending_result = None

    def _submit(self, selected_index, timed_out=False):
        current_q = self.question_manager.get_current_question()
        if self.in_feedback or current_q is None:
            return

        self.timer.stop()
        chosen = None if timed_out else current_q["options"][selected_index]
        record = self.question_manager.submit_answer(chosen, timed_out=timed_out)
        turn = self.battle.resolve_turn(record["is_correct"], timed_out=timed_out)

        if record["is_correct"]:
            self.assets.play_sound("sound_correct")
            self.dino.offset_x, self.boss.offset_x = 45, 18
            self.feedback_color = settings.COLORS["green"]
        else:
            self.assets.play_sound("sound_wrong")
            self.boss.offset_x, self.dino.offset_x = -45, -18
            self.feedback_color = settings.COLORS["red"]

        self.assets.play_sound("sound_attack")
        self.selected_option_index = selected_index
        self.feedback_message = turn["message"]
        self.in_feedback = True
        self.feedback_timer = self.FEEDBACK_DELAY

    def handle_event(self, event):
        if self.in_feedback or self.question_manager.get_current_question() is None:
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for idx, rect in enumerate(self.option_rects):
                if rect.collidepoint(event.pos):
                    self._submit(idx)
                    return
        elif event.type == pygame.KEYDOWN and event.key in self.KEY_MAP:
            self._submit(self.KEY_MAP[event.key])

    def update(self, dt_seconds):
        if self.pending_result is not None:
            return self.pending_result

        if self.in_feedback:
            self.feedback_timer -= dt_seconds
            if self.feedback_timer <= self.FEEDBACK_DELAY * 0.45:
                self.dino.offset_x = self.boss.offset_x = 0
            if self.feedback_timer <= 0:
                self.in_feedback = False
                self.selected_option_index = None
                self.dino.offset_x = self.boss.offset_x = 0

                outcome, reason = self.battle.check_outcome(len(self.question_manager.answer_history))
                if outcome is not None:
                    correct, wrong = self.question_manager.get_counts()
                    self.pending_result = {
                        "level_number": self.level_config["level_number"],
                        "difficulty": self.level_config["difficulty"],
                        "boss_name": self.boss.name,
                        "boss_hp_remaining": self.boss.hp,
                        "dino_hp_remaining": self.dino.hp,
                        "won": outcome == "VICTORY",
                        "reason": reason,
                        "correct_count": correct,
                        "wrong_count": wrong,
                        "history": list(self.question_manager.answer_history),
                    }
                    return self.pending_result
                self.timer.reset(self.level_config["time_per_question"])
            return None

        self.timer.update(dt_seconds)
        if self.timer.is_expired():
            self._submit(None, timed_out=True)
        return None

    def draw(self):
        mouse_pos = pygame.mouse.get_pos()
        self.screen.blit(self.bg_image, (0, 0))

        top_rect = pygame.Rect(settings.SCREEN_WIDTH // 2 - 220, 18, 440, 82)
        draw_panel(self.screen, top_rect, alpha=210)
        q_total = self.question_manager.total_questions()
        q_num = min(self.question_manager.current_index + 1, q_total)
        hdr = self.header_font.render(
            f"LEVEL {self.level_config['level_number']} ({self.level_config['difficulty']})  -  Soal {q_num}/{q_total}",
            True, settings.COLORS["white"],
        )
        self.screen.blit(hdr, hdr.get_rect(center=(top_rect.centerx, 42)))

        rem = self.timer.get_remaining_int()
        t_color = settings.COLORS["red"] if rem <= 5 else settings.COLORS["yellow"]
        t_surf = self.timer_font.render(f"Waktu: {rem} dtk", True, t_color)
        self.screen.blit(t_surf, t_surf.get_rect(center=(top_rect.centerx, 76)))

        draw_hp_bar(self.screen, (45, 58), (330, 26), self.dino.hp, self.dino.max_hp, self.dino.name, self.hp_font, settings.COLORS["green"])
        draw_hp_bar(self.screen, (settings.SCREEN_WIDTH - 375, 58), (330, 26), self.boss.hp, self.boss.max_hp, self.boss.name, self.hp_font, settings.COLORS["red"])
        self.dino.draw(self.screen)
        self.boss.draw(self.screen)

        q_panel = pygame.Rect(340, 145, 600, 275)
        draw_panel(self.screen, q_panel, alpha=220)
        current_q = self.question_manager.get_current_question()
        if current_q is not None:
            draw_wrapped_text(
                self.screen, current_q["question"], self.question_font, settings.COLORS["white"],
                pygame.Rect(q_panel.left + 26, q_panel.top + 26, q_panel.width - 52, q_panel.height - 52), line_spacing=8,
            )

        if self.in_feedback and self.feedback_message:
            fb_rect = pygame.Rect(310, 438, 660, 48)
            draw_panel(self.screen, fb_rect, alpha=230, border_color=self.feedback_color)
            fb_surf = self.feedback_font.render(self.feedback_message, True, self.feedback_color)
            self.screen.blit(fb_surf, fb_surf.get_rect(center=fb_rect.center))

        display_q = current_q or (self.question_manager.answer_history[-1] if self.question_manager.answer_history else None)
        if display_q is not None:
            for idx, rect in enumerate(self.option_rects):
                hover = (not self.in_feedback) and rect.collidepoint(mouse_pos)
                fill = settings.COLORS["dark_blue"] if hover else settings.COLORS["dark_panel"]
                border = settings.COLORS["yellow"] if hover else settings.COLORS["panel_border"]
                if self.in_feedback and idx == self.selected_option_index:
                    border = self.feedback_color
                draw_panel(self.screen, rect, alpha=225, fill_color=fill, border_color=border, border_width=3 if hover else 2, radius=12)
                draw_wrapped_text(
                    self.screen, f"{self.option_labels[idx]}. {display_q['options'][idx]}", self.option_font,
                    settings.COLORS["white"], pygame.Rect(rect.left + 16, rect.top + 12, rect.width - 32, rect.height - 20), line_spacing=4,
                )
