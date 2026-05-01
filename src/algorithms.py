import heapq
import time
from typing import Optional, Callable
from puzzle import Board, State

class SearchResult:
    def __init__(self):
        self.found: bool = False
        self.moves: list[str] = []
        self.cost: float = 0
        self.iterations: int = 0
        self.time_ms: float = 0
        self.all_states: list[dict] = []  
        self.error: str = ""

def manhattan(state: State, board: Board) -> float:
    gr, gc = board.goal
    return abs(state.row - gr) + abs(state.col - gc)


def chebyshev(state: State, board: Board) -> float:
    gr, gc = board.goal
    return max(abs(state.row - gr), abs(state.col - gc))


def combined(state: State, board: Board) -> float:
    gr, gc = board.goal
    dist = abs(state.row - gr) + abs(state.col - gc)
    if state.next_required != -1 and state.next_required <= board.max_checkpoint:
        cr, cc = board.checkpoints[state.next_required]
        checkpoint_dist = abs(state.row - cr) + abs(state.col - cc)
        dist += checkpoint_dist
    return dist


HEURISTICS = {
    'H1': manhattan,
    'H2': chebyshev,
    'H3': combined,
}

def _reconstruct(came_from, state, board):
    path = []
    cur = state
    while came_from[cur] is not None:
        prev_state, direction, path_tiles = came_from[cur]
        path.append((direction, prev_state, cur, path_tiles))
        cur = prev_state
    path.reverse()
    return path


def ucs(board: Board, callback=None) -> SearchResult:
    result = SearchResult()
    start = board.initial_state()

    heap = [(0, 0, start)]
    g_cost = {start: 0}
    came_from = {start: None}
    tie = 0

    t0 = time.perf_counter()

    while heap:
        cost, _, state = heapq.heappop(heap)
        result.iterations += 1

        if callback:
            callback(result.iterations, state)

        if cost > g_cost.get(state, float('inf')):
            continue

        if board.is_goal(state):
            result.found = True
            result.cost = cost
            path = _reconstruct(came_from, state, board)
            result.moves = [p[0] for p in path]
            result.all_states = [{'direction': p[0], 'from': p[1], 'to': p[2], 'tiles': p[3]} for p in path]
            break

        for direction, new_state, move_cost, path_tiles in board.get_neighbors(state):
            new_cost = cost + move_cost
            if new_cost < g_cost.get(new_state, float('inf')):
                g_cost[new_state] = new_cost
                came_from[new_state] = (state, direction, path_tiles)
                tie += 1
                heapq.heappush(heap, (new_cost, tie, new_state))

    result.time_ms = (time.perf_counter() - t0) * 1000
    return result


def gbfs(board: Board, heuristic_fn: Callable, callback=None) -> SearchResult:
    result = SearchResult()
    start = board.initial_state()

    h0 = heuristic_fn(start, board)
    heap = [(h0, 0, start)]
    visited = {start}
    came_from = {start: None}
    tie = 0

    t0 = time.perf_counter()

    while heap:
        _, _, state = heapq.heappop(heap)
        result.iterations += 1

        if callback:
            callback(result.iterations, state)

        if board.is_goal(state):
            result.found = True
            path = _reconstruct(came_from, state, board)
            result.moves = [p[0] for p in path]
            result.all_states = [{'direction': p[0], 'from': p[1], 'to': p[2], 'tiles': p[3]} for p in path]
            total = 0
            for ns in result.all_states:
                total += sum(board.costs[r][c] for r, c in ns['tiles'])
            result.cost = total
            break

        for direction, new_state, move_cost, path_tiles in board.get_neighbors(state):
            if new_state not in visited:
                visited.add(new_state)
                came_from[new_state] = (state, direction, path_tiles)
                h = heuristic_fn(new_state, board)
                tie += 1
                heapq.heappush(heap, (h, tie, new_state))

    result.time_ms = (time.perf_counter() - t0) * 1000
    return result


def astar(board: Board, heuristic_fn: Callable, callback=None):
    result = SearchResult()
    start = board.initial_state()

    h0 = heuristic_fn(start, board)
    heap = [(h0, 0, 0, start)]  
    g_cost = {start: 0}
    came_from = {start: None}
    tie = 0

    t0 = time.perf_counter()

    while heap:
        f, _, g, state = heapq.heappop(heap)
        result.iterations += 1

        if callback:
            callback(result.iterations, state)

        if g > g_cost.get(state, float('inf')):
            continue

        if board.is_goal(state):
            result.found = True
            result.cost = g
            path = _reconstruct(came_from, state, board)
            result.moves = [p[0] for p in path]
            result.all_states = [{'direction': p[0], 'from': p[1], 'to': p[2], 'tiles': p[3]} for p in path]
            break

        for direction, new_state, move_cost, path_tiles in board.get_neighbors(state):
            new_g = g + move_cost
            if new_g < g_cost.get(new_state, float('inf')):
                g_cost[new_state] = new_g
                came_from[new_state] = (state, direction, path_tiles)
                h = heuristic_fn(new_state, board)
                tie += 1
                heapq.heappush(heap, (new_g + h, tie, new_g, new_state))

    result.time_ms = (time.perf_counter() - t0) * 1000
    return result

def bfs(board: Board, callback=None) -> SearchResult:
    from collections import deque
    result = SearchResult()
    start = board.initial_state()

    queue = deque([start])
    visited = {start}
    came_from = {start: None}

    t0 = time.perf_counter()

    while queue:
        state = queue.popleft()
        result.iterations += 1

        if callback:
            callback(result.iterations, state)

        if board.is_goal(state):
            result.found = True
            path = _reconstruct(came_from, state, board)
            result.moves = [p[0] for p in path]
            result.all_states = [{'direction': p[0], 'from': p[1], 'to': p[2], 'tiles': p[3]} for p in path]
            total = 0
            for ns in result.all_states:
                total += sum(board.costs[r][c] for r, c in ns['tiles'])
            result.cost = total
            break

        for direction, new_state, move_cost, path_tiles in board.get_neighbors(state):
            if new_state not in visited:
                visited.add(new_state)
                came_from[new_state] = (state, direction, path_tiles)
                queue.append(new_state)

    result.time_ms = (time.perf_counter() - t0) * 1000
    return result

def idastar(board: Board, heuristic_fn: Callable, callback=None) -> SearchResult:
    result = SearchResult()
    start = board.initial_state()

    t0 = time.perf_counter()
    threshold = heuristic_fn(start, board)
    path_stack = [(start, None, None, None, 0)]  

    FOUND = object()

    def search(stack, g, threshold):
        state = stack[-1][0]
        result.iterations += 1
        if callback:
            callback(result.iterations, state)
        f = g + heuristic_fn(state, board)
        if f > threshold:
            return f
        if board.is_goal(state):
            return FOUND

        minimum = float('inf')
        for direction, new_state, move_cost, path_tiles in board.get_neighbors(state):
            already = any(s[0] == new_state for s in stack)
            if already:
                continue
            new_g = g + move_cost
            stack.append((new_state, state, direction, path_tiles, new_g))
            t = search(stack, new_g, threshold)
            if t is FOUND:
                return FOUND
            if t < minimum:
                minimum = t
            stack.pop()
        return minimum

    import sys
    sys.setrecursionlimit(100000)

    while True:
        t = search(path_stack, 0, threshold)
        if t is FOUND:
            result.found = True
            path = [(s[2], s[1], s[0], s[3]) for s in path_stack[1:]]
            result.moves = [p[0] for p in path]
            result.all_states = [{'direction': p[0], 'from': p[1], 'to': p[2], 'tiles': p[3]} for p in path]
            result.cost = path_stack[-1][4]
            break
        if t == float('inf'):
            break 
        threshold = t

    result.time_ms = (time.perf_counter() - t0) * 1000
    return result


def dfs(board: Board, callback=None) -> SearchResult:
    result = SearchResult()
    start = board.initial_state()

    stack = [start]
    visited = {start}
    came_from = {start: None}

    t0 = time.perf_counter()

    while stack:
        state = stack.pop()
        result.iterations += 1

        if callback:
            callback(result.iterations, state)

        if board.is_goal(state):
            result.found = True
            path = _reconstruct(came_from, state, board)
            result.moves = [p[0] for p in path]
            result.all_states = [{'direction': p[0], 'from': p[1], 'to': p[2], 'tiles': p[3]} for p in path]
            total = 0
            for ns in result.all_states:
                total += sum(board.costs[r][c] for r, c in ns['tiles'])
            result.cost = total
            break

        for direction, new_state, move_cost, path_tiles in reversed(board.get_neighbors(state)):
            if new_state not in visited:
                visited.add(new_state)
                came_from[new_state] = (state, direction, path_tiles)
                stack.append(new_state)

    result.time_ms = (time.perf_counter() - t0) * 1000
    return result


def iddfs(board: Board, callback=None) -> SearchResult:
    result = SearchResult()
    start = board.initial_state()

    t0 = time.perf_counter()

    def dls(state, depth, path_set, came_from):
        result.iterations += 1
        if callback:
            callback(result.iterations, state)

        if board.is_goal(state):
            return state

        if depth == 0:
            return None

        for direction, new_state, move_cost, path_tiles in board.get_neighbors(state):
            if new_state not in path_set:
                path_set.add(new_state)
                came_from[new_state] = (state, direction, path_tiles)
                found = dls(new_state, depth - 1, path_set, came_from)
                if found is not None:
                    return found
                path_set.remove(new_state)
                del came_from[new_state]
        return None

    import sys
    sys.setrecursionlimit(100000)

    goal_state = None
    max_depth = 0
    while max_depth <= 10000:
        came_from = {start: None}
        path_set = {start}
        goal_state = dls(start, max_depth, path_set, came_from)
        if goal_state is not None:
            break
        max_depth += 1

    if goal_state is not None:
        result.found = True
        path = _reconstruct(came_from, goal_state, board)
        result.moves = [p[0] for p in path]
        result.all_states = [{'direction': p[0], 'from': p[1], 'to': p[2], 'tiles': p[3]} for p in path]
        total = 0
        for ns in result.all_states:
            total += sum(board.costs[r][c] for r, c in ns['tiles'])
        result.cost = total

    result.time_ms = (time.perf_counter() - t0) * 1000
    return result


def solve(board: Board, algorithm: str, heuristic: str = 'H1', callback=None) -> SearchResult:
    alg = algorithm.upper()
    h_fn = HEURISTICS.get(heuristic.upper(), manhattan)

    if alg == 'UCS':
        return ucs(board, callback)
    elif alg == 'GBFS':
        return gbfs(board, h_fn, callback)
    elif alg == 'A*':
        return astar(board, h_fn, callback)
    elif alg == 'BFS':
        return bfs(board, callback)
    elif alg == 'IDA*':
        return idastar(board, h_fn, callback)
    elif alg == 'DFS':
        return dfs(board, callback)
    elif alg == 'IDDFS':
        return iddfs(board, callback)
    else:
        r = SearchResult()
        r.error = f"Unknown algorithm: {algorithm}"
        return r