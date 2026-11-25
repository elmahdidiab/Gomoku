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
# SMART GIF 1: THE 10.2 TRILLION COMPRESSION FUNNEL
# ─────────────────────────────────────────────────────────────────────────────
def create_smart_funnel_gif():
    W, H = 800, 520
    frames = []
    total_frames = 20

    for f in range(total_frames):
        # Ultra-clean Apple-style light background
        img = Image.new('RGBA', (W, H), (250, 252, 255, 255))
        draw = ImageDraw.Draw(img)

        # Header: Clean & minimal
        draw.text((W // 2, 32), "THE 10.2 TRILLION PRUNING FUNNEL", fill=(15, 23, 42, 255), font=get_font(20, bold=True), anchor="mm")
        draw.text((W // 2, 54), "How 4 algorithmic filters compress 10 Trillion paths into 1 move", fill=(100, 116, 139, 255), font=get_font(11), anchor="mm")

        # Funnel Stages geometry:
        # Top Stage: 10.2 Trillion (Wide)
        # Stage 1: Radius-2 Radar -> 15 moves (Narrower)
        # Stage 2: Alpha-Beta Cutoffs -> 80K nodes (Much narrower)
        # Stage 3: 450ms Wall (Neck)
        # Bottom: 1 Winning Move

        cx = W // 2
        cy_top = 85

        stages = [
            {"label": "10.2 TRILLION RAW PATHS (Depth 10)", "metric": "10,240,000,000,000", "w_top": 680, "w_bot": 520, "h": 70, "col": (239, 68, 68, 255), "bg": (254, 242, 242, 255)},
            {"label": "FILTER 1: RADIUS-2 RADAR", "metric": "361 -> 15 Moves (95% Cut)", "w_top": 520, "w_bot": 360, "h": 70, "col": (37, 99, 235, 255), "bg": (239, 246, 255, 255)},
            {"label": "FILTER 2: ALPHA-BETA CUTOFFS", "metric": "Prunes 99.999% of Subtrees", "w_top": 360, "w_bot": 220, "h": 70, "col": (147, 51, 234, 255), "bg": (250, 245, 255, 255)},
            {"label": "FILTER 3: 450ms TIME WALL", "metric": "< 450ms Real-Time Search", "w_top": 220, "w_bot": 120, "h": 65, "col": (245, 158, 11, 255), "bg": (254, 243, 199, 255)},
        ]

        # Draw funnel trapezoids
        cur_y = cy_top
        pulse = math.sin(f * 0.4)

        for i, s in enumerate(stages):
            w1 = s["w_top"]
            w2 = s["w_bot"]
            h = s["h"]
            
            # Trapezoid polygon
            p1 = (cx - w1 // 2, cur_y)
            p2 = (cx + w1 // 2, cur_y)
            p3 = (cx + w2 // 2, cur_y + h)
            p4 = (cx - w2 // 2, cur_y + h)

            is_active = (f >= i * 4)
            fill_col = s["bg"] if is_active else (255, 255, 255, 255)
            border_col = s["col"] if is_active else (226, 232, 240, 255)

            draw.polygon([p1, p2, p3, p4], fill=fill_col, outline=border_col)

            # Label & Metric inside
            mid_y = cur_y + h // 2
            txt_col = s["col"] if is_active else (148, 163, 184, 255)
            draw.text((cx, mid_y - 10), s["label"], fill=txt_col, font=get_font(10, bold=True), anchor="mm")
            draw.text((cx, mid_y + 10), s["metric"], fill=(15, 23, 42, 255) if is_active else (148, 163, 184, 255), font=get_font(12, bold=True, mono=True), anchor="mm")

            # Animated particles flowing down
            if is_active:
                p_y = cur_y + int((f * 15 + i * 20) % h)
                p_w = int(w1 - (w1 - w2) * ((p_y - cur_y) / h))
                px1 = cx - p_w // 4
                px2 = cx + p_w // 4
                draw.ellipse([px1 - 3, p_y - 3, px1 + 3, p_y + 3], fill=s["col"])
                draw.ellipse([px2 - 3, p_y - 3, px2 + 3, p_y + 3], fill=s["col"])

            cur_y += h + 6

        # Bottom: The Dropping Optimal Stone / Result Badge
        res_y = cur_y + 12
        stone_y = res_y + 20
        
        # Shiny black stone with cyan glow
        glow_r = 24 + int(4 * pulse)
        draw.ellipse([cx - glow_r, stone_y - glow_r, cx + glow_r, stone_y + glow_r], fill=(16, 185, 129, 40))
        
        draw.ellipse([cx - 18, stone_y - 18, cx + 18, stone_y + 18], fill=(15, 23, 42, 255), outline=(16, 185, 129, 255), width=2)
        draw.ellipse([cx - 8, stone_y - 8, cx - 2, stone_y - 2], fill=(255, 255, 255, 180))

        # Bottom result text
        draw.text((cx, res_y + 54), "1 OPTIMAL MOVE EXTRACTED", fill=(16, 185, 129, 255), font=get_font(14, bold=True), anchor="mm")
        draw.text((cx, res_y + 72), "Execution Time: 448.2 ms | Depth 10+", fill=(100, 116, 139, 255), font=get_font(10, bold=True, mono=True), anchor="mm")

        frames.append(img.convert('RGB'))

    frames[0].save('/Users/mac/GOGO/media/smart_funnel_compression.gif', save_all=True, append_images=frames[1:], duration=160, loop=0)
    print("Successfully generated media/smart_funnel_compression.gif")

# ─────────────────────────────────────────────────────────────────────────────
# SMART GIF 2: ALPHA-BETA MATHEMATICAL PRUNING (LESS WORDS, SMART VISUAL)
# ─────────────────────────────────────────────────────────────────────────────
def create_smart_alphabeta_gif():
    W, H = 800, 520
    frames = []
    total_frames = 20

    for f in range(total_frames):
        img = Image.new('RGBA', (W, H), (250, 252, 255, 255))
        draw = ImageDraw.Draw(img)

        # Header
        draw.text((W // 2, 32), "HOW ALPHA-BETA CUTS 99.999% OF MOVES", fill=(15, 23, 42, 255), font=get_font(20, bold=True), anchor="mm")
        draw.text((W // 2, 54), "Mathematical branch elimination without loss of optimality", fill=(100, 116, 139, 255), font=get_font(11), anchor="mm")

        # Tree root
        rx, ry = W // 2, 105
        draw.ellipse([rx - 22, ry - 22, rx + 22, ry + 22], fill=(37, 99, 235, 255))
        draw.text((rx, ry), "MAX", fill=(255, 255, 255, 255), font=get_font(10, bold=True), anchor="mm")
        draw.text((rx, ry - 30), "AI (Maximize)", fill=(37, 99, 235, 255), font=get_font(11, bold=True), anchor="mm")

        # Left Branch (Move A) vs Right Branch (Move B)
        b1_x = rx - 180
        b2_x = rx + 180
        by = ry + 85

        # Move A (Guaranteed Score = +50)
        draw.line([(rx, ry + 22), (b1_x, by - 18)], fill=(16, 185, 129, 255), width=3)
        draw.ellipse([b1_x - 18, by - 18, b1_x + 18, by + 18], fill=(16, 185, 129, 255))
        draw.text((b1_x, by), "MIN", fill=(255, 255, 255, 255), font=get_font(9, bold=True), anchor="mm")
        draw.text((b1_x, by - 24), "Move A", fill=(15, 23, 42, 255), font=get_font(12, bold=True), anchor="mm")

        # Left leaf nodes: +50 and +80
        c_y = by + 75
        c1_xs = [b1_x - 45, b1_x + 45]
        scores_left = ["+50", "+80"]
        for idx, cx_pos in enumerate(c1_xs):
            draw.line([(b1_x, by + 18), (cx_pos, c_y - 12)], fill=(16, 185, 129, 255), width=2)
            draw.rounded_rectangle([cx_pos - 20, c_y - 12, cx_pos + 20, c_y + 12], radius=4, fill=(240, 253, 244, 255), outline=(16, 185, 129, 255), width=1)
            draw.text((cx_pos, c_y), scores_left[idx], fill=(16, 185, 129, 255), font=get_font(10, bold=True), anchor="mm")

        # Left Guarantee Badge
        draw.rounded_rectangle([b1_x - 90, c_y + 22, b1_x + 90, c_y + 46], radius=6, fill=(240, 253, 244, 255), outline=(16, 185, 129, 255), width=1)
        draw.text((b1_x, c_y + 34), "GUARANTEED: +50", fill=(16, 185, 129, 255), font=get_font(10, bold=True), anchor="mm")

        # Right Branch (Move B)
        draw.line([(rx, ry + 22), (b2_x, by - 18)], fill=(220, 38, 38, 255) if f >= 6 else (148, 163, 184, 255), width=2)
        draw.ellipse([b2_x - 18, by - 18, b2_x + 18, by + 18], fill=(245, 158, 11, 255))
        draw.text((b2_x, by), "MIN", fill=(255, 255, 255, 255), font=get_font(9, bold=True), anchor="mm")
        draw.text((b2_x, by - 24), "Move B", fill=(15, 23, 42, 255), font=get_font(12, bold=True), anchor="mm")

        c2_x1 = b2_x - 45
        c2_x2 = b2_x + 45 # The pruned branch

        # First counter is +20 (worse than +50!)
        draw.line([(b2_x, by + 18), (c2_x1, c_y - 12)], fill=(220, 38, 38, 255) if f >= 5 else (148, 163, 184, 255), width=2)
        draw.rounded_rectangle([c2_x1 - 20, c_y - 12, c2_x1 + 20, c_y + 12], radius=4, fill=(254, 242, 242, 255), outline=(220, 38, 38, 255), width=1)
        draw.text((c2_x1, c_y), "+20", fill=(220, 38, 38, 255), font=get_font(10, bold=True), anchor="mm")

        # The Pruning Animation
        if f >= 6:
            # Laser line slicing across right sub-branch
            draw.line([(b2_x, by + 18), (c2_x2, c_y - 12)], fill=(220, 38, 38, 120), width=1)
            
            # Pruned node box
            draw.rounded_rectangle([c2_x2 - 25, c_y - 14, c2_x2 + 25, c_y + 14], radius=4, fill=(254, 242, 242, 255), outline=(220, 38, 38, 255), width=2)
            draw.text((c2_x2, c_y), "PRUNED", fill=(220, 38, 38, 255), font=get_font(8, bold=True), anchor="mm")

            # Animated Scissors / Snip Effect
            pulse_sc = 1.0 + 0.1 * math.sin(f * 0.8)
            draw.text((b2_x + 85, c_y - 10), "✂ CUTOFF!", fill=(220, 38, 38, 255), font=get_font(14, bold=True))

            # Smart Inequality Card
            card_y = c_y + 22
            draw.rounded_rectangle([b2_x - 110, card_y, b2_x + 110, card_y + 46], radius=6, fill=(254, 242, 242, 255), outline=(220, 38, 38, 255), width=2)
            draw.text((b2_x, card_y + 14), "+20 <= +50 (Worse)", fill=(220, 38, 38, 255), font=get_font(11, bold=True), anchor="mm")
            draw.text((b2_x, card_y + 32), "CANNOT BEAT MOVE A!", fill=(15, 23, 42, 255), font=get_font(9, bold=True), anchor="mm")
        else:
            draw.line([(b2_x, by + 18), (c2_x2, c_y - 12)], fill=(226, 232, 240, 255), width=1)
            draw.rounded_rectangle([c2_x2 - 20, c_y - 12, c2_x2 + 20, c_y + 12], radius=4, fill=(248, 250, 252, 255), outline=(203, 213, 225, 255), width=1)
            draw.text((c2_x2, c_y), "?", fill=(148, 163, 184, 255), font=get_font(10, bold=True), anchor="mm")

        # Bottom Smart Takeaway Banner (Minimal text, maximum punch)
        bot_y = H - 95
        draw.rounded_rectangle([40, bot_y, W - 40, bot_y + 65], radius=10, fill=(241, 245, 249, 255), outline=(37, 99, 235, 255), width=2)
        
        draw.text((W // 2, bot_y + 22), "THE MATH BEHIND THE MAGIC:", fill=(37, 99, 235, 255), font=get_font(12, bold=True), anchor="mm")
        draw.text((W // 2, bot_y + 44), "Since Move B can only give +20, it is impossible to beat Move A (+50). All remaining siblings are skipped!",
                  fill=(15, 23, 42, 255), font=get_font(11, bold=True), anchor="mm")

        frames.append(img.convert('RGB'))

    frames[0].save('/Users/mac/GOGO/media/smart_alphabeta_pruning.gif', save_all=True, append_images=frames[1:], duration=160, loop=0)
    print("Successfully generated media/smart_alphabeta_pruning.gif")

# ─────────────────────────────────────────────────────────────────────────────
# SMART GIF 3: 10 MOVES TIMELINE SIMULATOR (MINIMAL WORDS, VISUAL STEPS)
# ─────────────────────────────────────────────────────────────────────────────
def create_smart_timeline_gif():
    W, H = 800, 520
    frames = []
    total_frames = 20

    for f in range(total_frames):
        img = Image.new('RGBA', (W, H), (250, 252, 255, 255))
        draw = ImageDraw.Draw(img)

        # Header
        draw.text((W // 2, 32), "THE 10-MOVE ADVERSARIAL TIMELINE", fill=(15, 23, 42, 255), font=get_font(20, bold=True), anchor="mm")
        draw.text((W // 2, 54), "Calculating 10 turns of best moves and best counter-moves", fill=(100, 116, 139, 255), font=get_font(11), anchor="mm")

        # Active move pointer based on frame
        active_step = min(10, 1 + f // 2)

        # Top 10-step scrubber bar
        bar_x = 40
        bar_w = W - 80
        bar_y = 110
        step_w = bar_w // 10

        # Draw base track
        draw.rounded_rectangle([bar_x, bar_y + 12, bar_x + bar_w, bar_y + 18], radius=3, fill=(226, 232, 240, 255))
        
        # Active progress track
        prog_w = min(bar_w, int(bar_w * (active_step / 10.0)))
        draw.rounded_rectangle([bar_x, bar_y + 12, bar_x + prog_w, bar_y + 18], radius=3, fill=(37, 99, 235, 255))

        # 10 Move nodes along track
        for i in range(10):
            node_x = bar_x + i * step_w + step_w // 2
            node_y = bar_y + 15
            is_active = (i < active_step)
            is_current = (i == active_step - 1)
            
            is_ai = (i % 2 == 0)
            node_col = (37, 99, 235, 255) if is_ai else (245, 158, 11, 255)
            
            r = 14 if is_current else 10
            draw.ellipse([node_x - r, node_y - r, node_x + r, node_y + r], fill=node_col if is_active else (255, 255, 255, 255), outline=node_col, width=2)
            
            # Label
            draw.text((node_x, node_y - 24), f"T{i+1}", fill=(15, 23, 42, 255) if is_active else (148, 163, 184, 255), font=get_font(9, bold=True), anchor="mm")
            sub_lbl = "AI" if is_ai else "OPP"
            draw.text((node_x, node_y + 22), sub_lbl, fill=node_col if is_active else (148, 163, 184, 255), font=get_font(8, bold=True), anchor="mm")

        # Center Simulation Card
        sim_y = 175
        sim_h = 220
        draw.rounded_rectangle([40, sim_y, W - 40, sim_y + sim_h], radius=10, fill=(255, 255, 255, 255), outline=(226, 232, 240, 255), width=2)

        # Left mini Goban visual inside card
        gx = 65
        gy = sim_y + 20
        gw, gh = 180, 180
        draw.rounded_rectangle([gx, gy, gx + gw, gy + gh], radius=8, fill=(245, 218, 175, 255), outline=(180, 120, 60, 255), width=2)
        
        # Grid lines
        for gi in range(6):
            draw.line([(gx + 15 + gi * 30, gy + 15), (gx + 15 + gi * 30, gy + gh - 15)], fill=(160, 110, 50, 180), width=1)
            draw.line([(gx + 15, gy + 15 + gi * 30), (gx + gw - 15, gy + 15 + gi * 30)], fill=(160, 110, 50, 180), width=1)

        # Animated stones placing up to active_step
        coords = [(2,2,1), (2,3,2), (3,2,1), (3,3,2), (1,2,1), (4,2,2), (2,1,1), (2,4,2), (3,1,1), (3,4,2)]
        for ci in range(min(active_step, len(coords))):
            sr, sc, sp = coords[ci]
            sx = gx + 15 + sc * 30
            sy = gy + 15 + sr * 30
            if sp == 1:
                draw.ellipse([sx - 10, sy - 10, sx + 10, sy + 10], fill=(15, 23, 42, 255))
            else:
                draw.ellipse([sx - 10, sy - 10, sx + 10, sy + 10], fill=(255, 255, 255, 255), outline=(100, 116, 139, 255), width=2)

        # Right side: Metric cards
        rx = gx + gw + 35
        rw = W - 40 - rx - 25

        draw.text((rx, sim_y + 30), f"SIMULATION STATUS: TURN {active_step} / 10", fill=(37, 99, 235, 255), font=get_font(13, bold=True))
        
        # Big metric number
        counts = ["20 Moves", "400 Outcomes", "8,000 Outcomes", "160,000 Outcomes", "3.2M Outcomes", "64M Outcomes", "1.28B Outcomes", "25.6B Outcomes", "512B Outcomes", "10.2 TRILLION OUTCOMES"]
        c_str = counts[min(active_step - 1, len(counts) - 1)]
        draw.text((rx, sim_y + 60), c_str, fill=(220, 38, 38, 255) if active_step >= 8 else (15, 23, 42, 255), font=get_font(24, bold=True, mono=True))

        # Dynamic callout
        draw.rounded_rectangle([rx, sim_y + 105, rx + rw, sim_y + 195], radius=6, fill=(248, 250, 252, 255), outline=(226, 232, 240, 255), width=1)
        if active_step < 5:
            draw.text((rx + 15, sim_y + 125), "• AI tests every move.", fill=(15, 23, 42, 255), font=get_font(11, bold=True))
            draw.text((rx + 15, sim_y + 150), "• Opponent tests their deadliest response.", fill=(100, 116, 139, 255), font=get_font(10))
        elif active_step < 9:
            draw.text((rx + 15, sim_y + 125), "• Combinations exploding exponentially.", fill=(220, 38, 38, 255), font=get_font(11, bold=True))
            draw.text((rx + 15, sim_y + 150), "• Alpha-Beta cutting 99.999% of dead trees.", fill=(15, 23, 42, 255), font=get_font(10))
        else:
            draw.text((rx + 15, sim_y + 125), "★ WINNING SEQUENCE EXTRACTED!", fill=(16, 185, 129, 255), font=get_font(12, bold=True))
            draw.text((rx + 15, sim_y + 150), "Optimal move chosen in 448.2 milliseconds.", fill=(37, 99, 235, 255), font=get_font(10, bold=True))

        # Bottom result bar
        draw.rounded_rectangle([40, H - 90, W - 40, H - 25], radius=8, fill=(16, 185, 129, 255))
        draw.text((W // 2, H - 65), "10 TURNS SIMULATED -> 1 BEST MOVE CHOSEN IN < 450ms", fill=(255, 255, 255, 255), font=get_font(13, bold=True), anchor="mm")
        draw.text((W // 2, H - 45), "Both players assumed to play with 100% perfection", fill=(240, 253, 244, 255), font=get_font(10), anchor="mm")

        frames.append(img.convert('RGB'))

    frames[0].save('/Users/mac/GOGO/media/smart_10_moves_timeline.gif', save_all=True, append_images=frames[1:], duration=160, loop=0)
    print("Successfully generated media/smart_10_moves_timeline.gif")

# ─────────────────────────────────────────────────────────────────────────────
# SMART GIF 4: NINUKI-RENJU PAIR CAPTURE (VISUAL & CLEAN)
# ─────────────────────────────────────────────────────────────────────────────
def create_smart_capture_gif():
    W, H = 800, 520
    frames = []
    total_frames = 20

    for f in range(total_frames):
        img = Image.new('RGBA', (W, H), (250, 252, 255, 255))
        draw = ImageDraw.Draw(img)

        # Header
        draw.text((W // 2, 32), "NINUKI-RENJU: THE PAIR CAPTURE RULE", fill=(15, 23, 42, 255), font=get_font(20, bold=True), anchor="mm")
        draw.text((W // 2, 54), "Flank 2 enemy stones to capture and eliminate them", fill=(100, 116, 139, 255), font=get_font(11), anchor="mm")

        # Board in center
        bw, bh = 560, 220
        bx = (W - bw) // 2
        by = 95
        draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=8, fill=(245, 218, 175, 255), outline=(180, 120, 60, 255), width=2)

        # Grid lines (4 intersections in a row)
        spacing = 110
        xs = [bx + 115 + i * spacing for i in range(4)]
        cy_board = by + bh // 2

        draw.line([(bx + 40, cy_board), (bx + bw - 40, cy_board)], fill=(160, 110, 50, 200), width=3)
        for x in xs:
            draw.line([(x, cy_board - 60), (x, cy_board + 60)], fill=(160, 110, 50, 200), width=2)

        def draw_stone(cx, cy, player, scale=1.0, marked=False):
            r = int(34 * scale)
            if r <= 2:
                return
            draw.ellipse([cx - r + 3, cy - r + 3, cx + r + 3, cy + r + 3], fill=(80, 50, 20, 80))
            if player == 1:
                draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(15, 23, 42, 255))
                if r >= 10:
                    draw.ellipse([cx - r // 3, cy - r // 3, cx - 2, cy - 2], fill=(80, 90, 110, 200))
            else:
                draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255, 255), outline=(100, 116, 139, 255), width=2)
                if r >= 10:
                    draw.ellipse([cx - r // 3, cy - r // 3, cx - 2, cy - 2], fill=(255, 255, 255, 220))
            if marked:
                draw.ellipse([cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4], outline=(220, 38, 38, 255), width=3)
                draw.line([(cx - 12, cy - 12), (cx + 12, cy + 12)], fill=(220, 38, 38, 255), width=3)
                draw.line([(cx - 12, cy + 12), (cx + 12, cy - 12)], fill=(220, 38, 38, 255), width=3)

        # Stone 0: Black
        draw_stone(xs[0], cy_board, 1)

        # Stones 1 & 2: White Pair
        if f < 8:
            draw_stone(xs[1], cy_board, 2)
            draw_stone(xs[2], cy_board, 2)
        elif f < 14:
            s = max(0.1, 1.0 - (f - 7) * 0.17)
            draw_stone(xs[1], cy_board, 2, scale=s, marked=True)
            draw_stone(xs[2], cy_board, 2, scale=s, marked=True)
        # f >= 14: eliminated!

        # Stone 3: Black flanking move plays at f >= 4
        if f >= 4:
            draw_stone(xs[3], cy_board, 1)
            # Pulsing ring
            pulse_r = 44 + int(5 * math.sin(f))
            draw.ellipse([xs[3] - pulse_r, cy_board - pulse_r, xs[3] + pulse_r, cy_board + pulse_r], outline=(37, 99, 235, 255), width=2)
            draw.text((xs[3], cy_board - 55), "FLANKING MOVE!", fill=(37, 99, 235, 255), font=get_font(10, bold=True), anchor="mm")

        # Bottom Cards (Scoreboard & Rule)
        card_w = (W - 80 - 20) // 2
        card_y = by + bh + 20
        card_h = 135

        # Left Card: Live Scoreboard
        draw.rounded_rectangle([40, card_y, 40 + card_w, card_y + card_h], radius=8, fill=(255, 255, 255, 255), outline=(226, 232, 240, 255), width=2)
        draw.text((60, card_y + 24), "MATCH CAPTURE SCORE", fill=(100, 116, 139, 255), font=get_font(11, bold=True))
        
        cap_num = "2 / 10" if f >= 8 else "0 / 10"
        cap_col = (16, 185, 129, 255) if f >= 8 else (15, 23, 42, 255)
        draw.text((60, card_y + 60), f"BLACK: {cap_num} STONES", fill=cap_col, font=get_font(18, bold=True, mono=True))
        draw.text((60, card_y + 95), "Win condition: 10 stones (5 pairs) captured", fill=(100, 116, 139, 255), font=get_font(10))

        # Right Card: Game Status
        draw.rounded_rectangle([40 + card_w + 20, card_y, W - 40, card_y + card_h], radius=8, fill=(239, 246, 255, 255), outline=(37, 99, 235, 255), width=2)
        draw.text((40 + card_w + 40, card_y + 24), "TACTICAL STATUS", fill=(37, 99, 235, 255), font=get_font(11, bold=True))
        
        if f < 4:
            st_line1 = "VULNERABLE WHITE PAIR"
            st_line2 = "Pattern: [Me] [Opp] [Opp] [Empty]"
            st_col = (245, 158, 11, 255)
        elif f < 14:
            st_line1 = "FLANK COMPLETED! CAPTURE!"
            st_line2 = "Stones permanently removed from Goban"
            st_col = (220, 38, 38, 255)
        else:
            st_line1 = "+1 PAIR RECORDED (+30,000 pts)"
            st_line2 = "Board state updated in < 0.1ms"
            st_col = (16, 185, 129, 255)

        draw.text((40 + card_w + 40, card_y + 60), st_line1, fill=st_col, font=get_font(14, bold=True))
        draw.text((40 + card_w + 40, card_y + 95), st_line2, fill=(15, 23, 42, 255), font=get_font(10, bold=True))

        frames.append(img.convert('RGB'))

    frames[0].save('/Users/mac/GOGO/media/smart_capture_trap.gif', save_all=True, append_images=frames[1:], duration=160, loop=0)
    print("Successfully generated media/smart_capture_trap.gif")

create_smart_funnel_gif()
create_smart_alphabeta_gif()
create_smart_timeline_gif()
create_smart_capture_gif()
