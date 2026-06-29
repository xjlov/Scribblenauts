"""Scribblenauts Mini 入口"""
import sys
import os
import traceback 

if getattr(sys, "frozen", False):
    os.chdir(sys._MEIPASS)
else:
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sys.path.insert(0, project_root) 
    os.chdir(project_root)


def main():
    try:
        from src.app import App
        app = App()
        app.run()
    except Exception as e:
        print(f"Fatal error: {e}")
        traceback.print_exc()
        try:
            import pygame
            if pygame.get_init():
                font = pygame.font.Font(None, 24)
                screen = pygame.display.get_surface()
                if screen:
                    msg = f"Error: {e}"
                    txt = font.render(msg, True, (255, 80, 80))
                    screen.   blit(txt, (20, 20))
                    pygame.display.flip()
                    pygame.time.wait(5000)
        except Exception:
            pass
        sys.exit(1)


if __name__ == "__main__":
    main()
