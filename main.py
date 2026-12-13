"""Titik masuk utama (entry point) untuk menjalankan game edukasi BRAINIX."""

import sys
import settings


def show_startup_error_screen(pygame, screen, title, message):
    """Menampilkan pesan error di jendela Pygame jika aset atau file JSON tidak valid."""
    clock = pygame.time.Clock()
    title_font = pygame.font.SysFont("arial", 32, bold=True)
    body_font = pygame.font.SysFont("arial", 18)
    hint_font = pygame.font.SysFont("arial", 19, bold=True)

    raw_lines = message.splitlines()
    headers = [line for line in raw_lines if not line.startswith("  - ")]
    items = [line for line in raw_lines if line.startswith("  - ")]

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_RETURN)):
                return

        screen.fill(settings.COLORS["black"])
        screen.blit(title_font.render(title, True, settings.COLORS["red"]), (60, 35))

        y = 95
        for line in headers:
            screen.blit(body_font.render(line, True, settings.COLORS["white"]), (60, y))
            y += 28

        for idx, line in enumerate(items):
            x_pos = 60 + (idx // 14) * 580
            y_pos = y + 10 + (idx % 14) * 28
            if y_pos < settings.SCREEN_HEIGHT - 80:
                screen.blit(body_font.render(line, True, settings.COLORS["light_gray"]), (x_pos, y_pos))

        hint = hint_font.render("Tekan ESC, ENTER, atau tutup jendela ini untuk keluar.", True, settings.COLORS["yellow"])
        screen.blit(hint, (60, settings.SCREEN_HEIGHT - 55))
        pygame.display.flip()
        clock.tick(30)

def main():
    """Menginisialisasi Pygame, memuat aset/data, dan menjalankan loop game BRAINIX."""
    try:
        import pygame
    except ImportError:
        print("[ERROR] Library 'pygame' belum terpasang.\nSilakan pasang dengan: pip install pygame")
        sys.exit(1)

    from screens.discussion import DiscussionScreen
    from screens.game import GameScreen
    from screens.level_select import LevelDataError, load_levels_config
    from screens.menu import MenuScreen
    from screens.result import ResultScreen
    from systems.progress import ProgressManager
    from systems.question import QuestionDataError, QuestionManager

    pygame.init()
    screen = pygame.display.set_mode((settings.SCREEN_WIDTH, settings.SCREEN_HEIGHT))
    pygame.display.set_caption(settings.GAME_TITLE)
    clock = pygame.time.Clock()

    assets = settings.AssetManager()
    try:
        assets.load_all()
    except settings.AssetLoadError as err:
        print(f"\n[ERROR ASET]\n{err}\n")
        show_startup_error_screen(pygame, screen, "ASET VISUAL BELUM LENGKAP", str(err))
        pygame.quit()
        sys.exit(1)

    try:
        levels_config = load_levels_config(settings.LEVELS_FILE)
        question_manager = QuestionManager(settings.QUESTIONS_FILE)
    except (LevelDataError, QuestionDataError) as err:
        print(f"\n[ERROR DATA JSON]\n{err}\n")
        show_startup_error_screen(pygame, screen, "DATA GAME TIDAK VALID", str(err))
        pygame.quit()
        sys.exit(1)

    progress_manager = ProgressManager(settings.PROGRESS_FILE)
    screens = {"menu": MenuScreen(screen, assets, progress_manager, levels_config)}
    state = "menu"

    def start_level(level_number):
        nonlocal state
        screens["game"] = GameScreen(screen, assets, levels_config[f"level_{level_number}"], question_manager)
        state = "game"

    running = True
    while running:
        dt = clock.tick(settings.FPS) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break
            action = screens[state].handle_event(event)
            if not action:
                continue
            cmd, payload = action
            if cmd == "quit":
                running = False
            elif cmd == "start_game":
                start_level(payload)
            elif cmd == "discussion":
                screens["discussion"] = DiscussionScreen(screen, assets, screens["result"].result_data)
                state = "discussion"
            elif cmd == "back_result":
                state = "result"
            elif cmd == "menu":
                screens["menu"].refresh()
                state = "menu"

        if state == "game":
            result_data = screens["game"].update(dt)
            if result_data is not None:
                progress_manager.record_result(
                    result_data["level_number"], result_data["won"],
                    result_data["correct_count"], result_data["wrong_count"],
                )
                screens["result"] = ResultScreen(screen, assets, result_data)
                state = "result"

        screens[state].draw()
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
