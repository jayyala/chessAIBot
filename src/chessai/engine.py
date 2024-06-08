from __future__ import annotations

import math
import time
from dataclasses import dataclass
from typing import Dict, Optional, Tuple

import chess


# Material values (centipawns)
PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0,
}


# Simple piece-square tables (middlegame, white perspective)
# Values adapted for readability, not tuned.
PST_PAWN = [
    0, 0, 0, 0, 0, 0, 0, 0,
    50, 50, 50, 50, 50, 50, 50, 50,
    10, 10, 20, 30, 30, 20, 10, 10,
    5, 5, 10, 25, 25, 10, 5, 5,
    0, 0, 0, 20, 20, 0, 0, 0,
    5, -5, -10, 0, 0, -10, -5, 5,
    5, 10, 10, -20, -20, 10, 10, 5,
    0, 0, 0, 0, 0, 0, 0, 0,
]

PST_KNIGHT = [
    -50, -40, -30, -30, -30, -30, -40, -50,
    -40, -20, 0, 0, 0, 0, -20, -40,
    -30, 0, 10, 15, 15, 10, 0, -30,
    -30, 5, 15, 20, 20, 15, 5, -30,
    -30, 0, 15, 20, 20, 15, 0, -30,
    -30, 5, 10, 15, 15, 10, 5, -30,
    -40, -20, 0, 5, 5, 0, -20, -40,
    -50, -40, -30, -30, -30, -30, -40, -50,
]

PST_BISHOP = [
    -20, -10, -10, -10, -10, -10, -10, -20,
    -10, 0, 0, 0, 0, 0, 0, -10,
    -10, 0, 5, 10, 10, 5, 0, -10,
    -10, 5, 5, 10, 10, 5, 5, -10,
    -10, 0, 10, 10, 10, 10, 0, -10,
    -10, 10, 10, 10, 10, 10, 10, -10,
    -10, 5, 0, 0, 0, 0, 5, -10,
    -20, -10, -10, -10, -10, -10, -10, -20,
]

PST_ROOK = [
    0, 0, 0, 0, 0, 0, 0, 0,
    5, 10, 10, 10, 10, 10, 10, 5,
    -5, 0, 0, 0, 0, 0, 0, -5,
    -5, 0, 0, 0, 0, 0, 0, -5,
    -5, 0, 0, 0, 0, 0, 0, -5,
    -5, 0, 0, 0, 0, 0, 0, -5,
    -5, 0, 0, 0, 0, 0, 0, -5,
    0, 0, 0, 5, 5, 0, 0, 0,
]

PST_QUEEN = [
    -20, -10, -10, -5, -5, -10, -10, -20,
    -10, 0, 0, 0, 0, 0, 0, -10,
    -10, 0, 5, 5, 5, 5, 0, -10,
    -5, 0, 5, 5, 5, 5, 0, -5,
    0, 0, 5, 5, 5, 5, 0, -5,
    -10, 5, 5, 5, 5, 5, 0, -10,
    -10, 0, 5, 0, 0, 0, 0, -10,
    -20, -10, -10, -5, -5, -10, -10, -20,
]

PST_KING_MG = [
    -30, -40, -40, -50, -50, -40, -40, -30,
    -30, -40, -40, -50, -50, -40, -40, -30,
    -30, -40, -40, -50, -50, -40, -40, -30,
    -30, -40, -40, -50, -50, -40, -40, -30,
    -20, -30, -30, -40, -40, -30, -30, -20,
    -10, -20, -20, -20, -20, -20, -20, -10,
    20, 20, 0, 0, 0, 0, 20, 20,
    20, 30, 10, 0, 0, 10, 30, 20,
]

PST = {
    chess.PAWN: PST_PAWN,
    chess.KNIGHT: PST_KNIGHT,
    chess.BISHOP: PST_BISHOP,
    chess.ROOK: PST_ROOK,
    chess.QUEEN: PST_QUEEN,
    chess.KING: PST_KING_MG,
}


TTEntry = Tuple[int, int, int, Optional[chess.Move]]  # depth, flag, score, move
TT_EXACT, TT_ALPHA, TT_BETA = 0, 1, 2


def mvv_lva(board: chess.Board, move: chess.Move) -> int:
    victim = board.piece_type_at(move.to_square)
    attacker = board.piece_type_at(move.from_square)
    if victim is None or attacker is None:
        return 0
    return PIECE_VALUES[victim] * 10 - PIECE_VALUES[attacker]


def eval_material(board: chess.Board) -> int:
    score = 0
    for piece_type in PIECE_VALUES:
        score += PIECE_VALUES[piece_type] * (
            len(board.pieces(piece_type, chess.WHITE))
            - len(board.pieces(piece_type, chess.BLACK))
        )
    return score


def eval_pst(board: chess.Board) -> int:
    score = 0
    for piece_type, table in PST.items():
        for sq in board.pieces(piece_type, chess.WHITE):
            score += table[sq]
        for sq in board.pieces(piece_type, chess.BLACK):
            score -= table[chess.square_mirror(sq)]
    return score


def evaluate(board: chess.Board) -> int:
    # Terminal states
    if board.is_checkmate():
        return -100000 if board.turn else 100000
    if board.is_stalemate() or board.is_insufficient_material() or board.can_claim_draw():
        return 0

    score = 0
    score += eval_material(board)
    score += eval_pst(board)

    # Mobility light bonus
    my_moves = board.legal_moves.count()
    board.turn = not board.turn
    opp_moves = board.legal_moves.count()
    board.turn = not board.turn
    score += (my_moves - opp_moves)

    return score if board.turn == chess.WHITE else -score


@dataclass
class SearchStats:
    nodes: int = 0
    qnodes: int = 0
    tthits: int = 0
    depth: int = 0


class Engine:
    def __init__(self):
        self.tt: Dict[int, TTEntry] = {}
        self.time_up = False
        self.stats = SearchStats()

    def choose_move(
        self,
        board: chess.Board,
        max_depth: int = 4,
        time_limit: Optional[float] = None,
    ) -> chess.Move:
        start = time.time()
        deadline = start + time_limit if time_limit else None
        self.time_up = False
        self.stats = SearchStats()

        best_move: Optional[chess.Move] = None
        best_score = -math.inf
        for depth in range(1, max_depth + 1):
            self.stats.depth = depth
            score, move = self._iterative_deepening(board, depth, deadline)
            if move is not None:
                best_move = move
                best_score = score
            if self.time_up:
                break
        if best_move is None:
            # Fallback: first legal move
            best_move = next(iter(board.legal_moves))
        return best_move

    # Internal
    def _iterative_deepening(
        self, board: chess.Board, depth: int, deadline: Optional[float]
    ) -> Tuple[int, Optional[chess.Move]]:
        alpha, beta = -1000000, 1000000
        best_move = None
        best_score = -math.inf

        # Hash move ordering across iterations
        hash_move = self._tt_move(board)
        moves = list(board.legal_moves)
        moves = self._order_moves(board, moves, hash_move)

        for i, move in enumerate(moves):
            if deadline and time.time() > deadline:
                self.time_up = True
                break
            board.push(move)
            score = -self._alphabeta(board, depth - 1, -beta, -alpha, deadline)
            board.pop()
            if score > best_score:
                best_score = score
                best_move = move
            if score > alpha:
                alpha = score
            if alpha >= beta:
                break

        return best_score, best_move

    def _alphabeta(
        self,
        board: chess.Board,
        depth: int,
        alpha: int,
        beta: int,
        deadline: Optional[float],
    ) -> int:
        if deadline and time.time() > deadline:
            self.time_up = True
            return evaluate(board)

        self.stats.nodes += 1

        key = board.transposition_key()
        tt_hit = self.tt.get(key)
        if tt_hit and tt_hit[0] >= depth:
            self.stats.tthits += 1
            _depth, flag, val, _move = tt_hit
            if flag == TT_EXACT:
                return val
            if flag == TT_ALPHA and val <= alpha:
                return val
            if flag == TT_BETA and val >= beta:
                return val

        if depth <= 0:
            return self._quiescence(board, alpha, beta, deadline)

        if board.is_game_over():
            return evaluate(board)

        best_val = -1000000
        best_move = None

        hash_move = tt_hit[3] if tt_hit else None
        moves = list(board.legal_moves)
        moves = self._order_moves(board, moves, hash_move)

        orig_alpha = alpha
        for move in moves:
            board.push(move)
            val = -self._alphabeta(board, depth - 1, -beta, -alpha, deadline)
            board.pop()
            if val > best_val:
                best_val = val
                best_move = move
            if best_val > alpha:
                alpha = best_val
            if alpha >= beta:
                break

        # Store in TT
        flag = TT_EXACT
        if best_val <= orig_alpha:
            flag = TT_ALPHA
        elif best_val >= beta:
            flag = TT_BETA
        self.tt[key] = (depth, flag, best_val, best_move)
        return best_val

    def _quiescence(
        self, board: chess.Board, alpha: int, beta: int, deadline: Optional[float]
    ) -> int:
        if deadline and time.time() > deadline:
            self.time_up = True
            return evaluate(board)
        self.stats.qnodes += 1

        stand_pat = evaluate(board)
        if stand_pat >= beta:
            return beta
        if alpha < stand_pat:
            alpha = stand_pat

        # Consider only captures
        moves = list(board.generate_legal_captures())
        moves.sort(key=lambda m: mvv_lva(board, m), reverse=True)
        for move in moves:
            board.push(move)
            score = -self._quiescence(board, -beta, -alpha, deadline)
            board.pop()
            if score >= beta:
                return beta
            if score > alpha:
                alpha = score
        return alpha

    def _order_moves(
        self, board: chess.Board, moves: list[chess.Move], hash_move: Optional[chess.Move]
    ) -> list[chess.Move]:
        def score(m: chess.Move) -> int:
            if m == hash_move:
                return 1_000_000
            s = 0
            if board.is_capture(m):
                s += 100_000 + mvv_lva(board, m)
            if m.promotion:
                s += 50_000 + (PIECE_VALUES.get(m.promotion, 0))
            try:
                if board.gives_check(m):
                    s += 10_000
            except Exception:
                pass
            return s

        return sorted(moves, key=score, reverse=True)

    def _tt_move(self, board: chess.Board) -> Optional[chess.Move]:
        entry = self.tt.get(board.transposition_key())
        return entry[3] if entry else None
