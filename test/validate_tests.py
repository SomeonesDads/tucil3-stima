import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
from puzzle import parse_input
from algorithms import solve

test_dir = 'test'
files = sorted([f for f in os.listdir(test_dir) if f.endswith('.txt')])
for f in files:
    path = os.path.join(test_dir, f)
    board, err = parse_input(path)
    if err:
        print(f"{f}: PARSE ERROR -> {err}")
    else:
        print(f"{f}: OK | {board.rows}x{board.cols} | start={board.start} | goal={board.goal} | checkpoints={board.checkpoints}")
        res = solve(board, 'A*')
        print(f"       A* found={res.found} cost={res.cost} moves={''.join(res.moves)} iters={res.iterations}")
