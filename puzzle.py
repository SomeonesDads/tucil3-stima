from dataclasses import dataclass, field
from typing import Optional
import copy


WALL = 'X'
PATH = '*'
LAVA = 'L'
GOAL = 'O'
PLAYER = 'Z'

DIRS = {
    'U': (-1, 0),
    'D': (1, 0),
    'L': (0, -1),
    'R': (0, 1),
}


@dataclass(frozen=True)
class State:
    row: int
    col: int
    next_required: int 

    def __eq__(self, other):
        return (self.row, self.col, self.next_required) == (other.row, other.col, other.next_required)

    def __hash__(self):
        return hash((self.row, self.col, self.next_required))


class Board:
    def __init__(self, grid: list[list[str]], costs: list[list[int]]):
        self.rows = len(grid)
        self.cols = len(grid[0])
        self.grid = grid
        self.costs = costs

        self.start: tuple[int, int] = (-1, -1)
        self.goal: tuple[int, int] = (-1, -1)
        self.checkpoints: dict[int, tuple[int, int]] = {}  # digit -> (r, c)

        for r in range(self.rows):
            for c in range(self.cols):
                cell = grid[r][c]
                if cell == PLAYER:
                    self.start = (r, c)
                elif cell == GOAL:
                    self.goal = (r, c)
                elif cell.isdigit():
                    self.checkpoints[int(cell)] = (r, c)

        self.max_checkpoint = max(self.checkpoints.keys()) if self.checkpoints else -1

    def initial_state(self) -> State:
        nxt = 0 if self.checkpoints else -1
        return State(self.start[0], self.start[1], nxt)

    def is_goal(self, state: State) -> bool:
        at_goal = (state.row, state.col) == self.goal
        all_visited = (state.next_required == -1 or
                       state.next_required > self.max_checkpoint)
        return at_goal and all_visited

    def slide(self, state: State, direction: str) -> Optional[tuple['State', int, list[tuple[int,int]]]]:
        dr, dc = DIRS[direction]
        r, c = state.row, state.col
        next_required = state.next_required

        visited_tiles = []
        move_cost = 0

        while True:
            nr, nc = r + dr, c + dc
            if nr < 0 or nr >= self.rows or nc < 0 or nc >= self.cols:
                return None  

            cell = self.grid[nr][nc]

            if cell == WALL:
                break

            if cell == LAVA:
                return None  

            r, c = nr, nc
            visited_tiles.append((r, c))
            move_cost += self.costs[r][c]

            if cell.isdigit():
                digit = int(cell)
                if next_required != -1 and digit == next_required:
                    next_required += 1
                    if next_required > self.max_checkpoint:
                        next_required = self.max_checkpoint + 1  
                elif next_required != -1 and digit < next_required:
                    pass  
                elif next_required != -1 and digit > next_required:
                    return None  

            if cell == GOAL:
                break
        if (r, c) == (state.row, state.col):
            return None

        new_state = State(r, c, next_required)
        return new_state, move_cost, visited_tiles

    def get_neighbors(self, state: State) -> list[tuple[str, 'State', int, list]]:
        result = []
        for d in ['U', 'D', 'L', 'R']:
            slide_result = self.slide(state, d)
            if slide_result is not None:
                new_state, cost, path = slide_result
                result.append((d, new_state, cost, path))
        return result

    def validate(self) -> tuple[bool, str]:
        if self.start == (-1, -1):
            return False, 
        if self.goal == (-1, -1):
            return False, 
        # Check checkpoints are consecutive from 0
        if self.checkpoints:
            expected = list(range(len(self.checkpoints)))
            if sorted(self.checkpoints.keys()) != expected:
                return False, f"Checkpoints must be consecutive from 0. Found: {sorted(self.checkpoints.keys())}"
        return True, "OK"


def parse_input(filepath: str) -> tuple[Board, str]:
    try:
        with open(filepath, 'r') as f:
            lines = [l.rstrip('\n') for l in f.readlines()]
    except FileNotFoundError:
        return None, f"File not found: {filepath}"

    try:
        first = lines[0].split()
        N, M = int(first[0]), int(first[1])
    except Exception:
        return None, "First line must be two integers N M."

    if len(lines) < 1 + N + N:
        return None, f"Expected {1 + N + N} lines, got {len(lines)}."

    grid = []
    for i in range(1, 1 + N):
        row_str = lines[i]
        if len(row_str) != M:
            return None, f"Row {i} has length {len(row_str)}, expected {M}."
        grid.append(list(row_str))

    costs = []
    for i in range(1 + N, 1 + 2 * N):
        parts = lines[i].split()
        if len(parts) != M:
            return None, f"Cost row {i - N} has {len(parts)} values, expected {M}."
        costs.append([int(x) for x in parts])

    board = Board(grid, costs)
    valid, msg = board.validate()
    if not valid:
        return None, msg

    return board, ""