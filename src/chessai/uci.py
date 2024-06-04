from __future__ import annotations

import sys
import threading
import time
from typing import Optional

import chess

from .engine import Engine


class UCI:
    def __init__(self):
        self.board = chess.Board()
        self.engine = Engine()
        self.search_thread: Optional[threading.Thread] = None
        self.bestmove: Optional[chess.Move] = None
        self.stop_flag = threading.Event()

    def loop(self):
        print("id name ChessAI")
        print("id author Jay Yala")
        print("uciok")
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            if line == "isready":
                print("readyok")
            elif line == "ucinewgame":
                self.board = chess.Board()
                self.engine = Engine()
            elif line.startswith("position "):
                self._position(line)
            elif line.startswith("go"):
                self._go(line)
            elif line == "stop":
                self.stop_flag.set()
                if self.search_thread and self.search_thread.is_alive():
                    self.search_thread.join()
                self._emit_bestmove()
            elif line == "quit":
                break
            elif line == "uci":
                print("id name ChessAI")
                print("id author Jay Yala")
                print("uciok")

    def _position(self, cmd: str):
        # position [fen <fenstring> | startpos ]  moves <move1> .... <movei>
        try:
            tokens = cmd.split()
            if tokens[1] == "startpos":
                self.board = chess.Board()
                idx = 2
            elif tokens[1] == "fen":
                # fen is 6 space-separated fields
                fen = " ".join(tokens[2:8])
                self.board = chess.Board(fen)
                idx = 8
            else:
                return
            if idx < len(tokens) and tokens[idx] == "moves":
                for uci in tokens[idx + 1 :]:
                    move = chess.Move.from_uci(uci)
                    if move in self.board.legal_moves:
                        self.board.push(move)
                    else:
                        break
        except Exception:
            pass

    def _go(self, cmd: str):
        # Supported: go depth N | go movetime X
        tokens = cmd.split()
        depth = 8
        movetime = None
        if "depth" in tokens:
            try:
                depth = int(tokens[tokens.index("depth") + 1])
            except Exception:
                pass
        if "movetime" in tokens:
            try:
                movetime = int(tokens[tokens.index("movetime") + 1]) / 1000.0
            except Exception:
                pass

        self.stop_flag.clear()
        self.bestmove = None

        def run():
            try:
                move = self.engine.choose_move(self.board, max_depth=depth, time_limit=movetime)
                self.bestmove = move
            except Exception:
                self.bestmove = None
            if not self.stop_flag.is_set():
                self._emit_bestmove()

        self.search_thread = threading.Thread(target=run, daemon=True)
        self.search_thread.start()

    def _emit_bestmove(self):
        move = self.bestmove if self.bestmove else chess.Move.null()
        print(f"bestmove {move.uci()}")
        sys.stdout.flush()


def main() -> int:
    UCI().loop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

