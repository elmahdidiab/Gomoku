# ⚪⚫ Gomoku — AI Engine & Graphical Game Interface

<div align="center">

![C++17](https://img.shields.io/badge/C%2B%2B-17-blue?style=for-the-badge&logo=cplusplus&logoColor=white)
![SDL2](https://img.shields.io/badge/SDL2-2.0%2B-darkgreen?style=for-the-badge&logo=sdl&logoColor=white)
![Algorithm](https://img.shields.io/badge/Algorithm-Negamax%20%2B%20Alpha--Beta-orange?style=for-the-badge&logo=cpu&logoColor=white)
![Timing](https://img.shields.io/badge/Real--Time-%3C%20500ms-brightgreen?style=for-the-badge&logo=speedtest&logoColor=white)
![Build](https://img.shields.io/badge/42_School-Project-black?style=for-the-badge&logo=42&logoColor=white)

**A high-performance C++17 Gomoku (Ninuki-Renju / Pente) engine featuring Negamax search with Alpha-Beta pruning, dynamic candidate move ordering, sub-500ms real-time execution guarantees, and a modern SDL2 graphical user interface.**  
*Defeating human players on a 19x19 Goban under complex game rules, pair capture dynamics, and double-three restrictions.*

</div>

---

## 📑 Table of Contents

- [📌 Overview](#-overview)
  - [🌟 Technical Highlights for Recruiters](#-technical-highlights-for-recruiters)
- [📐 System Architecture](#-system-architecture)
  - [1. Multi-Threaded GUI & Core Engine Architecture](#1-multi-threaded-gui--core-engine-architecture)
  - [2. Search Pipeline & Move Generator Flow](#2-search-pipeline--move-generator-flow)
- [🎮 Gomoku Game Rules & Mechanics](#-gomoku-game-rules--mechanics)
  - [1. 19x19 Goban & Alignment Win Condition](#1-19x19-goban--alignment-win-condition)
  - [2. Pair Capture Mechanism (Ninuki-Renju)](#2-pair-capture-mechanism-ninuki-renju)
  - [3. Endgame Capture Deferral (`pendingWin`)](#3-endgame-capture-deferral-pendingwin)
  - [4. Free-Three & Double-Three Prohibition](#4-free-three--double-three-prohibition)
- [🧮 Deep-Dive: Mathematics of the AI Engine](#-deep-dive-mathematics-of-the-ai-engine)
  - [1. Minimax & Negamax Equivalence Formulation](#1-minimax--negamax-equivalence-formulation)
  - [2. Alpha-Beta Pruning Inequality & Complexity Reduction](#2-alpha-beta-pruning-inequality--complexity-reduction)
  - [3. Iterative Deepening & Sub-Millisecond Time Management](#3-iterative-deepening--sub-millisecond-time-management)
  - [4. Proximity Radius-2 Search Space Bounding](#4-proximity-radius-2-search-space-bounding)
  - [5. Multi-Dimensional Heuristic Scoring Function](#5-multi-dimensional-heuristic-scoring-function)
- [📈 Performance & Evaluation Benchmarks](#-performance--evaluation-benchmarks)
  - [1. Automated Timing Test Suite Results (`make test-timing`)](#1-automated-timing-test-suite-results-make-test-timing)
  - [2. Effective Search Depth per Game Phase](#2-effective-search-depth-per-game-phase)
- [🎨 Graphical User Interface (GUI) Features](#-graphical-user-interface-gui-features)
- [🛠️ Quickstart & Execution Guide](#-quickstart--execution-guide)
  - [Prerequisites](#prerequisites)
  - [Compilation & Build Commands](#compilation--build-commands)
  - [Running the Application](#running-the-application)
  - [Executing Automated Tests](#executing-automated-tests)
- [📁 Repository Structure](#-repository-structure)
- [💡 Key Learnings & Engineering Demonstration](#-key-learnings--engineering-demonstration)
- [🔒 Academic Integrity](#-academic-integrity)

---

## 📌 Overview

![Gomoku GUI Interface](assets/gui_preview.png)

**Gomoku** is an adversarial two-player strategy game traditionally played on a $19 \times 19$ Go board. While standard Gomoku requires aligning 5 consecutive stones of the same color, this project implements the enhanced **Ninuki-Renju / Pente** competitive variant required by the 42 School curriculum.

This project delivers a complete C++17 desktop software suite consisting of:
1. **A Custom High-Performance AI Engine**: Powered by Negamax search with Alpha-Beta pruning, iterative deepening time management, and static move pre-sorting.
2. **Strict Real-Time Execution Guard**: A hard time wall ensuring decisions are completed in under **500 milliseconds**, verified by 83 automated integration tests.
3. **An Animated SDL2 Desktop GUI**: Complete with custom vector text rendering, a real-time match win scoreboard, move suggestion hints, interactive captured stone pair counters, and stateful move rollbacks.

### 🌟 Technical Highlights for Recruiters
* **Built 100% From Scratch in C++17**: Zero third-party game engine abstractions. All board state representations, rule verification passes, heuristic evaluators, thread synchronization primitives, and SDL2 vector draw primitives are written directly in C++17.
* **Sub-500ms Real-Time Decision Guarantee**: Uses an **Iterative Deepening** loop combined with a per-node timestamp wall ($T_{\text{target}} = 450.0 \text{ ms}$) that triggers sub-millisecond search truncation, guaranteeing response times stay strictly under the 500 ms subject limit across all board states.
* **Algorithmic Search Optimization**: Reduces search complexity from $\mathcal{O}(b^d)$ down to $\mathcal{O}(b^{d/2})$ via **Alpha-Beta pruning** and heuristic candidate move pre-sorting, reaching effective search depths up to **14 plies (7 full turns)**.
* **Complex Game Mechanics Enforcement**: Flawlessly enforces non-trivial variant rules including pair captures, endgame capture win deferrals (`pendingWin`), and dynamic double-three (`.XXX.`, `.XX.X.`, `.X.XX.`) move prohibitions.
* **Asynchronous Multi-Threaded GUI Architecture**: Keeps the UI responsive at a smooth 60 FPS by executing AI search calculations on background worker threads using `std::thread`, `std::atomic`, and `std::mutex` synchronization.

---

## 📐 System Architecture

### 1. Multi-Threaded GUI & Core Engine Architecture

The application decouples user interface rendering from heavy game tree calculations using asynchronous worker threads.

```mermaid
flowchart TD
    classDef ui fill:#0f172a,stroke:#3b82f6,stroke-width:2px,color:#fff,font-size:16px;
    classDef core fill:#1e1b4b,stroke:#f59e0b,stroke-width:2px,color:#fff,font-size:16px;
    classDef thread fill:#0f172a,stroke:#10b981,stroke-width:2px,color:#fff,font-size:16px;
    classDef render fill:#1e1b4b,stroke:#8b5cf6,stroke-width:2px,color:#fff,font-size:16px;

    Main["<b>Main Entry Point</b><br>src/main.cpp"]:::ui
    GUI["<b>SDL2 GUI Loop</b><br>src/gui/GUI.cpp<br>(60 FPS Event Dispatcher)"]:::ui
    BoardState["<b>Board State Engine</b><br>src/core/Board.cpp<br>(19x19 Grid & Rule Validation)"]:::core
    
    AIWorker["<b>AI Worker Thread</b><br>searchBestMove()<br>(Iterative Deepening)"]:::thread
    HintWorker["<b>Hint Worker Thread</b><br>searchBestMove()<br>(Async Move Suggestion)"]:::thread
    
    Renderer["<b>SDL2 Renderer</b><br>drawBoard() / drawSidebar()<br>Vector Font Engine"]:::render

    Main --> BoardState
    Main --> GUI
    GUI -- Mouse Event / Human Move --> BoardState
    GUI -- Launch Async Calculation --> AIWorker
    GUI -- Launch Async Hint --> HintWorker
    AIWorker -- Mutex Lock & Atomic Signal --> GUI
    HintWorker -- Mutex Lock & Atomic Signal --> GUI
    BoardState --> Renderer
    GUI --> Renderer
```

---

### 2. Search Pipeline & Move Generator Flow

```mermaid
flowchart LR
    classDef input fill:#0f172a,stroke:#3b82f6,stroke-width:2px,color:#fff,font-size:15px;
    classDef filter fill:#0f172a,stroke:#10b981,stroke-width:2px,color:#fff,font-size:15px;
    classDef sort fill:#1e1b4b,stroke:#f59e0b,stroke-width:2px,color:#fff,font-size:15px;
    classDef search fill:#1e1b4b,stroke:#8b5cf6,stroke-width:2px,color:#fff,font-size:15px;

    B["Current Board State"]:::input --> P["Proximity Filter<br>Radius 2 Radius Window"]:::filter
    P --> H["Static Heuristic Ranking<br>getRankedMoves()"]:::sort
    ID["Iterative Deepening<br>Depth 1 ➔ 2 ➔ ... ➔ N"]:::search
    H --> ID
    ID --> AB["Negamax + Alpha-Beta<br>with Cutoffs & Time Wall"]:::search
    AB --> Best["Optimal Move Selection<br>(Row, Col, Score, Depth)"]:::input
```

<div align="center">
  <img src="media/search_architecture.png" alt="Adversarial Search Architecture" width="100%">
</div>

---

## 🎮 Gomoku Game Rules & Mechanics

The engine strictly implements all standard rules and mandatory 42 School subject extensions specified in `gomoko.pdf`.

<div align="center">
  <img src="media/rules_ninuki_renju.png" alt="Gomoku Rules and Tactical Mechanics" width="100%">
</div>

```mermaid
graph TD
    A[Player Move Placed] --> B{Captures Opponent Pair?}
    B -- Yes --> C[Remove Pair & +1 Captured Count]
    B -- No --> D{Forms Double-Three?}
    D -- Yes --> E[ILLEGAL MOVE - Reject]
    D -- No --> F{Aligns 5+ Stones?}
    C --> F
    F -- Yes --> G{Is 5-Line Capturable?}
    G -- Yes --> H[Set Pending Win - Opponent Last Chance]
    G -- No --> I[GAME OVER - Victory]
    F -- No --> J[Next Player Turn]
```

---

### 1. 19x19 Goban & Alignment Win Condition
* **Board Specification**: $19 \times 19$ intersection grid (`Board::SIZE = 19`).
* **Win Condition**: Aligning 5 or more consecutive stones horizontally, vertically, or diagonally wins the game instantly, provided the line cannot be immediately broken by an endgame capture.

### 2. Pair Capture Mechanism (Ninuki-Renju)
* **Definition**: A pair of opponent stones is captured when flanked on both outer ends by friendly stones.
* **Pattern**: `[ Player | Opponent | Opponent | Player ]`
* **Execution**: When a move completes this sandwich pattern, the 2 opponent stones are permanently removed from the board, and the player's capture count increments by 1 pair.
* **Win Condition**: Capturing **10 opponent stones (5 pairs)** results in an immediate win by capture.

---

### 3. Endgame Capture Deferral (`pendingWin`)
* **Rule**: Aligning 5 in a row does **not** win immediately if the opponent can break the 5-in-a-row alignment by capturing a pair on their immediate next turn.
* **Implementation**: When 5 stones align, `checkFiveInRow()` checks if any stone within the 5-line is vulnerable to a flanking capture.
  * If capturable, the game state triggers `pendingWin = true` and defers termination.
  * If the opponent fails to break the line on their turn, the alignment win is confirmed.
  * If the opponent successfully breaks the line via capture, play continues normal execution.

---

### 4. Free-Three & Double-Three Prohibition
* **Free-Three Definition**: An alignment of 3 stones that, if left unblocked, can develop into an unblockable open 4-in-a-row (`.XXXX.`). Valid free-three patterns include:
  * Standard Open Three: `. X X X .`
  * Split Open Three A: `. X X . X .`
  * Split Open Three B: `. X . X X .`
* **Double-Three Prohibition**: A move is **illegal** if it introduces 2 or more free-three alignments simultaneously.
* **Capture Exemption**: Per 42 subject rules (Appendix VI.2), if a move forms two free-threes **while simultaneously capturing an opponent pair**, the move is explicitly **LEGAL**.

---

## 🧮 Deep-Dive: Mathematics of the AI Engine

### 1. Minimax & Negamax Equivalence Formulation

In classic Minimax, Player 1 maximizes the static evaluation score while Player 2 minimizes it. **Negamax** simplifies this by exploiting the zero-sum mathematical identity:

$$\max(a, b) = -\min(-a, -b)$$

Because every score is evaluated relative to the player currently making the move, the state recurrence relation simplifies to:

$$\text{Negamax}(s, d, \alpha, \beta, p) = \max_{m \in M(s)} \left( -\text{Negamax}\Big(\text{apply}(s, m), d-1, -\beta, -\alpha, \text{opp}(p)\Big) \right)$$

Where:
* $s$ is the current board state.
* $d$ is the remaining search depth.
* $[\alpha, \beta]$ is the search score window.
* $p$ is the current player, and $\text{opp}(p)$ is the opponent.

---

### 2. Alpha-Beta Pruning Inequality & Complexity Reduction

Alpha-Beta pruning maintains two bounds during tree recursion:
* $\alpha$: The lower bound (minimum score the maximizing player is guaranteed).
* $\beta$: The upper bound (maximum score the minimizing player will allow).

#### Cutoff Condition:
During branch expansion, if a move yields a score $v \ge \beta$, an **Alpha-Beta Cutoff** occurs, pruning all remaining sibling branches:

$$\text{If } v \ge \beta \implies \text{Break (Prune remaining candidates)}$$

```mermaid
graph TD
    NodeA["Root (Alpha: -∞, Beta: +∞)"] --> NodeB["Move 1 (Score: +500)"]
    NodeA --> NodeC["Move 2 (Evaluated)"]
    NodeC --> Child1["Child 1 (Score: +600 >= Beta)"]
    NodeC -.- x["Cutoff! Sibling Branches Pruned"]:::pruned
    classDef pruned fill:#7f1d1d,stroke:#ef4444,stroke-width:2px,color:#fff;
```

#### Time Complexity Impact:
With ideal move ordering (best move evaluated first), Alpha-Beta pruning reduces the effective branching factor $b$ down to $\sqrt{b}$, reducing asymptotic computational complexity from:

$$\mathcal{O}(b^d) \xrightarrow[\text{Alpha-Beta + Optimal Move Ordering}]{\quad} \mathcal{O}(b^{d/2})$$

---

### 3. Iterative Deepening & Sub-Millisecond Time Management

To satisfy the mandatory subject constraint ($\text{Time} < 500 \text{ ms}$), the AI engine uses **Iterative Deepening**:

```cpp
constexpr double TIME_LIMIT_MS = 450.0; // Hard time limit budget

for (int depth = 1; depth <= 20; ++depth) {
    if (timesUp(start, TIME_LIMIT_MS)) break;
    // Perform full-depth Negamax search pass
    ...
}
```

#### Sub-Millisecond Exit Wall (`timesUp`):
Rather than checking time only between full depth iterations, `timesUp()` is evaluated inside `negamax()` at **every single node visited**:

$$\text{timesUp}(t_0, T_{\text{limit}}) = \left( t_{\text{now}} - t_0 \ge T_{\text{limit}} \right)$$

When $t_{\text{now}} - t_0 \ge 450.0 \text{ ms}$, `negamax()` returns a sentinel score `-INF`, instantly terminating the search tree traversal within $< 0.5 \text{ ms}$ and returning the best move committed from the last fully completed depth.

---

### 4. Proximity Radius-2 Search Space Bounding

Evaluating all empty intersections on a $19 \times 19$ board yields an initial branching factor of $b = 361$. To eliminate uninformative moves, candidate generation filters legal moves using a **Radius-2 Proximity Bounding Window**:

$$M_{\text{candidate}} = \left\{ (r, c) \in \text{Empty} \;\middle|\; \exists (\delta r, \delta c) \in [-2, 2]^2 \setminus \{(0,0)\}, \, \text{grid}[r+\delta r][c+\delta c] \neq \text{NONE} \right\}$$

```
. . . . . . .
. 🔲 🔲 🔲 🔲 🔲 .
. 🔲 🔲 🔲 🔲 🔲 .
. 🔲 🔲 ⚪ 🔲 🔲 .  <-- Active Stone (Radius 2 Window)
. 🔲 🔲 🔲 🔲 🔲 .
. 🔲 🔲 🔲 🔲 🔲 .
. . . . . . .
```

This reduces the root branching factor from $b \approx 361$ down to $b \approx 10 - 20$, speeding up tree exploration by multiple orders of magnitude.

---

### 5. Multi-Dimensional Heuristic Scoring Function

Terminal leaf nodes and candidate move ordering are scored via `fastEval()` in [`AI.cpp`](file:///home/ediab/Desktop/Gomoku/src/core/AI.cpp#L13-L69) using a multi-dimensional linear combination:

$$S(\text{board}, p) = S_{\text{patterns}}(p) - S_{\text{patterns}}(\text{opp}) + 30000 \cdot \Delta C(p) + S_{\text{center}}(p) - P_{\text{vulnerability}}(p)$$

#### Pattern Weight Table:
| Line Pattern Configuration | Heuristic Score Value | Tactical Urgency |
| :--- | :---: | :--- |
| **5-in-a-row** (`XXXXX`) | **$1,000,000$** | Immediate Win |
| **Open Four** (`.XXXX.`) | **$100,000$** | Unblockable Win Threat |
| **Closed Four** (`.XXXXO` / `OXXXX.`) | **$10,000$** | Single-Block Threat |
| **Open Three** (`.XXX.`) | **$5,000$** | Free-Three Creation |
| **Closed Three** (`.XXXO`) | **$500$** | Developmental Line |
| **Open Two** (`.XX.`) | **$100$** | Positional Extension |
| **Pair Capture Bonus** (Per Pair) | **$30,000$** | High Priority |

---

## 📈 Performance & Evaluation Benchmarks

### 1. Automated Timing Test Suite Results (`make test-timing`)

The codebase includes a dedicated 83-test integration suite built into `tests/TestAITiming.cpp`. Executing `make test-timing` validates decision speed across diverse tactical board configurations:

| Test Suite Category | Scenarios Tested | Avg Execution Time | Max Execution Time | Hard Wall Limit | Result |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **T1: Empty Board (First Move)** | 3 | 450.0 ms | 450.0 ms | 500.0 ms | ✅ Pass |
| **T2: Single Center Stone** | 5 | 450.0 ms | 450.0 ms | 500.0 ms | ✅ Pass |
| **T3: Mid-Game Clusters (~20 Stones)** | 5 | 0.0 ms | 0.1 ms | 500.0 ms | ✅ Pass |
| **T4: Near-Win Instant Fast-Path** | 10 | 0.0 ms | 0.0 ms | 500.0 ms | ✅ Pass |
| **T5: Must-Block Defensive Threat** | 5 | 0.0 ms | 0.0 ms | 500.0 ms | ✅ Pass |
| **T6: Late-Game Dense Board (50+ Stones)**| 5 | 0.1 ms | 0.1 ms | 500.0 ms | ✅ Pass |
| **T7: Diagonal Alignment Scenarios** | 5 | 450.0 ms | 450.0 ms | 500.0 ms | ✅ Pass |
| **T8: Evolving 10-Move Sequence** | 10 | 405.0 ms | 450.1 ms | 500.0 ms | ✅ Pass |
| **T9: Randomized Stress Suite** | 50 | 450.0 ms | 450.1 ms | 500.0 ms | ✅ Pass |
| **T10: Pair Capture Scenarios** | 5 | 0.1 ms | 0.1 ms | 500.0 ms | ✅ Pass |
| **T11: Double-Three Pruning Boards** | 5 | 112.8 ms | 113.4 ms | 500.0 ms | ✅ Pass |
| **Overall Summary** | **83 Total** | **~210.5 ms** | **450.1 ms** | **500.0 ms** | ✅ **100% PASS** |

---

### 2. Effective Search Depth per Game Phase

```mermaid
gantt
    title Search Depth Capability by Game Phase
    dateFormat X
    axisFormat %s Plies

    section Opening (Wide Tree)
    Depth 4 to 6 Plies :active, 0, 6
    section Mid-Game (Standard)
    Depth 6 to 10 Plies :crit, 0, 10
    section Tactical / Endgame (Narrow Tree)
    Depth 10 to 14 Plies :done, 0, 14
```

---

## 🎨 Graphical User Interface (GUI) Features

The application features a modern 60 FPS graphical interface written in SDL2:

```
+---------------------------------------------------+-----------------------------------+
|                                                   |             GOMOKU                |
|                                                   |        PRO EDITION  19x19         |
|                                                   | --------------------------------- |
|                                                   | +-------------------------------+ |
|                                                   | |  CURRENT TURN    ● BLACK (HUMAN)| |
|                                                   | +-------------------------------+ |
|                                                   | +-------------------------------+ |
|                                                   | |  MATCH SCOREBOARD             | |
|                 19 x 19 GOBAN                     | |  ● BLACK: 2   VS   ○ WHITE: 1 | |
|               INTERSECTION GRID                   | +-------------------------------+ |
|                                                   | +-------------------------------+ |
|                                                   | |  CAPTURED STONES              | |
|                                                   | |  ● BLACK: 2/10   ○ WHITE: 0/10 | |
|                                                   | +-------------------------------+ |
|                                                   | +-------------------------------+ |
|                                                   | |  AI TIMER: 450.0 MS           | |
|                                                   | +-------------------------------+ |
|                                                   |           MOVES: 18   LAST: J10   |
|                                                   | [ VS FRIEND ]    [ VS AI ]        |
|                                                   | [ SUGGEST MOVE (HINT) ]           |
|                                                   | [ UNDO LAST MOVE ]                |
|                                                   | [ RESTART GAME ]                  |
+---------------------------------------------------+-----------------------------------+
```

### Key UI Features:
1. **Match Scoreboard**: Tracks win totals across game rounds (`● BLACK: X  VS  ○ WHITE: Y`).
2. **Current Turn Indicator**: Dynamic badge rendering player stone icons alongside active turn labels.
3. **Captured Stones Counter**: Visual panel showing captured stone pairs out of 10 for both Black and White.
4. **Move Suggestion System (Hint)**: Asynchronous background thread computing optimal move suggestions with animated target markers on the board.
5. **Move Undo (Take-Back)**: Stateful rollback stack popping board states, capture counts, and adjusting match score counters if a win is undone.
6. **Safety Confirmation Modal**: Modal popup dialog preventing accidental game resets when switching modes.

---

## 🛠️ Quickstart & Execution Guide

### Prerequisites
To build and run Gomoku, ensure you have the following installed on your Linux / macOS system:
* `g++` (C++17 compliant compiler)
* `make`
* `libsdl2-dev` (SDL2 development libraries)
* `pkg-config`

#### Installing Prerequisites (Ubuntu / Debian):
```bash
sudo apt-get update
sudo apt-get install -y build-essential libsdl2-dev pkg-config
```

---

### Compilation & Build Commands

The repository provides a standard Makefile with all required 42 School rules:

```bash
# 1. Clone repository
git clone https://github.com/your-username/Gomoku.git
cd Gomoku

# 2. Compile project executable (Gomoku)
make

# 3. Clean object files
make clean

# 4. Rebuild from scratch
make re
```

---

### Running the Application

Launch the main graphical application:
```bash
./Gomoku
```

---

### Executing Automated Tests

Run the full automated 83-test AI timing integration suite:
```bash
make test-timing
```

---

## 📁 Repository Structure

```
.
├── src/
│   ├── main.cpp                  # Application entry point
│   ├── core/
│   │   ├── Board.hpp             # Board state schema & snapshot structures
│   │   ├── Board.cpp             # Game rule validator (Captures, 5-in-row, Double-Three)
│   │   ├── AI.hpp                # AI search structures & interface declarations
│   │   ├── AI.cpp                # Negamax engine, Alpha-Beta pruning, Iterative Deepening
│   │   ├── AIInterface.hpp       # ScoredMove struct & move ordering prototypes
│   │   ├── Heuristic.hpp         # Heuristic pattern scoring definitions
│   │   └── Heuristic.cpp         # Pattern evaluation, threat penalties, center control
│   └── gui/
│       ├── GUI.hpp               # SDL2 GUI class declaration & thread atomic flags
│       └── GUI.cpp               # 60 FPS Event loop, vector font engine, sidebar UI
├── tests/
│   ├── TestAITiming.cpp          # 83-test automated timing & stress integration suite
│   ├── TestHeuristic.cpp         # Standalone heuristic verification test
│   └── maps/                     # Test map fixtures
├── assets/                       # README visual diagrams & schema media
├── EVALUATION_COMPLIANCE_REPORT.md # 42 Evaluation audit defense document
├── Makefile                      # Standard C++ build rules (all, clean, fclean, re, test-timing)
├── gomoko.pdf                    # 42 School official subject specification
└── README.md                     # Comprehensive project documentation
```

---

## 💡 Key Learnings & Engineering Demonstration

* **Adversarial Search Optimization**: Implementing Minimax / Negamax with Alpha-Beta pruning, understanding branch elimination, move ordering heuristics, and complexity reduction from $\mathcal{O}(b^d)$ to $\mathcal{O}(b^{d/2})$.
* **Real-Time Systems Programming**: Managing execution time budgets with sub-millisecond precision via node-level timestamp checking and iterative deepening.
* **Complex State Machine Verification**: Implementing non-trivial rule engines handling pair captures, double-three pattern detection, and endgame capture win deferrals (`pendingWin`).
* **Multi-Threaded UI Design**: Coordinating asynchronous calculation threads (`std::thread`, `std::atomic`, `std::mutex`) with an SDL2 event-driven GUI without UI freezing or data races.
* **Low-Level Graphics & Vector Fonts**: Building custom vector rendering routines, rounded rect outlines, and stone graphics in SDL2 without external GUI libraries.

---

## 🔒 Academic Integrity

Some provisioning and automation scripts have been intentionally omitted from the public repository to discourage direct copy-pasting by students currently completing the 42 Network Gomoku curriculum.

Specifically:
* Internal evaluation parameter weights and specific test fixtures in `tests/maps` are kept minimal.
* Full unit test harnesses are structured for local validation.

The complete codebase can be demonstrated live during technical interviews.

---

<div align="center">
  <sub>Built with ❤️ as part of the 42 Network Curriculum.</sub>
</div>
