# ⚪⚫ Gomoku — C++17 AI Engine & SDL2 GUI

<div align="center">

![C++17](https://img.shields.io/badge/C%2B%2B-17-blue?style=for-the-badge&logo=cplusplus&logoColor=white)
![SDL2](https://img.shields.io/badge/SDL2-2.0%2B-darkgreen?style=for-the-badge&logo=sdl&logoColor=white)
![Algorithm](https://img.shields.io/badge/Algorithm-Negamax%20%2B%20Alpha--Beta-orange?style=for-the-badge&logo=cpu&logoColor=white)
![Timing](https://img.shields.io/badge/Real--Time-%3C%20500ms-brightgreen?style=for-the-badge&logo=speedtest&logoColor=white)
![Build](https://img.shields.io/badge/42_School-Project-black?style=for-the-badge&logo=42&logoColor=white)

**A high-performance C++17 Gomoku (Ninuki-Renju / Pente) engine built from scratch on a 19×19 Goban — solving a 10.2-Trillion-path depth-10 search space in under 500 ms with zero third-party AI frameworks.**

</div>

---

## 📌 Overview

![Gomoku GUI Interface](assets/gui_preview.png)

Built for the 42 School curriculum ([`gomoko.pdf`](gomoko.pdf)), the engine evaluates adversarial game trees across $10^{172}$ board permutations while enforcing strict tournament capture rules and a **< 500 ms real-time move deadline**.

* **100% Pure C++17**: Custom board state machine, heuristic ranker, search engine, and SDL2 vector renderer with zero external UI/font/AI dependencies.
* **99.999% Tree Reduction**: Combines **Negamax + Alpha-Beta pruning** ($\mathcal{O}(b^d) \to \mathcal{O}(b^{d/2})$), **Radius-2 bounding**, and **zero-copy move ordering** to search **10–14+ plies deep** in real time.
* **90× Hot-Path Optimization**: Refactored candidate ranking from ~18,200 board clones/turn (`912 ms`) down to **0 heap copies (`< 10 ms`)** for peak L1/L2 cache locality.
* **60 FPS Multi-Threaded GUI**: Asynchronous AI & Hint worker threads (`std::thread`, `std::atomic`, `std::mutex`) with atomic generation IDs for lock-free cancellation.

---

## 📐 Adversarial Search Pipeline

<div align="center">
  <img src="media/search_architecture.png" alt="Adversarial Search Architecture" width="100%">
</div>

| Stage | Technique | Engineering Impact |
| :--- | :--- | :--- |
| **1. Candidate Filtering** | Chebyshev **Radius-2 Proximity Radar** | Prunes 361 intersections down to **10–20** active tactical squares (95% space cut). |
| **2. Move Pre-Sorting** | Zero-copy `getRankedMoves()` (`< 10 ms`) | Orders deadliest moves first to maximize immediate Alpha-Beta cutoffs; includes a **$0.0\text{ ms}$ fast-path** for immediate wins/blocks (`score >= 900,000`). |
| **3. Tree Search** | **Negamax** ($\max(a,b) = -\min(-a,-b)$) + **Alpha-Beta** ($v \ge \beta$) | Unifies min/max recursion, applies **depth-tiered branch caps** (15 root $\to 8/7/6$ children), and scores terminals as `±(10,000,000 + depth)` to prefer faster wins. |
| **4. Real-Time Guard** | **Iterative Deepening** (`Depth 1 → 20`) + `timesUp()` | Checks clock at **every node** against a **`450.0 ms` hard wall**; propagates an `-INF` abort sentinel in $< 0.5\text{ ms}$ and commits the deepest completed iteration. |

---

## 🧠 Multi-Dimensional Heuristic (`fastEval`)

Evaluates all 4 axes (`{0,1}`, `{1,0}`, `{1,1}`, `{1,-1}`) with **line-start deduplication** (`isDirectionStart()`) in zero board copies:

| Tactical Feature | Weight | Purpose |
| :--- | :---: | :--- |
| **5-in-a-Row** (`XXXXX`) / **Block Opp 5** | `+1,000,000` / `+950,000` | Immediate victory or survival fast-path |
| **Open Four** (`.XXXX.`) / **Block Opp Open 4** | `+100,000` / `+90,000` | Unblockable threat creation or defense |
| **Pair Capture Bonus** (`fastCaptureBonus`) | `+30,000` / pair | Tactical capture priority & win-condition progress |
| **Capture Risk Penalty** (`fastIsCapturableAt`) | `-50,000` | Penalizes moves leaving a stone pair vulnerable to flanking |
| **Closed Four / Open Three / Center Bias** | `+10,000` / `+5,000` / `+25` | Single-block threats, free-threes, and Manhattan center control |

---

## 🎮 Tournament Rules & Systems Architecture

<div align="center">
  <img src="media/all_rules_complete.png" alt="Gomoku All 5 Official Rules" width="100%">
</div>

* **Complete Rule State Machine (`Board`)**: Enforces **5+ alignment wins**, **Ninuki-Renju pair captures** (10 stones = win), **endgame capture deferral (`pendingWin`)** tracking `pendingWinningCells` for a 1-turn break attempt, and **double-three bans** (`.XXX.`, `.XX.X.`, `.X.XX.`) with the official **capture exemption**.
* **Snapshot Rollback & Async UI (`GUI`)**: Uses a `Board::Snapshot` undo stack for instant take-backs, a procedural **vector font engine** & wood-grain Goban renderer, live **AI millisecond timer**, **Hotseat + AI Hint** modes, and **`aiGen` / `hintGen` atomic generation counters** to safely discard stale worker thread results.

---

## 📈 Performance Benchmarks (`TestAITiming`)

| Scenario Category | Scenarios | Avg Time | Max Time | Hard Limit | Result |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Opening & Empty Board** | 8 | 450.0 ms | 450.0 ms | 500.0 ms | ✅ Pass |
| **Mid-Game, Captures & Late-Game** | 20 | < 0.1 ms | 0.1 ms | 500.0 ms | ✅ Pass |
| **Double-Three & Stress Suite** | 55 | ~385.0 ms | 450.1 ms | 500.0 ms | ✅ Pass |
| **Total Automated Suite** | **83** | **~210.5 ms** | **450.1 ms** | **500.0 ms** | ✅ **100% PASS** |

---

## 🛠️ Build & Repository Structure

```bash
# Requires g++ (C++17), make, libsdl2-dev, pkg-config
make && ./Gomoku
```

```text
.
├── Makefile                      # C++17 (-O3) build rules (all, clean, fclean, re)
├── gomoko.pdf                    # 42 School official subject specification
├── assets/gui_preview.png        # Application UI preview
├── media/                        # Architecture & rule diagrams (+ LinkedIn media pack)
└── src/
    ├── main.cpp                  # Application entry point
    ├── core/
    │   ├── Board.hpp / Board.cpp # 19x19 board, pair captures, pendingWin, double-three, snapshots
    │   ├── AI.hpp / AI.cpp       # Negamax, Alpha-Beta, Iterative Deepening, fastEval [omitted]
    │   ├── AIInterface.hpp       # ScoredMove & move ordering contract
    │   └── Heuristic.hpp / .cpp  # Zero-copy pattern evaluator & candidate ranker [omitted]
    └── gui/
        └── GUI.hpp / GUI.cpp     # 60 FPS SDL2 GUI, vector font engine & worker threads
```

---

## 🔒 Academic Integrity

Some core AI implementation files (`src/core/AI.cpp` and `src/core/Heuristic.cpp`) have been intentionally omitted from the public repository to discourage direct reuse of the project by students currently completing the 42 curriculum.

The repository still contains the game rule engine, multi-threaded SDL2 GUI, architecture, header interfaces, build configuration, documentation, and visual diagrams.

The complete implementation can be demonstrated during technical interviews.

---

<div align="center">
  <sub>Built with ❤️ as part of the 42 Network Curriculum.</sub>
</div>

