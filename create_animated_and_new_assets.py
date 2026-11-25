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
# 1. ANIMATED EXPLAINER GIF: 10-MOVES SEARCH & PRUNING IN ACTION
# ─────────────────────────────────────────────────────────────────────────────
def generate_search_explainer_gif():
    W, H = 960, 540
    frames = []

    # 18 total frames for a smooth 150ms/frame loop (approx 2.7s total)
    total_frames = 20

    for f in range(total_frames):
        img = Image.new('RGBA', (W, H), (11, 15, 25, 255))
        draw = ImageDraw.Draw(img)

        # Subtle background grid
        for x in range(0, W, 40):
            draw.line([(x, 0), (x, H)], fill=(16, 22, 38, 255), width=1)
        for y in range(0, H, 40):
            draw.line([(0, y), (W, y)], fill=(16, 22, 38, 255), width=1)

        # Header
        draw.text((W // 2, 28), "REAL-TIME ADVERSARIAL AI SEARCH (DEPTH = 10 PLIES)", fill=(248, 250, 252, 255), font=get_font(20, bold=True), anchor="mm")
        
        # Sub-header state tracker
        if f < 5:
            state_text = "PHASE 1: Simulating Player vs Opponent Moves (10-Ply Horizon)"
            state_col = (56, 189, 248, 255)
        elif f < 12:
            state_text = "PHASE 2: Alpha-Beta Pruning Inequality (v >= beta) Slashing Suboptimal Trees"
            state_col = (239, 68, 68, 255)
        elif f < 16:
            state_text = "PHASE 3: Principal Variation Locked + 450ms Time-Limit Check"
            state_col = (245, 158, 11, 255)
        else:
            state_text = "PHASE 4: Optimal Move Committed in 448.2ms! (Score: +100,000)"
            state_col = (16, 185, 129, 255)

        draw.text((W // 2, 54), state_text, fill=state_col, font=get_font(12, bold=True), anchor="mm")

        # Top HUD Status Cards
        draw.rounded_rectangle([30, 75, 230, 125], radius=6, fill=(18, 24, 38, 255), outline=(56, 189, 248, 160), width=1)
        draw.text((45, 87), "SEARCH HORIZON", fill=(148, 163, 184, 255), font=get_font(9, bold=True))
        cur_depth = min(10, 1 + f // 2)
        draw.text((45, 102), f"DEPTH {cur_depth} / 10 PLIES", fill=(56, 189, 248, 255), font=get_font(12, bold=True))

        draw.rounded_rectangle([250, 75, 470, 125], radius=6, fill=(18, 24, 38, 255), outline=(245, 158, 11, 160), width=1)
        draw.text((265, 87), "BRANCH COMBINATIONS", fill=(148, 163, 184, 255), font=get_font(9, bold=True))
        states_count = min(10.24, (20 ** (cur_depth / 2)) / 1000)
        if cur_depth >= 8:
            txt_st = "10.2 TRILLION"
        elif cur_depth >= 6:
            txt_st = "64.0 MILLION"
        elif cur_depth >= 4:
            txt_st = "160,000"
        else:
            txt_st = "3,375"
        draw.text((265, 102), txt_st, fill=(245, 158, 11, 255), font=get_font(12, bold=True))

        draw.rounded_rectangle([490, 75, 710, 125], radius=6, fill=(18, 24, 38, 255), outline=(239, 68, 68, 160), width=1)
        draw.text((505, 87), "PRUNING EFFICIENCY", fill=(148, 163, 184, 255), font=get_font(9, bold=True))
        prune_pct = "99.999%" if f >= 8 else (f"{min(99.9, f * 9.5):.1f}%")
        draw.text((505, 102), f"{prune_pct} CUT", fill=(239, 68, 68, 255), font=get_font(12, bold=True))

        draw.rounded_rectangle([730, 75, 930, 125], radius=6, fill=(18, 24, 38, 255), outline=(16, 185, 129, 160), width=1)
        draw.text((745, 87), "REAL-TIME TIMER", fill=(148, 163, 184, 255), font=get_font(9, bold=True))
        time_ms = min(448.2, f * 23.6)
        draw.text((745, 102), f"{time_ms:.1f} MS (<500ms)", fill=(16, 185, 129, 255), font=get_font(12, bold=True, mono=True))

        # Main Decision Tree Canvas
        tree_y = 145
        tree_h = 320
        draw.rounded_rectangle([30, tree_y, W - 30, tree_y + tree_h], radius=10, fill=(16, 20, 32, 255), outline=(38, 48, 72, 255), width=1)

        # Root Node (Current Board State)
        root_x = W // 2
        root_y = tree_y + 45
        draw.ellipse([root_x - 18, root_y - 18, root_x + 18, root_y + 18], fill=(30, 58, 100, 255), outline=(56, 189, 248, 255), width=2)
        draw.text((root_x, root_y), "ROOT", fill=(255, 255, 255, 255), font=get_font(9, bold=True), anchor="mm")

        # Level 1 Nodes (Candidate moves: M1, M2, M3, M4, M5)
        l1_y = root_y + 70
        l1_xs = [root_x - 320, root_x - 160, root_x, root_x + 160, root_x + 320]
        l1_labels = ["J10 (AI)", "K10 (AI)*", "H9 (AI)", "L11 (AI)", "G8 (AI)"]

        for i, x in enumerate(l1_xs):
            is_winner = (i == 1) # K10 is the optimal move
            is_active = (f >= 2)
            
            # Connect root to L1
            line_col = (16, 185, 129, 255) if (is_winner and f >= 12) else ((56, 189, 248, 180) if is_active else (50, 60, 80, 255))
            line_w = 3 if (is_winner and f >= 12) else 1
            draw.line([(root_x, root_y + 18), (x, l1_y - 14)], fill=line_col, width=line_w)

            # Node circle
            node_fill = (16, 185, 129, 255) if (is_winner and f >= 12) else ((24, 34, 56, 255) if is_active else (20, 25, 38, 255))
            draw.ellipse([x - 14, l1_y - 14, x + 14, l1_y + 14], fill=node_fill, outline=(100, 116, 139, 255), width=1)
            draw.text((x, l1_y + 24), l1_labels[i], fill=(226, 232, 240, 255), font=get_font(10, bold=is_winner), anchor="mm")

            # Level 2 Children (Opponent Counter-moves)
            l2_y = l1_y + 75
            sub_xs = [x - 45, x, x + 45]
            for j, sx in enumerate(sub_xs):
                if not is_active:
                    continue
                # If f >= 6, show pruning cutoffs on non-optimal branches
                is_pruned = (not is_winner and f >= 6 and (j > 0 or i != 2))
                
                if is_pruned:
                    # Red Pruned Line & Scissors X
                    draw.line([(x, l1_y + 14), (sx, l2_y - 10)], fill=(239, 68, 68, 140), width=1)
                    draw.ellipse([sx - 10, l2_y - 10, sx + 10, l2_y + 10], fill=(45, 20, 25, 255), outline=(239, 68, 68, 200), width=1)
                    draw.line([(sx - 5, l2_y - 5), (sx + 5, l2_y + 5)], fill=(239, 68, 68, 255), width=2)
                    draw.line([(sx - 5, l2_y + 5), (sx + 5, l2_y - 5)], fill=(239, 68, 68, 255), width=2)
                else:
                    # Normal or winning branch
                    b_col = (16, 185, 129, 255) if (is_winner and f >= 12) else (56, 189, 248, 160)
                    b_w = 2 if (is_winner and f >= 12) else 1
                    draw.line([(x, l1_y + 14), (sx, l2_y - 10)], fill=b_col, width=b_w)
                    draw.ellipse([sx - 10, l2_y - 10, sx + 10, l2_y + 10], fill=(20, 30, 48, 255), outline=b_col, width=1)

                    # Level 3 Sub-branches (Deep Plies)
                    if is_winner and f >= 10:
                        l3_y = l2_y + 55
                        sub3_xs = [sx - 20, sx + 20]
                        for s3 in sub3_xs:
                            draw.line([(sx, l2_y + 10), (s3, l3_y - 6)], fill=(16, 185, 129, 200), width=2)
                            draw.ellipse([s3 - 6, l3_y - 6, s3 + 6, l3_y + 6], fill=(16, 185, 129, 255))

        # Bottom Bar inside graphic: Callout banner
        bot_banner_y = tree_y + tree_h - 40
        draw.rounded_rectangle([45, bot_banner_y, W - 45, bot_banner_y + 30], radius=6, fill=(12, 16, 26, 255))
        
        pulse_alpha = int(180 + 75 * math.sin(f * 0.5))
        if f < 12:
            draw.text((W // 2, bot_banner_y + 15), "✂ Alpha-Beta actively pruning millions of provably inferior subtrees...", fill=(239, 68, 68, pulse_alpha), font=get_font(11, bold=True), anchor="mm")
        else:
            draw.text((W // 2, bot_banner_y + 15), "★ OPTIMAL MOVE COMMITTED: K10 (Unblockable Open-4 Win Path)", fill=(16, 185, 129, pulse_alpha), font=get_font(11, bold=True), anchor="mm")

        # Footer
        draw.text((W // 2, H - 20), "C++17 Gomoku Engine • Negamax with Alpha-Beta Pruning • 450ms Time Wall", fill=(100, 116, 139, 255), font=get_font(10, bold=True), anchor="mm")

        frames.append(img.convert('RGB'))

    frames[0].save('/Users/mac/GOGO/media/explainer_10_moves_search.gif', save_all=True, append_images=frames[1:], duration=160, loop=0)
    print("Successfully generated media/explainer_10_moves_search.gif")

# ─────────────────────────────────────────────────────────────────────────────
# 2. ANIMATED EXPLAINER GIF: PAIR CAPTURE & ENDGAME DEFERRAL IN ACTION
# ─────────────────────────────────────────────────────────────────────────────
def generate_gameplay_rules_gif():
    W, H = 800, 500
    frames = []
    total_frames = 16

    for f in range(total_frames):
        img = Image.new('RGBA', (W, H), (14, 18, 30, 255))
        draw = ImageDraw.Draw(img)

        # Header
        draw.text((W // 2, 26), "NINUKI-RENJU PAIR CAPTURE & ENDGAME DEFERRAL", fill=(248, 250, 252, 255), font=get_font(18, bold=True), anchor="mm")
        
        # Mini Goban in Center
        bw, bh = 420, 360
        bx, by = 40, 75
        draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=8, fill=(190, 130, 70, 255), outline=(45, 24, 10, 255), width=2)

        # Grid lines (7x7 mini grid)
        cs = 48
        gx0 = bx + 40
        gy0 = by + 40
        for i in range(8):
            draw.line([(gx0 + i * cs, gy0), (gx0 + i * cs, gy0 + 6 * cs)], fill=(50, 25, 12, 220), width=1)
        for j in range(7):
            draw.line([(gx0, gy0 + j * cs), (gx0 + 7 * cs, gy0 + j * cs)], fill=(50, 25, 12, 220), width=1)

        def draw_stone(gx, gy, player, marked=False, fade_scale=1.0):
            sx = gx0 + gx * cs
            sy = gy0 + gy * cs
            r = int(18 * fade_scale)
            if r <= 2:
                return
            draw.ellipse([sx - r + 2, sy - r + 2, sx + r + 2, sy + r + 2], fill=(20, 10, 5, 80))
            if player == 1: # Black
                draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(25, 25, 30, 255))
                if r >= 6:
                    draw.ellipse([sx - r // 2, sy - r // 2, sx - 1, sy - 1], fill=(80, 85, 95, 200))
            else: # White
                draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(240, 240, 245, 255))
                if r >= 6:
                    draw.ellipse([sx - r // 2, sy - r // 2, sx - 1, sy - 1], fill=(255, 255, 255, 220))
            if marked:
                draw.ellipse([sx - r - 3, sy - r - 3, sx + r + 3, sy + r + 3], outline=(239, 68, 68, 255), width=2)
                draw.line([(sx - 8, sy - 8), (sx + 8, sy + 8)], fill=(239, 68, 68, 255), width=2)
                draw.line([(sx - 8, sy + 8), (sx + 8, sy - 8)], fill=(239, 68, 68, 255), width=2)

        # Right Panel: Rule Explanations & Live Counters
        rx = bx + bw + 30
        rw = W - rx - 40
        draw.rounded_rectangle([rx, by, rx + rw, by + bh], radius=8, fill=(20, 26, 42, 255), outline=(56, 189, 248, 160), width=1)

        draw.text((rx + 20, by + 24), "RULE ENGINE DYNAMICS", fill=(56, 189, 248, 255), font=get_font(13, bold=True))

        # Animation Phases:
        # Frames 0-4: Initial setup [Black][White][White]
        # Frames 5-8: Black places 4th stone -> Flanks pair!
        # Frames 9-12: Pair captured & eliminated from board, score increases!
        # Frames 13-15: Endgame deferral demonstration
        
        draw_stone(1, 3, 1) # Black stone at (1,3)

        if f < 9:
            draw_stone(2, 3, 2, marked=(f >= 5)) # White
            draw_stone(3, 3, 2, marked=(f >= 5)) # White
        else:
            # Dying/Shrinking effect for frames 9-10
            if f <= 11:
                scale = max(0.1, 1.0 - (f - 8) * 0.3)
                draw_stone(2, 3, 2, marked=True, fade_scale=scale)
                draw_stone(3, 3, 2, marked=True, fade_scale=scale)

        if f >= 5:
            # Black plays flanking move at (4,3)
            draw_stone(4, 3, 1)
            # Pulsing ring around move
            pulse_r = 24 + int(4 * math.sin(f))
            draw.ellipse([gx0 + 4 * cs - pulse_r, gy0 + 3 * cs - pulse_r, gx0 + 4 * cs + pulse_r, gy0 + 3 * cs + pulse_r], outline=(245, 158, 11, 255), width=2)
            draw.text((gx0 + 4 * cs, gy0 + 3 * cs - 30), "FLANKING MOVE", fill=(245, 158, 11, 255), font=get_font(9, bold=True), anchor="mm")

        # Update right panel info
        card_y = by + 60
        draw.rounded_rectangle([rx + 15, card_y, rx + rw - 15, card_y + 70], radius=6, fill=(15, 20, 32, 255), outline=(245, 158, 11, 180), width=1)
        draw.text((rx + 25, card_y + 16), "SCOREBOARD CAPTURES", fill=(148, 163, 184, 255), font=get_font(9, bold=True))
        cap_val = "2 / 10 STONES" if f >= 9 else "0 / 10 STONES"
        draw.text((rx + 25, card_y + 38), f"BLACK: {cap_val}", fill=(245, 158, 11, 255), font=get_font(13, bold=True))

        card2_y = card_y + 85
        draw.rounded_rectangle([rx + 15, card2_y, rx + rw - 15, card2_y + 90], radius=6, fill=(15, 20, 32, 255), outline=(56, 189, 248, 180), width=1)
        draw.text((rx + 25, card2_y + 16), "GAME STATE", fill=(148, 163, 184, 255), font=get_font(9, bold=True))
        if f < 5:
            st_text = "Standard Turn Placement"
            st_sub = "Pair vulnerable to flanking"
            col_st = (203, 213, 225, 255)
        elif f < 9:
            st_text = "PAIR CAPTURE TRIGGERED!"
            st_sub = "Pattern: [Black][White][White][Black]"
            col_st = (245, 158, 11, 255)
        elif f < 13:
            st_text = "STONES PERMANENTLY REMOVED"
            st_sub = "+1 Pair added to Black's score"
            col_st = (16, 185, 129, 255)
        else:
            st_text = "ENDGAME CAPTURE DEFERRAL"
            st_sub = "pendingWin = true (Opponent last chance)"
            col_st = (56, 189, 248, 255)

        draw.text((rx + 25, card2_y + 36), st_text, fill=col_st, font=get_font(11, bold=True))
        draw.text((rx + 25, card2_y + 56), st_sub, fill=(148, 163, 184, 255), font=get_font(10))

        # Bottom bullet
        draw.text((rx + 20, by + bh - 40), "Win condition: 5 in a row OR 10 stones captured", fill=(148, 163, 184, 255), font=get_font(10))

        frames.append(img.convert('RGB'))

    frames[0].save('/Users/mac/GOGO/media/explainer_pair_capture.gif', save_all=True, append_images=frames[1:], duration=180, loop=0)
    print("Successfully generated media/explainer_pair_capture.gif")

# ─────────────────────────────────────────────────────────────────────────────
# 3. HIGH-END SLIDE 1: KEYNOTE STYLE HOOK BANNER
# ─────────────────────────────────────────────────────────────────────────────
def generate_slide1_hook():
    W, H = 1200, 675
    img = Image.new('RGBA', (W, H), (10, 14, 24, 255))
    draw = ImageDraw.Draw(img)

    # Gradient mesh background
    for y in range(H):
        ratio = y / H
        r = int(10 + ratio * 12)
        g = int(14 + ratio * 16)
        b = int(24 + ratio * 28)
        draw.line([(0, y), (W, y)], fill=(r, g, b, 255))

    # Bold accent bar on left
    draw.rectangle([0, 0, 10, H], fill=(56, 189, 248, 255))

    # Big Headline
    draw.text((70, 70), "10.2 TRILLION FUTURES.", fill=(248, 250, 252, 255), font=get_font(46, bold=True))
    draw.text((70, 130), "SOLVED IN 448 MILLISECONDS.", fill=(56, 189, 248, 255), font=get_font(46, bold=True))
    draw.text((70, 195), "High-Performance Adversarial AI Engine Built 100% in Pure C++17", fill=(148, 163, 184, 255), font=get_font(18))

    # 3 Large Feature Columns
    cols = [
        {
            "tag": "SCALE",
            "val": "10.2 Trillion",
            "title": "Adversarial 10-Ply Horizon",
            "desc": "Simulates 10 turns of player attacks and opponent counters across a 19x19 board.",
            "col": (245, 158, 11, 255),
            "x": 70
        },
        {
            "tag": "EFFICIENCY",
            "val": "99.999%",
            "title": "Alpha-Beta Tree Pruning",
            "desc": "Slashing exponential complexity from O(bᵈ) down to O(b^(d/2)) with zero loss of optimality.",
            "col": (239, 68, 68, 255),
            "x": 440
        },
        {
            "tag": "SPEED",
            "val": "< 450 ms",
            "title": "Real-Time Guaranteed Wall",
            "desc": "Node-level timestamp verification triggers sub-ms search truncation to strictly beat deadlines.",
            "col": (16, 185, 129, 255),
            "x": 810
        }
    ]

    cw = 320
    ch = 320
    cy = 260
    for c in cols:
        draw.rounded_rectangle([c["x"], cy, c["x"] + cw, cy + ch], radius=12, fill=(18, 25, 42, 255), outline=c["col"], width=2)
        draw.text((c["x"] + 24, cy + 24), c["tag"], fill=c["col"], font=get_font(12, bold=True))
        draw.text((c["x"] + 24, cy + 50), c["val"], fill=(248, 250, 252, 255), font=get_font(32, bold=True))
        draw.text((c["x"] + 24, cy + 105), c["title"], fill=c["col"], font=get_font(14, bold=True))
        
        # Wrapped desc
        dy = cy + 138
        words = c["desc"].split()
        line = ""
        for w in words:
            if len(line + " " + w) > 28:
                draw.text((c["x"] + 24, dy), line, fill=(203, 213, 225, 255), font=get_font(12))
                dy += 22
                line = w
            else:
                line = line + " " + w if line else w
        if line:
            draw.text((c["x"] + 24, dy), line, fill=(203, 213, 225, 255), font=get_font(12))

    # Bottom badge
    draw.text((70, H - 50), "Built from scratch for the 42 School Curriculum • Zero Third-Party Engines • Sub-500ms Execution Guarantee",
              fill=(100, 116, 139, 255), font=get_font(12, bold=True))

    img.save('/Users/mac/GOGO/media/linkedin_carousel_1_hook.png')
    print("Successfully generated media/linkedin_carousel_1_hook.png")

# ─────────────────────────────────────────────────────────────────────────────
# 4. HIGH-END SLIDE 2: MULTITHREADED ENGINE & BENCHMARK ARCHITECTURE
# ─────────────────────────────────────────────────────────────────────────────
def generate_slide2_architecture():
    W, H = 1200, 675
    img = Image.new('RGBA', (W, H), (10, 14, 24, 255))
    draw = ImageDraw.Draw(img)

    draw.text((W // 2, 40), "ASYNCHRONOUS MULTI-THREADED SYSTEMS ARCHITECTURE", fill=(248, 250, 252, 255), font=get_font(24, bold=True), anchor="mm")
    draw.text((W // 2, 70), "Decoupled 60 FPS SDL2 Event Loop from Heavy Iterative Deepening Negamax Search", fill=(148, 163, 184, 255), font=get_font(13), anchor="mm")

    # Flow Diagram: 3 Parallel Threads
    threads = [
        {
            "name": "MAIN GUI THREAD (60 FPS)",
            "sub": "SDL2 Event Dispatcher & Renderer",
            "lines": [
                "• 60 FPS non-blocking render loop",
                "• Custom vector font rendering engine",
                "• Handles click events & instant rollbacks",
                "• Dispatches async jobs to worker threads"
            ],
            "accent": (56, 189, 248, 255),
            "x": 60, "w": 320
        },
        {
            "name": "AI WORKER THREAD",
            "sub": "Iterative Deepening Search Engine",
            "lines": [
                "• Depth 1 -> 14+ iterative deepening",
                "• Negamax + Alpha-Beta branch cutoffs",
                "• timesUp() check at every single node",
                "• Atomic generation counter for instant cancel"
            ],
            "accent": (245, 158, 11, 255),
            "x": 440, "w": 320
        },
        {
            "name": "HINT WORKER THREAD",
            "sub": "Async Move Suggestion Engine",
            "lines": [
                "• Background optimal move computation",
                "• Non-blocking analysis for human players",
                "• Mutex-protected result synchronization",
                "• Visual animated target reticle output"
            ],
            "accent": (16, 185, 129, 255),
            "x": 820, "w": 320
        }
    ]

    ty = 115
    th = 230
    for t in threads:
        draw.rounded_rectangle([t["x"], ty, t["x"] + t["w"], ty + th], radius=10, fill=(18, 24, 38, 255), outline=t["accent"], width=2)
        draw.text((t["x"] + 20, ty + 24), t["name"], fill=t["accent"], font=get_font(13, bold=True))
        draw.text((t["x"] + 20, ty + 46), t["sub"], fill=(148, 163, 184, 255), font=get_font(10))
        ly = ty + 78
        for l in t["lines"]:
            draw.text((t["x"] + 20, ly), l, fill=(203, 213, 225, 255), font=get_font(11))
            ly += 24

    # Connective Sync Bus
    bus_y = 375
    draw.rounded_rectangle([60, bus_y, W - 60, bus_y + 50], radius=8, fill=(13, 18, 30, 255), outline=(100, 116, 139, 255), width=1)
    draw.text((W // 2, bus_y + 25), "LOCK-FREE SYNCHRONIZATION BUS: std::atomic<bool> aiRunning  •  std::atomic<uint32_t> aiGen  •  std::mutex aiMutex",
              fill=(56, 189, 248, 255), font=get_font(11, bold=True, mono=True), anchor="mm")

    # Bottom Benchmarks Summary Card
    bench_y = 455
    bench_h = 175
    draw.rounded_rectangle([60, bench_y, W - 60, bench_y + bench_h], radius=10, fill=(16, 22, 36, 255), outline=(16, 185, 129, 180), width=1)
    draw.text((85, bench_y + 24), "AUTOMATED TIMING & STRESS BENCHMARK RESULTS", fill=(16, 185, 129, 255), font=get_font(14, bold=True))
    draw.text((85, bench_y + 46), "Validated across 83 tactical test scenarios (Empty Board, Mid-game, Near-win, Dense boards, Stress tests):", fill=(148, 163, 184, 255), font=get_font(11))

    # 4 Metric badges
    b_metrics = [
        {"val": "83 / 83", "lbl": "TEST SUITE PASS", "sub": "100% Validation Rate"},
        {"val": "210.5 ms", "lbl": "AVERAGE SEARCH TIME", "sub": "Well below 500ms limit"},
        {"val": "450.1 ms", "lbl": "WORST-CASE TIME", "sub": "Hard time wall truncation"},
        {"val": "0 Heap Clones", "lbl": "HOT PATH MEMORY", "sub": "Peak L1/L2 cache locality"}
    ]
    mw = 242
    gap = 20
    start_mx = 85
    for i, m in enumerate(b_metrics):
        mx = start_mx + i * (mw + gap)
        my = bench_y + 75
        draw.rounded_rectangle([mx, my, mx + mw, my + 75], radius=6, fill=(12, 16, 26, 255), outline=(56, 189, 248, 140), width=1)
        draw.text((mx + mw // 2, my + 24), m["val"], fill=(56, 189, 248, 255), font=get_font(16, bold=True), anchor="mm")
        draw.text((mx + mw // 2, my + 44), m["lbl"], fill=(248, 250, 252, 255), font=get_font(10, bold=True), anchor="mm")
        draw.text((mx + mw // 2, my + 60), m["sub"], fill=(148, 163, 184, 255), font=get_font(9), anchor="mm")

    img.save('/Users/mac/GOGO/media/linkedin_carousel_2_architecture.png')
    print("Successfully generated media/linkedin_carousel_2_architecture.png")

generate_search_explainer_gif()
generate_gameplay_rules_gif()
generate_slide1_hook()
generate_slide2_architecture()
