import chess

from chessai.engine import Engine


def test_engine_returns_legal_move_startpos():
    board = chess.Board()
    eng = Engine()
    mv = eng.choose_move(board, max_depth=2, time_limit=0.5)
    assert mv in board.legal_moves


def test_engine_handles_mate_in_one():
    # Scholar's mate threatened; engine should play something legal without crashing
    board = chess.Board()
    board.push_san("e4")
    board.push_san("e5")
    board.push_san("Bc4")
    board.push_san("Nc6")
    board.push_san("Qh5")
    eng = Engine()
    mv = eng.choose_move(board, max_depth=3, time_limit=0.5)
    assert mv in board.legal_moves

