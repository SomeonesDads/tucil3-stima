import sys
import os
import time

try:
    import curses
    HAS_CURSES = True
except ImportError:
    HAS_CURSES = False

from puzzle import Board, parse_input, WALL, LAVA, GOAL, PLAYER, PATH
from algorithms import solve, HEURISTICS, SearchResult

def ansi(code): return f"\033[{code}m"
RESET  = ansi(0)
BOLD   = ansi(1)
RED    = ansi(31)
GREEN  = ansi(32)
YELLOW = ansi(33)
BLUE   = ansi(34)
CYAN   = ansi(36)
WHITE  = ansi(37)
BG_DARK= ansi(100)
BG_BLUE= ansi(44)
BG_GREEN=ansi(42)
BG_RED = ansi(41)

def colored(text, *codes):
    return "".join(codes) + str(text) + RESET

def render_board(board: Board, player_pos: tuple, visited_tiles: set = None,
                 next_required: int = -1) -> str:
    lines = []
    for r in range(board.rows):
        row_str = ""
        for c in range(board.cols):
            cell = board.grid[r][c]
            pos = (r, c)

            if pos == player_pos:
                row_str += colored(' Z ', BG_BLUE, WHITE, BOLD)
            elif cell == WALL:
                row_str += colored(' X ', BG_DARK, WHITE)
            elif cell == LAVA:
                row_str += colored(' L ', BG_RED, WHITE, BOLD)
            elif cell == GOAL:
                row_str += colored(' O ', BG_GREEN, WHITE, BOLD)
            elif visited_tiles and pos in visited_tiles:
                row_str += colored(' · ', CYAN)
            elif cell.isdigit():
                row_str += colored(f' {cell} ', YELLOW, BOLD)
            elif cell == PATH:
                row_str += colored(' * ', WHITE)
            else:
                row_str += colored(f' {cell} ', WHITE)
        lines.append(row_str)
    return "\n".join(lines)


def render_board_simple(board: Board, player_pos: tuple, step_tiles: set = None) -> str:
    lines = []
    for r in range(board.rows):
        row_str = ""
        for c in range(board.cols):
            cell = board.grid[r][c]
            if (r, c) == player_pos:
                row_str += 'Z'
            else:
                row_str += cell
        lines.append(row_str)
    return "\n".join(lines)

def ask(prompt, choices=None):
    while True:
        val = input(colored(prompt, CYAN, BOLD)).strip()
        if choices is None:
            return val
        if val.upper() in [c.upper() for c in choices]:
            return val.upper()
        print(colored(f"  Please enter one of: {', '.join(choices)}", RED))


def print_header():
    print()
    print(colored("╔══════════════════════════════════════╗", BLUE, BOLD))
    print(colored("║      ICE SLIDING PUZZLE SOLVER       ║", BLUE, BOLD))
    print(colored("╚══════════════════════════════════════╝", BLUE, BOLD))
    print()


def print_solution_steps(board: Board, result: SearchResult):
    visited_so_far = set()
    player = board.start

    print(colored("\n── Initial State ──", BOLD))
    print(render_board(board, player, visited_so_far))
    print()

    for i, step in enumerate(result.all_states):
        direction = step['direction']
        new_pos = (step['to'].row, step['to'].col)
        tiles = set(step['tiles'])
        visited_so_far |= tiles

        print(colored(f"── Step {i+1}: {direction} ──", BOLD, YELLOW))
        print(render_board(board, new_pos, visited_so_far))
        print()
        player = new_pos


def cli_playback(board: Board, result: SearchResult):
    steps = result.all_states
    n_steps = len(steps)
    current = 0  

    def show_step(idx):
        os.system('clear' if os.name == 'posix' else 'cls')
        print(colored("╔══ PLAYBACK ══╗ ← / → to navigate  |  ESC to jump  |  q to quit", CYAN, BOLD))
        print()

        if idx < 0:
            pos = board.start
            tiles = set()
            label = "Initial State"
        else:
            pos = (steps[idx]['to'].row, steps[idx]['to'].col)
            tiles = set()
            for s in steps[:idx+1]:
                tiles |= set(s['tiles'])
            label = f"Step {idx+1}/{n_steps}: Move {steps[idx]['direction']}"

        print(colored(f"  {label}", YELLOW, BOLD))
        print()
        print(render_board(board, pos, tiles))
        print()
        print(colored(f"  Moves so far: {''.join(s['direction'] for s in steps[:idx+1])}", WHITE))

    if HAS_CURSES:
        def _curses_main(stdscr):
            nonlocal current
            curses.cbreak()
            stdscr.keypad(True)
            curses.curs_set(0)
            idx = -1

            while True:
                show_step(idx)
                key = stdscr.getch()

                if key == curses.KEY_RIGHT:
                    idx = min(idx + 1, n_steps - 1)
                elif key == curses.KEY_LEFT:
                    idx = max(idx - 1, -1)
                elif key == 27:  # ESC
                    curses.echo()
                    stdscr.addstr(0, 0, "Jump to step: ")
                    try:
                        val = int(stdscr.getstr().decode())
                        idx = max(-1, min(val - 1, n_steps - 1))
                    except Exception:
                        pass
                    curses.noecho()
                elif key in (ord('q'), ord('Q')):
                    break
        try:
            curses.wrapper(_curses_main)
        except Exception:
            _simple_playback(board, result, steps, n_steps)
    else:
        _simple_playback(board, result, steps, n_steps)


def _simple_playback(board, result, steps, n_steps):
    """Fallback simple playback."""
    idx = -1
    while True:
        if idx < 0:
            pos = board.start
            tiles = set()
            label = "Initial State"
        else:
            pos = (steps[idx]['to'].row, steps[idx]['to'].col)
            tiles = set()
            for s in steps[:idx+1]:
                tiles |= set(s['tiles'])
            label = f"Step {idx+1}/{n_steps}: {steps[idx]['direction']}"

        print(colored(f"\n── {label} ──", YELLOW, BOLD))
        print(render_board(board, pos, tiles))

        cmd = input(colored("\n[n]ext / [p]rev / [j]ump / [q]uit: ", CYAN)).strip().lower()
        if cmd == 'n':
            idx = min(idx + 1, n_steps - 1)
        elif cmd == 'p':
            idx = max(idx - 1, -1)
        elif cmd == 'j':
            try:
                s = int(input("  Jump to step (0=initial): "))
                idx = max(-1, min(s - 1, n_steps - 1))
            except ValueError:
                pass
        elif cmd == 'q':
            break


def save_solution(board: Board, result: SearchResult, out_path: str, algo: str = "", heuristic: str = ""):
    save_dir = "save"
    os.makedirs(save_dir, exist_ok=True)
    
    if not out_path.startswith(save_dir):
        out_path = os.path.join(save_dir, out_path)
    
    lines = []
    lines.append("ICE SLIDING PUZZLE - SOLUTION")
    lines.append("=" * 40)
    algo_str = algo if algo else "Unknown"
    if algo in ('GBFS', 'A*', 'IDA*') and heuristic:
        algo_str += f" with heuristic {heuristic}"
    lines.append(f"Algorithm used: {algo_str}")
    lines.append(f"Moves: {''.join(result.moves)}")
    lines.append(f"Total cost: {result.cost}")
    lines.append(f"Iterations: {result.iterations}")
    lines.append(f"Time: {result.time_ms:.2f} ms")
    lines.append("")

    player = board.start
    lines.append("Initial:")
    lines.append(render_board_simple(board, player))
    lines.append("")

    for i, step in enumerate(result.all_states):
        direction = step['direction']
        pos = (step['to'].row, step['to'].col)
        lines.append(f"Step {i+1}: {direction}")
        lines.append(render_board_simple(board, pos))
        lines.append("")

    with open(out_path, 'w') as f:
        f.write("\n".join(lines))
    print(colored(f"  Solution saved to {out_path}", GREEN))


def run_cli():
    print_header()

    filepath = ask(">> Enter input file path: ")
    
    if not os.path.exists(filepath):
        test_path = os.path.join("test", filepath)
        if os.path.exists(test_path):
            filepath = test_path
    
    board, err = parse_input(filepath)
    if err:
        print(colored(f"  Error: {err}", RED))
        return

    print(colored(f"  Board loaded: {board.rows}×{board.cols}", GREEN))
    print()

    algo = ask(">> Algorithm? (UCS / GBFS / A* / BFS / IDA* / DFS / IDDFS): ",
               ['UCS', 'GBFS', 'A*', 'BFS', 'IDA*', 'DFS', 'IDDFS'])

    heuristic = 'H1'
    if algo in ('GBFS', 'A*', 'IDA*'):
        heuristic = ask(">> Heuristic? (H1=Manhattan / H2=Chebyshev / H3=Combined): ",
                        ['H1', 'H2', 'H3'])

    print(colored(f"\n  Running {algo} with heuristic {heuristic}...\n", YELLOW))

    result = solve(board, algo, heuristic)

    if result.error:
        print(colored(f"  Error: {result.error}", RED))
        return

    if not result.found:
        print(colored("  No solution found!", RED, BOLD))
    else:
        print(colored(f"  Solution found: {''.join(result.moves)}", GREEN, BOLD))
        print(colored(f"  Cost: {result.cost}", WHITE))
        print()
        print_solution_steps(board, result)

    print(colored(f">> Execution time: {result.time_ms:.2f} ms", CYAN))
    print(colored(f">> Iterations: {result.iterations}", CYAN))

    if not result.found:
        return

    pb = ask("\n>> Playback? (Ya/Tidak): ", ['YA', 'TIDAK', 'Y', 'T'])
    if pb in ('YA', 'Y'):
        cli_playback(board, result)

    sv = ask("\n>> Save solution? (Ya/Tidak): ", ['YA', 'TIDAK', 'Y', 'T'])
    if sv in ('YA', 'Y'):
        out = input(colored(">> Output path [solution.txt]: ", CYAN)).strip()
        if not out:
            out = "solution.txt"
        save_solution(board, result, out, algo, heuristic)


if __name__ == '__main__':
    run_cli()