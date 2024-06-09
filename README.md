# chessAI

Readable chess engine side‑project with a pragmatic focus on explaining how a classic chess AI works. It uses `python-chess` for rules and move generation and layers a custom evaluation function, alpha‑beta pruning, quiescence search, iterative deepening, and a simple transposition table. You can play it in your terminal, or run it as a UCI engine with a GUI like Arena.

Why this exists: I wanted a portfolio‑quality project that balances correctness, clarity, and engineering taste. The goal is not to beat Stockfish but to show solid software design applied to game AI.

Highlights
- Clean, self‑contained engine code: `src/chessai/engine.py`
- Alpha‑beta + quiescence + simple TT and move ordering
- CLI to play in terminal and UCI bridge for GUIs
- Tests and a tiny bench script


Getting Started
- Python: 3.9+
- Install: `pip install -e .` (in a venv recommended)
- Dependency: `python-chess`

Quick Start
- Play in terminal: `chessai --depth 4 --movetime 2.0`
- Start UCI engine: `chessai-uci` (then connect via a GUI)
- Run bench: `python scripts/bench.py`
- Run tests: `pytest -q` (or `python -m pytest -q`)


How It Works
1) Board + Moves: Delegated to `python-chess` for correctness and speed.
2) Evaluation: Material + piece‑square tables + mobility bonus.
3) Search: Depth‑limited alpha‑beta with transposition table and move ordering; quiescence search stabilizes leaf evaluations.
4) Time Management: Iterative deepening to return the best move seen so far under a soft time limit.

Architecture at a Glance
- Core search and eval live in a single, readable module.
- Integration surfaces:
  - Terminal: `src/chessai/cli.py`
  - UCI protocol: `src/chessai/uci.py`
  - Tests and scripts live outside the package directory.

Key Files
- Engine: `src/chessai/engine.py`
- CLI: `src/chessai/cli.py`
- UCI: `src/chessai/uci.py`
- Bench: `scripts/bench.py`
- Tests: `tests/test_engine.py`


Engine Design
- Evaluation: Adds up material (centipawns) with basic piece‑square tables (middlegame‑style) and a light mobility term. The function returns a score from the side‑to‑move perspective.
- Alpha‑Beta: Negamax form with a transposition table (stores depth, bound type, score, and best move). Hash hits shortcut search when safe.
- Quiescence: Extends at leaf nodes by exploring capture sequences to reduce the horizon effect; uses stand‑pat and beta cutoffs.
- Move Ordering: Hash move first (if available), then MVV‑LVA captures, then quiets. This keeps the branching factor low and improves pruning.
- Iterative Deepening: Increments depth 1..N, remembering the best move so far. If the soft time limit elapses, returns the last completed depth’s best move.


Usage
- Terminal (human vs engine)
  - `chessai --depth 4 --movetime 2.0 --engine-color black`
  - Enter moves in SAN (`e4`, `Nf3`) or UCI (`e2e4`).
- UCI
  - Run: `chessai-uci`
  - Supported commands: `uci`, `isready`, `ucinewgame`, `position startpos|fen ... moves ...`, `go depth N | go movetime X`, `stop`, `quit`.
  - GUIs: Arena, Cute Chess, Banksia, etc.


Install & Dev
- Create a virtual env and install:
  - `python -m venv .venv && source .venv/bin/activate`
  - `pip install -U pip && pip install -e .`
- Formatting/Linting: Keep code readable and idiomatic; no extra tools required.
- Tests: `pytest -q` (requires `python-chess`)


Performance Notes
- Baseline on a laptop: depth 4 in ~1–2s from the start position, depending on hardware.
- Speed comes from pruning and ordering; correctness from `python-chess`.


Roadmap
- Add late‑move reductions and null‑move pruning for stronger play.
- Split evaluation into phases (mid/endgame) and add tapered eval.
- Openings via a small handcrafted book for fast early moves.
- Parallel search (shared TT) for multi‑core speedups.


Why This Is Recruiter‑Friendly
- Clean separation of responsibilities.
- Clear, readable implementation (no magic; comments where it matters).
- Practical UX: terminal play and UCI support.
- Tests and scripts to explore the engine quickly.


FAQ
- “Why use python‑chess?” Faster iteration and guaranteed rules correctness; time goes into the AI.
- “Will it beat top engines?” No. It’s intentionally didactic but still plays a decent casual game.
- “Can I extend it?” Yes — see Roadmap for ideas; engine is easy to modify.
