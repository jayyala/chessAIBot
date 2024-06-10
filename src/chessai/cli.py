from __future__ import annotations

import argparse
import sys
import time

import chess

from .engine import Engine


def parse_move(board: chess.Board, text: str) -> chess.Move:
    text = text.strip()
    # Try SAN first for ergonomics, then UCI.
    try:
        return board.parse_san(text)
    except Exception:
        try:
            return chess.Move.from_uci(text)
        except Exception as exc:
            raise ValueError(f"Invalid move: {text}") from exc


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Play against the ChessAI engine in your terminal.")
    parser.add_argument("--depth", type=int, default=4, help="Max search depth (plies)")
    parser.add_argument("--movetime", type=float, default=2.0, help="Time per move in seconds (soft limit)")
    parser.add_argument("--fen", type=str, default=None, help="Start from FEN")
    parser.add_argument("--engine-color", choices=["white", "black"], default="black")
    args = parser.parse_args(argv)

    board = chess.Board(args.fen) if args.fen else chess.Board()
    engine = Engine()

    print("Welcome to ChessAI. Enter moves in SAN (e4, Nf3) or UCI (e2e4).")
    print(board)

    engine_plays_white = args.engine_color == "white"
    while not board.is_game_over():
        if board.turn == chess.WHITE and engine_plays_white or board.turn == chess.BLACK and not engine_plays_white:
            print("Engine thinking...")
            start = time.time()
            move = engine.choose_move(board, max_depth=args.depth, time_limit=args.movetime)
            elapsed = time.time() - start
            board.push(move)
            print(f"Engine plays: {board.san(move)}  (t={elapsed:.2f}s, depth={engine.stats.depth}, nodes={engine.stats.nodes})")
            print(board)
            continue

        try:
            user = input("Your move: ").strip()
            if user in {"quit", "exit"}:
                print("Goodbye!")
                return 0
            if user == "undo":
                if board.move_stack:
                    board.pop()
                    print("Undid last move.\n", board)
                else:
                    print("No moves to undo.")
                continue
            if user == "board":
                print(board)
                continue
            move = parse_move(board, user)
            if move not in board.legal_moves:
                print("Illegal move. Try again.")
                continue
            board.push(move)
            print(board)
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            return 0
        except Exception as e:
            print(str(e))

    print("Game over:", board.result(), board.outcome())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
