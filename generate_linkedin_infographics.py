import os
import math
from PIL import Image, ImageDraw, ImageFont

os.makedirs('/Users/mac/GOGO/media', exist_ok=True)

def get_font(size, bold=False, mono=False):
    try:
        if mono:
            return ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', size)
        if bold:
            return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', size)
        return ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', size)
    except Exception:
        return ImageFont.load_default()

# ─────────────────────────────────────────────────────────────────────────────
# 1. TRILLIONS OF POSSIBILITIES INFOGRAPHIC (1200 x 675 - 16:9)
# ─────────────────────────────────────────────────────────────────────────────
def generate_trillions_infographic():
    W, H = 1200, 675
    img = Image.new('RGBA', (W, H), (11, 15, 25, 255))
    draw = ImageDraw.Draw(img)

    # Background subtle grid pattern
    for x in range(0, W, 40):
        draw.line([(x, 0), (x, H)], fill=(18, 24, 40, 255), width=1)
    for y in range(0, H, 40):
        draw.line([(0, y), (W, y)], fill=(18, 24, 40, 255), width=1)

    # Header section
    t_font = get_font(28, bold=True)
    sub_font = get_font(14)
    draw.text((W // 2, 38), "TAMING 10.2 TRILLION COMBINATIONS IN <500ms", fill=(248, 250, 252, 255), font=t_font, anchor="mm")
    draw.text((W // 2, 70), "How algorithmic search optimization prunes 99.999% of Gomoku game-tree complexity", fill=(148, 163, 184, 255), font=sub_font, anchor="mm")

    # Top Metric Banner (3 Stat Cards)
    stat_w = 360
    stat_h = 80
    stats = [
        {"val": "10^172", "lbl": "TOTAL BOARD PERMUTATIONS", "sub": "Vastly exceeds atoms in universe (10^80)", "accent": (245, 158, 11, 255)},
        {"val": "10.2 Trillion", "lbl": "NAIVE TREE PATHS (DEPTH 10)", "sub": "20^10 raw evaluations without pruning", "accent": (239, 68, 68, 255)},
        {"val": "< 450 ms", "lbl": "REAL-TIME HARD EXECUTION WALL", "sub": "Sub-millisecond node-level time cutoff", "accent": (56, 189, 248, 255)},
    ]

    card_y = 100
    for i, s in enumerate(stats):
        cx = 30 + i * (stat_w + 30)
        draw.rounded_rectangle([cx, card_y, cx + stat_w, card_y + stat_h], radius=8, fill=(18, 24, 38, 255), outline=s["accent"], width=2)
        draw.text((cx + 18, card_y + 24), s["val"], fill=s["accent"], font=get_font(22, bold=True))
        draw.text((cx + 18, card_y + 48), s["lbl"], fill=(248, 250, 252, 255), font=get_font(11, bold=True))
        draw.text((cx + 18, card_y + 64), s["sub"], fill=(148, 163, 184, 255), font=get_font(10))

    # Funnel Section: 4-Stage Complexity Reduction
    funnel_y = 205
    funnel_h = 440
    # Left Card: The Problem (Exponential Explosion)
    draw.rounded_rectangle([30, funnel_y, 440, funnel_y + funnel_h], radius=10, fill=(18, 22, 34, 255), outline=(239, 68, 68, 180), width=1)
    draw.text((50, funnel_y + 24), "THE COMBINATORIAL CHALLENGE", fill=(239, 68, 68, 255), font=get_font(14, bold=True))
    draw.text((50, funnel_y + 46), "Why naive Minimax fails on a 19x19 board:", fill=(148, 163, 184, 255), font=get_font(11))

    # Tree graphic illustrating exponential blowup
    prob_lines = [
        "• 19x19 Goban = 361 total intersections",
        "• Initial Branching Factor: b = 361",
        "• Turn 1: 361 possible moves",
        "• Turn 2: 361 x 360 = 129,960 moves",
        "• Turn 3: 46.6 Million moves",
        "• Turn 4: 16.7 Billion moves",
        "• At Depth 10 (Subject Mandatory):",
        "  Naive Search = 10.2 Trillion states!",
        "• Memory consumption: Hundreds of Gigabytes",
        "• Computation time: Several HOURS per move",
        "",
        "RESULT WITHOUT OPTIMIZATION: SYSTEM CRASH"
    ]
    py = funnel_y + 80
    for line in prob_lines:
        col = (239, 68, 68, 255) if "RESULT" in line or "10.2 Trillion" in line else (203, 213, 225, 255)
        f_b = get_font(11, bold=("RESULT" in line or "10.2 Trillion" in line))
        draw.text((50, py), line, fill=col, font=f_b)
        py += 24

    # Right Section: The 4-Stage Optimization Funnel (Engine Pipeline)
    fx = 460
    fw = W - fx - 30
    draw.rounded_rectangle([fx, funnel_y, fx + fw, funnel_y + funnel_h], radius=10, fill=(16, 22, 36, 255), outline=(56, 189, 248, 180), width=1)
    draw.text((fx + 24, funnel_y + 24), "THE 4-STAGE PRUNING FUNNEL (HOW WE BEAT IT)", fill=(56, 189, 248, 255), font=get_font(14, bold=True))
    draw.text((fx + 24, funnel_y + 46), "Eliminating 99.999% of branches through high-performance C++17 algorithms:", fill=(148, 163, 184, 255), font=get_font(11))

    stages = [
        {
            "num": "01",
            "title": "Radius-2 Proximity Candidate Filtering",
            "desc": "Ignores 340+ empty intersections. Restricts search to tactical radius (r <= 2).",
            "metric": "361 -> 15 Moves (95% Cut)",
            "col": (59, 130, 246, 255)
        },
        {
            "num": "02",
            "title": "Zero-Allocation Heuristic Pre-Sorting",
            "desc": "Scores open-4s, split-3s, and flanking captures in <10ms with zero heap allocations.",
            "metric": "Optimal Move Ordering",
            "col": (16, 185, 129, 255)
        },
        {
            "num": "03",
            "title": "Alpha-Beta Cutoff Pruning Inequality",
            "desc": "Eliminates provably inferior subtrees when v >= beta. Cuts branching from b to sqrt(b).",
            "metric": "10 Trillion -> ~80K Nodes",
            "col": (245, 158, 11, 255)
        },
        {
            "num": "04",
            "title": "Iterative Deepening & 450ms Time Wall",
            "desc": "Deepens D1 -> D14. Every single node checks timesUp(). Sub-ms abort on hard wall.",
            "metric": "Guaranteed < 500ms Move",
            "col": (139, 92, 246, 255)
        }
    ]

    sy = funnel_y + 75
    for st in stages:
        draw.rounded_rectangle([fx + 20, sy, fx + fw - 20, sy + 76], radius=8, fill=(22, 29, 48, 255), outline=st["col"], width=1)
        # Num badge
        draw.rounded_rectangle([fx + 30, sy + 15, fx + 72, sy + 61], radius=6, fill=st["col"])
        draw.text((fx + 51, sy + 38), st["num"], fill=(255, 255, 255, 255), font=get_font(15, bold=True), anchor="mm")

        # Title & Desc
        draw.text((fx + 86, sy + 18), st["title"], fill=(248, 250, 252, 255), font=get_font(13, bold=True))
        draw.text((fx + 86, sy + 44), st["desc"], fill=(148, 163, 184, 255), font=get_font(10))

        # Metric pill
        pill_w = 175
        pill_x = fx + fw - 35 - pill_w
        draw.rounded_rectangle([pill_x, sy + 20, pill_x + pill_w, sy + 56], radius=6, fill=(13, 17, 28, 255), outline=st["col"], width=1)
        draw.text((pill_x + pill_w // 2, sy + 38), st["metric"], fill=st["col"], font=get_font(10, bold=True), anchor="mm")

        sy += 85

    img.save('/Users/mac/GOGO/media/linkedin_trillions_infographic.png')
    print("Successfully generated media/linkedin_trillions_infographic.png")

# ─────────────────────────────────────────────────────────────────────────────
# 2. TECHNICAL CONCEPTS & ARCHITECTURE INFOGRAPHIC (1200 x 675 - 16:9)
# ─────────────────────────────────────────────────────────────────────────────
def generate_technical_concepts_infographic():
    W, H = 1200, 675
    img = Image.new('RGBA', (W, H), (10, 14, 24, 255))
    draw = ImageDraw.Draw(img)

    # Subtle grid
    for x in range(0, W, 40):
        draw.line([(x, 0), (x, H)], fill=(16, 22, 38, 255), width=1)
    for y in range(0, H, 40):
        draw.line([(0, y), (W, y)], fill=(16, 22, 38, 255), width=1)

    # Header
    t_font = get_font(28, bold=True)
    sub_font = get_font(14)
    draw.text((W // 2, 38), "GOMOKU AI ENGINE — CORE TECHNICAL CONCEPTS", fill=(248, 250, 252, 255), font=t_font, anchor="mm")
    draw.text((W // 2, 70), "Deep-dive into the algorithms, zero-copy data structures, and multithreading architecture", fill=(148, 163, 184, 255), font=sub_font, anchor="mm")

    # 4 Main Architectural Quadrants / Cards
    card_w = 560
    card_h = 245
    cards = [
        {
            "x": 30, "y": 105,
            "tag": "ALGORITHM 01",
            "title": "Negamax Formulation & Equivalence",
            "accent": (56, 189, 248, 255),
            "math": "max(a, b) = -min(-a, -b)",
            "lines": [
                "• In standard Minimax, Player 1 maximizes while Player 2 minimizes.",
                "• Negamax eliminates code duplication by exploiting zero-sum duality.",
                "• Unified recursive formula: -negamax(child, depth-1, -beta, -alpha)",
                "• Every node maximizes score relative to current moving player.",
                "• Simplifies state tree recursion and enables universal cutoff logic."
            ]
        },
        {
            "x": 610, "y": 105,
            "tag": "ALGORITHM 02",
            "title": "Alpha-Beta Branch Elimination",
            "accent": (16, 185, 129, 255),
            "math": "if (score >= beta) break; // Cutoff",
            "lines": [
                "• Maintains dual bounds: alpha (guaranteed minimum) & beta (opponent ceiling).",
                "• If a child yields score >= beta, the opponent will never allow this branch.",
                "• Remaining siblings pruned without loss of mathematical optimality.",
                "• Reduces effective branching factor from b down to sqrt(b).",
                "• Search depth doubles for identical compute: O(b^d) -> O(b^(d/2))."
            ]
        },
        {
            "x": 30, "y": 380,
            "tag": "SYSTEMS 03",
            "title": "Zero-Allocation Heuristic Hot Path",
            "accent": (245, 158, 11, 255),
            "math": "Zero-Copy | <10ms Move Rank",
            "lines": [
                "• Earlier naive implementations cloned 361-cell boards ~18,200 times per turn.",
                "• Optimized fastEval() operates with ZERO heap copies and pointer traversals.",
                "• Multi-dimensional linear heuristic evaluates 5-in-a-row, open 4s, split 3s.",
                "• Full move ranking completes in < 10ms on dense late-game board states.",
                "• Maximizes CPU L1/L2 cache locality and instruction throughput (IPC)."
            ]
        },
        {
            "x": 610, "y": 380,
            "tag": "CONCURRENCY 04",
            "title": "Asynchronous Multi-Threaded GUI",
            "accent": (168, 85, 247, 255),
            "math": "std::thread + std::atomic",
            "lines": [
                "• Decouples SDL2 60 FPS event loop from heavy tree search calculations.",
                "• AI worker thread and Hint thread compute asynchronously in background.",
                "• Atomic generation counter (aiGen) handles instant move cancellation / Undo.",
                "• Custom vector font rendering eliminates heavy FreeType/TTF dependencies.",
                "• Stateful snapshot undo stack permits instant move rollbacks."
            ]
        }
    ]

    for c in cards:
        cx, cy = c["x"], c["y"]
        draw.rounded_rectangle([cx, cy, cx + card_w, cy + card_h], radius=10, fill=(18, 24, 38, 255), outline=c["accent"], width=2)
        
        # Tag & Title
        draw.text((cx + 20, cy + 18), c["tag"], fill=c["accent"], font=get_font(10, bold=True))
        draw.text((cx + 20, cy + 38), c["title"], fill=(248, 250, 252, 255), font=get_font(16, bold=True))

        # Math formula pill
        m_font = get_font(10, bold=True, mono=True)
        pill_w = 210
        pill_x = cx + card_w - 20 - pill_w
        draw.rounded_rectangle([pill_x, cy + 16, pill_x + pill_w, cy + 46], radius=6, fill=(12, 16, 26, 255), outline=c["accent"], width=1)
        draw.text((pill_x + pill_w // 2, cy + 31), c["math"], fill=c["accent"], font=m_font, anchor="mm")

        # Lines
        ly = cy + 70
        for l in c["lines"]:
            draw.text((cx + 20, ly), l, fill=(203, 213, 225, 255), font=get_font(11))
            ly += 22

    # Bottom bar: Rules mastery badge
    bar_y = 635
    draw.text((W // 2, bar_y), "Mastering 42 School Rules: Pair Captures (Ninuki-Renju) • Endgame Capture Deferral (pendingWin) • Double-Three Prohibition",
              fill=(148, 163, 184, 255), font=get_font(11, bold=True), anchor="mm")

    img.save('/Users/mac/GOGO/media/linkedin_technical_concepts.png')
    print("Successfully generated media/linkedin_technical_concepts.png")

generate_trillions_infographic()
generate_technical_concepts_infographic()
