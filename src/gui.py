import pygame
import sys
import os
import time
import threading
sys.path.insert(0, os.path.dirname(__file__))

from puzzle import Board, parse_input, WALL, LAVA, GOAL, PLAYER, PATH
from algorithms import solve, HEURISTICS, SearchResult

FPS = 60
PANEL_W = 360
CELL = 56


C_BG        = (10, 15, 30)
C_PANEL     = (22, 32, 55)
C_ACCENT    = (80, 200, 255)
C_ACCENT2   = (40, 120, 200)
C_WALL      = (55, 60, 75)
C_PATH      = (25, 35, 60)
C_PLAYER    = (60, 160, 255)
C_GOAL      = (60, 220, 100)
C_LAVA      = (220, 60, 40)
C_VISITED   = (30, 80, 140)
C_CHECKPOINT= (240, 190, 40)
C_GRID      = (30, 40, 65)
C_TEXT      = (200, 220, 255)
C_SUBTEXT   = (120, 150, 190)
C_SUCCESS   = (60, 220, 100)
C_ERROR     = (220, 60, 60)
C_BTN       = (35, 60, 110)
C_BTN_HOV   = (55, 90, 160)
C_BTN_ACT   = (80, 200, 255)
C_SHADOW    = (5, 10, 20)

ALGORITHMS = ['A*', 'UCS', 'GBFS', 'BFS', 'IDA*', 'DFS', 'IDDFS']
HEURISTIC_LABELS = {'H1': 'H1 Manhattan', 'H2': 'H2 Chebyshev', 'H3': 'H3 Combined'}


def draw_rounded_rect(surf, color, rect, radius=8, border=0, border_color=None):
    pygame.draw.rect(surf, color, rect, border_radius=radius)
    if border and border_color:
        pygame.draw.rect(surf, border_color, rect, border, border_radius=radius)


def draw_text(surf, text, pos, font, color=C_TEXT, align='left', shadow=True):
    if shadow:
        s = font.render(text, True, C_SHADOW)
        sr = s.get_rect()
        if align == 'center':
            sr.center = (pos[0] + 1, pos[1] + 1)
        elif align == 'right':
            sr.right = pos[0] + 1
            sr.top = pos[1] + 1
        else:
            sr.topleft = (pos[0] + 1, pos[1] + 1)
        surf.blit(s, sr)

    img = font.render(text, True, color)
    r = img.get_rect()
    if align == 'center':
        r.center = pos
    elif align == 'right':
        r.right = pos[0]
        r.top = pos[1]
    else:
        r.topleft = pos
    surf.blit(img, r)


class Button:
    def __init__(self, rect, label, font, active=False, enabled=True):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.font = font
        self.active = active
        self.enabled = enabled
        self.hovered = False

    def draw(self, surf):
        if self.active:
            col = C_BTN_ACT
            tc = C_BG
        elif not self.enabled:
            col = (25, 30, 50)
            tc = C_SUBTEXT
        elif self.hovered:
            col = C_BTN_HOV
            tc = C_TEXT
        else:
            col = C_BTN
            tc = C_TEXT

        draw_rounded_rect(surf, col, self.rect, 6,
                          border=1, border_color=C_ACCENT2 if not self.active else C_BTN_ACT)
        draw_text(surf, self.label, self.rect.center, self.font, tc, align='center', shadow=False)

    def handle(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos) and self.enabled:
                return True
        return False


class IcePuzzleGUI:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption(" Ice Sliding Puzzle Solver")

        self.board: Board = None
        self.result: SearchResult = None
        self.filepath = ""
        self.algo = 'A*'
        self.heuristic = 'H1'
        self.playback_step = -1
        self.auto_play = False
        self.auto_speed = 1.0
        self.last_auto = 0
        self.solving = False
        self.dragging_slider = False
        self.status_msg = "Load a puzzle to begin."
        self.status_color = C_SUBTEXT

        self.init_fonts()
        self.init_window()
        self.init_ui()

    def init_fonts(self):
        pygame.font.init()
        try:
            self.font_lg = pygame.font.SysFont('Consolas', 24, bold=True)
            self.font_md = pygame.font.SysFont('Consolas', 16)
            self.font_sm = pygame.font.SysFont('Consolas', 13)
            self.font_cell = pygame.font.SysFont('Consolas', 20, bold=True)
        except Exception:
            self.font_lg = pygame.font.SysFont(None, 28)
            self.font_md = pygame.font.SysFont(None, 20)
            self.font_sm = pygame.font.SysFont(None, 16)
            self.font_cell = pygame.font.SysFont(None, 22)

    def init_window(self, board_rows=10, board_cols=10):
        min_board_w = max(board_cols * CELL, 400)
        min_board_h = max(board_rows * CELL, 400)
        self.W = min_board_w + PANEL_W
        self.H = max(min_board_h + 80, 640)
        self.screen = pygame.display.set_mode((self.W, self.H), pygame.RESIZABLE)
        self.board_area_w = max(self.W - PANEL_W, 300)
        self.board_area_h = self.H

    def on_resize(self, w, h):
        self.W = w
        self.H = h
        self.board_area_w = max(self.W - PANEL_W, 300)
        self.board_area_h = self.H
        self.init_ui()

    def init_ui(self):
        px = self.board_area_w
        y = 65

        # --- Algorithm buttons (2 rows: 4 + 3) ---
        self.algo_btns = []
        per_row = 4
        bw = (PANEL_W - 40) // per_row
        for i, a in enumerate(ALGORITHMS):
            row = i // per_row
            col = i % per_row
            bx = px + 20 + col * bw
            by = y + row * 34
            b = Button((bx, by, bw - 6, 28), a, self.font_sm, active=(a == self.algo))
            self.algo_btns.append(b)
        y = self.algo_btns[-1].rect.bottom + 28

        # --- Heuristic buttons ---
        self.heur_btns = []
        keys = list(HEURISTIC_LABELS.keys())
        hw = (PANEL_W - 40) // len(keys)
        for i, h in enumerate(keys):
            bx = px + 20 + i * hw
            b = Button((bx, y, hw - 6, 28), h, self.font_sm, active=(h == self.heuristic))
            self.heur_btns.append(b)
        y = self.heur_btns[-1].rect.bottom + 28

        # --- Load & Solve ---
        self.btn_load  = Button((px + 20, y, 140, 34), "Load File", self.font_md)
        self.btn_solve = Button((px + 180, y, 140, 34), "Solve", self.font_md)
        y += 72

        # --- Playback controls ---
        self.btn_prev  = Button((px + 20,  y, 60, 30), "<<", self.font_sm)
        self.btn_play  = Button((px + 88,  y, 84, 30), "> Play", self.font_sm)
        self.btn_next  = Button((px + 180, y, 60, 30), ">>", self.font_sm)
        self.btn_first = Button((px + 248, y, 60, 30), "|<", self.font_sm)
        y += 54

        # --- Speed slider ---
        self.speed_slider_rect = pygame.Rect(px + 20, y + 18, PANEL_W - 56, 8)
        self.speed_values = [2.0, 1.0, 0.5, 0.2, 0.05]
        self.speed_idx = 1
        y += 54

        # --- Actions ---
        self.btn_save = Button((px + 20, y, 140, 32), "Save Solution", self.font_md)
        self.btn_jump = Button((px + 180, y, 140, 32), "Jump to Step", self.font_md)
        y += 48

        self.panel_y_end = y

    def load_file(self):
        try:
            import tkinter as tk
            from tkinter import filedialog
            root = tk.Tk()
            root.withdraw()
            fp = filedialog.askopenfilename(
                title="Select puzzle file",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
            )
            root.destroy()
            if fp:
                self.filepath = fp
                self.load_board()
        except Exception:
            print("Enter path to puzzle file:")
            fp = input("> ").strip()
            if fp:
                self.filepath = fp
                self.load_board()

    def load_board(self):
        board, err = parse_input(self.filepath)
        if err:
            self.set_status(f"Error: {err}", C_ERROR)
            return
        self.board = board
        self.result = None
        self.playback_step = -1
        self.auto_play = False
        self.init_window(board.rows, board.cols)
        self.init_ui()
        self.set_status(f"Loaded: {os.path.basename(self.filepath)} ({board.rows}×{board.cols})", C_SUCCESS)

    def set_status(self, msg, color=C_SUBTEXT):
        self.status_msg = msg
        self.status_color = color

    def run_solve(self):
        if not self.board:
            self.set_status("Load a puzzle first!", C_ERROR)
            return
        self.solving = True
        self.set_status(f"Solving with {self.algo}...", C_ACCENT)

        def worker():
            result = solve(self.board, self.algo, self.heuristic)
            self.result = result
            self.playback_step = -1
            self.auto_play = False
            if result.error:
                self.set_status(f"Error: {result.error}", C_ERROR)
            elif result.found:
                moves_str = ''.join(result.moves)
                self.set_status(
                    f"Found! Moves: {moves_str} | Cost: {result.cost:.0f} | "
                    f"{result.iterations} iters | {result.time_ms:.1f}ms",
                    C_SUCCESS
                )
            else:
                self.set_status("No solution found.", C_ERROR)
            self.solving = False

        t = threading.Thread(target=worker, daemon=True)
        t.start()

    def get_player_pos(self):
        if not self.board:
            return None
        if self.result and self.result.found and self.playback_step >= 0:
            s = self.result.all_states[self.playback_step]
            return (s['to'].row, s['to'].col)
        return self.board.start

    def get_visited_tiles(self):
        if not self.result or not self.result.found or self.playback_step < 0:
            return set()
        tiles = set()
        for s in self.result.all_states[:self.playback_step + 1]:
            tiles |= set(s['tiles'])
        return tiles

    def get_board_origin(self):
        if not self.board:
            return (20, 50)
        bw = self.board.cols * CELL
        bh = self.board.rows * CELL
        ox = (self.board_area_w - bw) // 2
        available_h = self.H - 40
        oy = 40 + (available_h - bh) // 2
        return (ox, oy)

    def draw_board(self):
        if not self.board:
            draw_text(self.screen, "No puzzle loaded",
                      (self.board_area_w // 2, 40 + (self.H - 40) // 2),
                      self.font_lg, C_SUBTEXT, align='center')
            return

        ox, oy = self.get_board_origin()
        player = self.get_player_pos()
        visited = self.get_visited_tiles()
        board = self.board

        for r in range(board.rows):
            for c in range(board.cols):
                cell = board.grid[r][c]
                x = ox + c * CELL
                y = oy + r * CELL
                rect = pygame.Rect(x + 1, y + 1, CELL - 2, CELL - 2)
                pos = (r, c)

                if cell == WALL:
                    color = C_WALL
                elif cell == LAVA:
                    color = C_LAVA
                elif pos == player:
                    color = C_PLAYER
                elif cell == GOAL:
                    color = C_GOAL
                elif pos in visited:
                    color = C_VISITED
                elif cell.isdigit():
                    color = (60, 50, 20)
                else:
                    color = C_PATH

                draw_rounded_rect(self.screen, color, rect, radius=4)

                if pos == player:
                    draw_text(self.screen, 'Z', rect.center, self.font_cell, (255,255,255), align='center', shadow=False)
                elif cell == GOAL:
                    draw_text(self.screen, 'O', rect.center, self.font_cell, (255,255,255), align='center', shadow=False)
                elif cell == LAVA:
                    draw_text(self.screen, 'L', rect.center, self.font_cell, (255,200,200), align='center', shadow=False)
                elif cell == WALL:
                    draw_text(self.screen, '■', rect.center, self.font_cell, (80,85,100), align='center', shadow=False)
                elif cell.isdigit():
                    draw_text(self.screen, cell, rect.center, self.font_cell, C_CHECKPOINT, align='center', shadow=False)
                elif pos in visited:
                    draw_text(self.screen, '·', rect.center, self.font_cell, C_ACCENT, align='center', shadow=False)

        for r in range(board.rows + 1):
            pygame.draw.line(self.screen, C_GRID,
                             (ox, oy + r * CELL), (ox + board.cols * CELL, oy + r * CELL))
        for c in range(board.cols + 1):
            pygame.draw.line(self.screen, C_GRID,
                             (ox + c * CELL, oy), (ox + c * CELL, oy + board.rows * CELL))

    def draw_panel(self):
        px = self.board_area_w
        # Panel background
        draw_rounded_rect(self.screen, C_PANEL, pygame.Rect(px, 0, PANEL_W, self.H), 0)
        pygame.draw.line(self.screen, C_ACCENT2, (px, 0), (px, self.H))

        # Title
        draw_text(self.screen, "ICE PUZZLE SOLVER", (px + PANEL_W // 2, 20),
                  self.font_lg, C_ACCENT, align='center')

        # Section labels (positioned just above their respective buttons)
        draw_text(self.screen, "Algorithm", (px + 20, self.algo_btns[0].rect.y - 18),
                  self.font_sm, C_SUBTEXT)
        for b in self.algo_btns:
            b.draw(self.screen)

        draw_text(self.screen, "Heuristic", (px + 20, self.heur_btns[0].rect.y - 18),
                  self.font_sm, C_SUBTEXT)
        for b in self.heur_btns:
            b.draw(self.screen)

        # Action buttons
        self.btn_load.draw(self.screen)
        self.btn_solve.draw(self.screen)

        # Playback info
        if self.result and self.result.found:
            n = len(self.result.all_states)
            step_label = "Initial" if self.playback_step < 0 else f"Step {self.playback_step+1}/{n}"
            px2 = px + 20
            by = self.btn_prev.rect.y - 32
            draw_text(self.screen, f"Playback: {step_label}", (px2, by), self.font_sm, C_SUBTEXT)
            move_seq = ''.join(self.result.moves)
            # Clip long move sequences
            max_move_w = PANEL_W - 40
            while self.font_sm.size(move_seq)[0] > max_move_w and len(move_seq) > 5:
                move_seq = move_seq[:len(move_seq)-4] + "..."
            draw_text(self.screen, f"Moves: {move_seq}", (px2, by + 14), self.font_sm, C_TEXT)

        self.btn_prev.draw(self.screen)
        self.btn_play.draw(self.screen)
        self.btn_next.draw(self.screen)
        self.btn_first.draw(self.screen)

        # Speed slider
        sp_y = self.speed_slider_rect.y
        draw_text(self.screen, f"Speed: {['0.5x','1x','2x','5x','20x'][self.speed_idx]}",
                  (px + 20, sp_y - 16), self.font_sm, C_SUBTEXT)
        pygame.draw.rect(self.screen, C_BTN, self.speed_slider_rect, border_radius=4)
        sw = self.speed_slider_rect.width
        knob_x = self.speed_slider_rect.x + int(self.speed_idx / (len(self.speed_values) - 1) * sw)
        pygame.draw.circle(self.screen, C_ACCENT, (knob_x, self.speed_slider_rect.centery), 8)

        self.btn_save.draw(self.screen)
        self.btn_jump.draw(self.screen)

        # Results stats
        sy = self.panel_y_end + 10
        if self.result:
            draw_text(self.screen, "─── Results ───", (px + PANEL_W // 2, sy),
                      self.font_sm, C_SUBTEXT, align='center')
            sy += 22

            if not self.result.found:
                # Kutambah banner not found
                banner_rect = pygame.Rect(px + 16, sy, PANEL_W - 32, 52)
                draw_rounded_rect(self.screen, (45, 15, 15), banner_rect, radius=8,
                                  border=2, border_color=C_ERROR)
                draw_text(self.screen, "✕  NO SOLUTION FOUND",
                          banner_rect.center, self.font_lg, C_ERROR, align='center', shadow=False)
                sy = banner_rect.bottom + 14
                infos = [
                    ("Algorithm", self.algo),
                    ("Iterations", f"{self.result.iterations}"),
                    ("Time", f"{self.result.time_ms:.2f} ms"),
                ]
            else:
                infos = [
                    ("Algorithm", self.algo),
                    ("Cost", f"{self.result.cost:.0f}"),
                    ("Iterations", f"{self.result.iterations}"),
                    ("Time", f"{self.result.time_ms:.2f} ms"),
                    ("Moves", f"{len(self.result.moves)}"),
                ]

            for label, val in infos:
                draw_text(self.screen, label, (px + 20, sy), self.font_sm, C_SUBTEXT)
                draw_text(self.screen, val, (px + PANEL_W - 20, sy), self.font_sm, C_TEXT, align='right')
                sy += 20

        # Status bar at bottom of panel
        status_rect = pygame.Rect(px, self.H - 40, PANEL_W, 40)
        pygame.draw.rect(self.screen, C_SHADOW, status_rect)
        msg = self.status_msg
        max_w = PANEL_W - 40
        while self.font_sm.size(msg)[0] > max_w and len(msg) > 10:
            msg = msg[:len(msg)-4] + "..."
        draw_text(self.screen, msg, (px + 20, self.H - 26), self.font_sm, self.status_color, shadow=False)

    def handle_events(self):
        mx, my = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.VIDEORESIZE:
                self.on_resize(event.w, event.h)

            # Algorithm selection
            for i, b in enumerate(self.algo_btns):
                if b.handle(event):
                    self.algo = ALGORITHMS[i]
                    for j, bb in enumerate(self.algo_btns):
                        bb.active = (j == i)
                    needs_h = self.algo in ('GBFS', 'A*', 'IDA*')
                    for hb in self.heur_btns:
                        hb.enabled = needs_h

            # Heuristic selection
            for i, b in enumerate(self.heur_btns):
                if b.handle(event):
                    self.heuristic = list(HEURISTICS.keys())[i]
                    for j, bb in enumerate(self.heur_btns):
                        bb.active = (j == i)

            if self.btn_load.handle(event):
                self.load_file()
            if self.btn_solve.handle(event) and not self.solving:
                self.run_solve()
            if self.btn_prev.handle(event):
                self.playback_step = max(-1, self.playback_step - 1)
                self.auto_play = False
            if self.btn_next.handle(event):
                if self.result and self.result.found:
                    self.playback_step = min(len(self.result.all_states) - 1, self.playback_step + 1)
                self.auto_play = False
            if self.btn_first.handle(event):
                self.playback_step = -1
                self.auto_play = False
            if self.btn_play.handle(event):
                if self.result and self.result.found:
                    self.auto_play = not self.auto_play
                    self.btn_play.label = "|| Pause" if self.auto_play else "> Play"
            if self.btn_save.handle(event):
                self.save_solution()
            if self.btn_jump.handle(event):
                self.jump_to_step()

            # Speed slider – click or drag
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                sr = self.speed_slider_rect
                hit = sr.inflate(0, 20)          # generous vertical hit area
                if hit.collidepoint(event.pos):
                    self.dragging_slider = True
                    self._update_slider_from_x(event.pos[0])

            if event.type == pygame.MOUSEMOTION and self.dragging_slider:
                self._update_slider_from_x(event.pos[0])

            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.dragging_slider = False

            # Keyboard shortcuts
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RIGHT:
                    if self.result and self.result.found:
                        self.playback_step = min(len(self.result.all_states) - 1, self.playback_step + 1)
                elif event.key == pygame.K_LEFT:
                    self.playback_step = max(-1, self.playback_step - 1)
                elif event.key == pygame.K_SPACE:
                    if self.result and self.result.found:
                        self.auto_play = not self.auto_play
                        self.btn_play.label = "|| Pause" if self.auto_play else "> Play"
                elif event.key == pygame.K_HOME:
                    self.playback_step = -1
                elif event.key == pygame.K_END:
                    if self.result and self.result.found:
                        self.playback_step = len(self.result.all_states) - 1

            for b in self.algo_btns + self.heur_btns + [
                self.btn_load, self.btn_solve, self.btn_prev,
                self.btn_play, self.btn_next, self.btn_first, self.btn_save, self.btn_jump
            ]:
                b.hovered = b.rect.collidepoint(mx, my)

        return True

    def _update_slider_from_x(self, mx):
        sr = self.speed_slider_rect
        frac = (mx - sr.x) / sr.width
        frac = max(0.0, min(1.0, frac))
        self.speed_idx = round(frac * (len(self.speed_values) - 1))
        self.speed_idx = max(0, min(self.speed_idx, len(self.speed_values) - 1))

    def jump_to_step(self):
        if not self.result or not self.result.found:
            self.set_status("No solution to jump into.", C_ERROR)
            return
        try:
            import tkinter as tk
            from tkinter import simpledialog
            root = tk.Tk()
            root.withdraw()
            max_step = len(self.result.all_states) - 1
            step = simpledialog.askinteger("Jump to Step", f"Enter step number (1-{max_step+1}):",
                                           minvalue=1, maxvalue=max_step+1)
            root.destroy()
            if step is not None:
                self.playback_step = step - 1
                self.auto_play = False
                self.btn_play.label = "> Play"
        except Exception as e:
            self.set_status("Cannot open dialog.", C_ERROR)

    def save_solution(self):
        if not self.result or not self.result.found:
            self.set_status("Nothing to save.", C_ERROR)
            return
        try:
            import tkinter as tk
            from tkinter import filedialog
            root = tk.Tk()
            root.withdraw()
            fp = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt")],
                initialfile="solution.txt"
            )
            root.destroy()
            if not fp:
                return
        except Exception:
            fp = "solution.txt"

        from cli import save_solution as cli_save
        cli_save(self.board, self.result, fp, self.algo, self.heuristic)
        self.set_status(f"Saved: {fp}", C_SUCCESS)

    def tick_autoplay(self):
        if not self.auto_play or not self.result or not self.result.found:
            return
        now = time.time()
        delay = self.speed_values[self.speed_idx]
        if now - self.last_auto >= delay:
            self.last_auto = now
            n = len(self.result.all_states)
            if self.playback_step < n - 1:
                self.playback_step += 1
            else:
                self.auto_play = False
                self.btn_play.label = "> Play"

    def draw(self):
        self.screen.fill(C_BG)

        # Top bar over board area
        pygame.draw.rect(self.screen, C_SHADOW, (0, 0, self.board_area_w, 40))
        fname = os.path.basename(self.filepath) if self.filepath else "No file loaded"
        draw_text(self.screen, f" {fname}", (10, 10), self.font_md, C_SUBTEXT)
        if self.solving:
            t = int(time.time() * 3) % 4
            dot = "." * t
            draw_text(self.screen, f"Solving{dot}", (self.board_area_w - 10, 10),
                      self.font_md, C_ACCENT, align='right')

        self.draw_board()
        self.draw_panel()
        pygame.display.flip()

    def run(self):
        clock = pygame.time.Clock()
        running = True
        while running:
            running = self.handle_events()
            self.tick_autoplay()
            self.draw()
            clock.tick(FPS)
        pygame.quit()


def main():
    app = IcePuzzleGUI()
    if len(sys.argv) > 1:
        app.filepath = sys.argv[1]
        app.load_board()
    app.run()


if __name__ == '__main__':
    main()
