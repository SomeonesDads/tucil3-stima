import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))
def main():
    if '--cli' in sys.argv:
        from cli import run_cli
        run_cli()
    else:
        try:
            import pygame
            from gui import main as gui_main
            gui_main()
        except ImportError:
            print("pygame not found. Falling back to CLI.")
            from cli import run_cli
            run_cli()


if __name__ == '__main__':
    main()