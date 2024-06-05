from __future__ import annotations

import time

import chess

from chessai.engine import Engine


def main():
    board = chess.Board()
    eng = Engine()
    print("Benchmarking start position, depth 4, 2s movetime...")
    t0 = time.time()
    move = eng.choose_move(board, max_depth=4, time_limit=2.0)
    t1 = time.time()
    print(f"Best move: {move.uci()}  time={t1 - t0:.2f}s  nodes={eng.stats.nodes} qnodes={eng.stats.qnodes}")

    # Perft sanity (python-chess built-in perft)
    print("Perft(3) from startpos should be 8902")
    n = board.perft(3)
    print(f"perft(3) = {n}")


if __name__ == "__main__":
    main()

