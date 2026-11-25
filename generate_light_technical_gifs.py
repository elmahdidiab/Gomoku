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
# GIF 1 (LIGHT THEME): 10 MOVES AHEAD - ADVERSARIAL CHAIN & TREE EXPLOSION
# ─────────────────────────────────────────────────────────────────────────────
def create_light_10_moves_gif():
    W, H = 840, 520
    frames = []
    total_frames = 20

    for f in range(total_frames):
        # Clean white/slate background
        img = Image.new('RGBA', (W, H), (248, 250, 252, 255))
        draw = ImageDraw.Draw(img)

        # Header
        draw.text((W // 2, 32), "WHAT DOES 'SEARCHING 10 MOVES AHEAD' MEAN?", fill=(15, 23, 42, 255), font=get_font(18, bold=True), anchor="mm")
        draw.text((W // 2, 56), "Simulating alternating turns: AI plays -> Opponent counters -> AI responds...", fill=(100, 116, 139, 255), font=get_font(12), anchor="mm")

        # Top Pipeline: The 10 Alternating Steps
        box_y = 85
        pw = 70
        ph = 70
        spacing = (W - 60 - 10 * pw) // 9
        
        # Current active ply based on frame
        active_ply = min(10, 1 + f // 2)

        for i in range(10):
            bx = 30 + i * (pw + spacing)
            is_ai = (i % 2 == 0)
            is_lit = (i < active_ply)

            # Colors
            if is_lit:
                border_col = (37, 99, 235, 255) if is_ai else (217, 119, 6, 255)
                bg_col = (239, 246, 255, 255) if is_ai else (254, 243, 199, 255)
            else:
                border_col = (203, 213, 225, 255)
                bg_col = (255, 255, 255, 255)

            draw.rounded_rectangle([bx, box_y, bx + pw, box_y + ph], radius=6, fill=bg_col, outline=border_col, width=2 if is_lit else 1)
            
            # Step text
            draw.text((bx + pw // 2, box_y + 14), f"MOVE {i+1}", fill=(100, 116, 139, 255), font=get_font(9, bold=True), anchor="mm")
            
            # Stone icon
            scx = bx + pw // 2
            scy = box_y + 36
            r = 10
            if is_ai:
                draw.ellipse([scx - r, scy - r, scx + r, scy + r], fill=(15, 23, 42, 255))
            else:
                draw.ellipse([scx - r, scy - r, scx + r, scy + r], fill=(255, 255, 255, 255), outline=(100, 116, 139, 255), width=2)

            label = "AI (Me)" if is_ai else "Opponent"
            tcol = (37, 99, 235, 255) if is_ai else (180, 83, 9, 255)
            draw.text((bx + pw // 2, box_y + 56), label, fill=tcol if is_lit else (148, 163, 184, 255), font=get_font(8, bold=True), anchor="mm")

            # Arrow
            if i < 9:
                ax = bx + pw + spacing // 2
                draw.polygon([(ax + 3, box_y + ph // 2), (ax - 3, box_y + ph // 2 - 4), (ax - 3, box_y + ph // 2 + 4)], fill=(148, 163, 184, 255))

        # Bottom Tree Expansion Section
        tree_y = 180
        tree_h = 300
        draw.rounded_rectangle([30, tree_y, W - 30, tree_y + tree_h], radius=10, fill=(255, 255, 255, 255), outline=(226, 232, 240, 255), width=2)

        # Left Column: Step-by-Step Exponential Explosion
        draw.text((55, tree_y + 24), "EXPONENTIAL COMBINATORIAL BLOWUP", fill=(15, 23, 42, 255), font=get_font(13, bold=True))
        
        stages = [
            ("Depth 1 (AI Move)", "20 choices", "AI has ~20 tactical candidate moves"),
            ("Depth 2 (Opponent)", "400 outcomes", "Each move has 20 counter-responses (20 x 20)"),
            ("Depth 4 (2 full turns)", "160,000 outcomes", "Tree expands exponentially (20^4)"),
            ("Depth 6 (3 full turns)", "64,000,000 outcomes", "Too large for human calculation (20^6)"),
            ("Depth 10 (5 full turns)", "10,240,000,000,000", "10.2 TRILLION FUTURE PATHS (20^10)")
        ]

        sy = tree_y + 55
        for idx, (d_name, d_count, d_sub) in enumerate(stages):
            is_reached = (active_ply >= (idx * 2 + 1) or idx == 0)
            
            box_bg = (239, 246, 255, 255) if is_reached and idx == 4 else ((248, 250, 252, 255) if is_reached else (255, 255, 255, 255))
            b_border = (220, 38, 38, 255) if (is_reached and idx == 4) else ((37, 99, 235, 255) if is_reached else (226, 232, 240, 255))
            
            draw.rounded_rectangle([50, sy, 460, sy + 38], radius=6, fill=box_bg, outline=b_border, width=1)
            
            draw.text((65, sy + 12), d_name, fill=(15, 23, 42, 255) if is_reached else (148, 163, 184, 255), font=get_font(10, bold=True))
            count_col = (220, 38, 38, 255) if idx == 4 else ((37, 99, 235, 255) if is_reached else (100, 116, 139, 255))
            draw.text((220, sy + 12), d_count, fill=count_col, font=get_font(10, bold=True, mono=True))
            draw.text((65, sy + 25), d_sub, fill=(100, 116, 139, 255), font=get_font(8))
            sy += 44

        # Right Column: The AI's Job Card
        rx = 490
        rw = W - 30 - rx - 20
        draw.rounded_rectangle([rx, tree_y + 20, rx + rw, tree_y + tree_h - 20], radius=8, fill=(241, 245, 249, 255), outline=(37, 99, 235, 255), width=2)
        
        draw.text((rx + 20, tree_y + 40), "THE AI ENGINE'S OBJECTIVE:", fill=(37, 99, 235, 255), font=get_font(12, bold=True))
        
        objective_lines = [
            "1. Look at all 10 Trillion outcomes.",
            "2. Assume the opponent plays their best counter.",
            "3. Find which path guarantees the AI a win.",
            "4. Prune 99.999% of dead ends using math.",
            "5. Deliver the optimal move in < 450 ms!"
        ]
        oy = tree_y + 70
        for ol in objective_lines:
            draw.text((rx + 20, oy), ol, fill=(30, 41, 59, 255), font=get_font(10, bold=True))
            oy += 24

        # Big bottom result pill
        draw.rounded_rectangle([rx + 15, tree_y + tree_h - 65, rx + rw - 15, tree_y + tree_h - 30], radius=6, fill=(16, 185, 129, 255))
        draw.text((rx + rw // 2, tree_y + tree_h - 48), "1 BEST MOVE EXTRACTED IN 448ms", fill=(255, 255, 255, 255), font=get_font(11, bold=True), anchor="mm")

        frames.append(img.convert('RGB'))

    frames[0].save('/Users/mac/GOGO/media/explainer_light_10_moves.gif', save_all=True, append_images=frames[1:], duration=180, loop=0)
    print("Successfully generated media/explainer_light_10_moves.gif")

# ─────────────────────────────────────────────────────────────────────────────
# GIF 2 (LIGHT THEME): HOW ALPHA-BETA PRUNING ACTUALLY WORKS (NUMBERS & SCORES)
# ─────────────────────────────────────────────────────────────────────────────
def create_light_alphabeta_gif():
    W, H = 840, 520
    frames = []
    total_frames = 20

    for f in range(total_frames):
        img = Image.new('RGBA', (W, H), (248, 250, 252, 255))
        draw = ImageDraw.Draw(img)

        # Header
        draw.text((W // 2, 30), "HOW ALPHA-BETA PRUNING ACTUALLY WORKS", fill=(15, 23, 42, 255), font=get_font(18, bold=True), anchor="mm")
        draw.text((W // 2, 54), "Why the AI can skip billions of moves without losing mathematical optimality", fill=(100, 116, 139, 255), font=get_font(12), anchor="mm")

        # Tree Container
        cw, ch = W - 60, 340
        cx, cy = 30, 80
        draw.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=10, fill=(255, 255, 255, 255), outline=(226, 232, 240, 255), width=2)

        # Root Node (AI - MAXIMIZING)
        root_x, root_y = W // 2, cy + 45
        draw.ellipse([root_x - 22, root_y - 22, root_x + 22, root_y + 22], fill=(37, 99, 235, 255))
        draw.text((root_x, root_y), "MAX", fill=(255, 255, 255, 255), font=get_font(10, bold=True), anchor="mm")
        draw.text((root_x, root_y - 30), "AI TURN (Maximize Score)", fill=(37, 99, 235, 255), font=get_font(11, bold=True), anchor="mm")

        # Branch 1 (Move A) vs Branch 2 (Move B)
        b1_x = root_x - 180
        b2_x = root_x + 180
        b_y = root_y + 85

        # Draw Branch A (Explored first)
        draw.line([(root_x, root_y + 22), (b1_x, b_y - 18)], fill=(16, 185, 129, 255), width=3)
        draw.ellipse([b1_x - 18, b_y - 18, b1_x + 18, b_y + 18], fill=(245, 158, 11, 255))
        draw.text((b1_x, b_y), "MIN", fill=(255, 255, 255, 255), font=get_font(9, bold=True), anchor="mm")
        draw.text((b1_x, b_y - 24), "Move A (Tested)", fill=(15, 23, 42, 255), font=get_font(11, bold=True), anchor="mm")

        # Children of Branch A: evaluated scores +50, +70 -> Opponent chooses min (+50)
        c1_xs = [b1_x - 45, b1_x + 45]
        c_y = b_y + 75
        scores_a = ["+50", "+70"]
        for j, cx_pos in enumerate(c1_xs):
            draw.line([(b1_x, b_y + 18), (cx_pos, c_y - 12)], fill=(16, 185, 129, 255), width=2)
            draw.rounded_rectangle([cx_pos - 20, c_y - 12, cx_pos + 20, c_y + 12], radius=4, fill=(240, 253, 244, 255), outline=(16, 185, 129, 255), width=1)
            draw.text((cx_pos, c_y), scores_a[j], fill=(16, 185, 129, 255), font=get_font(10, bold=True), anchor="mm")

        # Badge under Branch A: Guaranteed +50
        draw.rounded_rectangle([b1_x - 85, c_y + 22, b1_x + 85, c_y + 44], radius=4, fill=(240, 253, 244, 255), outline=(16, 185, 129, 255), width=1)
        draw.text((b1_x, c_y + 33), "Move A Guarantee: α = +50", fill=(16, 185, 129, 255), font=get_font(9, bold=True), anchor="mm")

        # Draw Branch B (Tested second)
        b2_line_col = (220, 38, 38, 255) if f >= 8 else (100, 116, 139, 255)
        draw.line([(root_x, root_y + 22), (b2_x, b_y - 18)], fill=b2_line_col, width=2)
        draw.ellipse([b2_x - 18, b_y - 18, b2_x + 18, b_y + 18], fill=(245, 158, 11, 255))
        draw.text((b2_x, b_y), "MIN", fill=(255, 255, 255, 255), font=get_font(9, bold=True), anchor="mm")
        draw.text((b2_x, b_y - 24), "Move B (Testing)", fill=(15, 23, 42, 255), font=get_font(11, bold=True), anchor="mm")

        # Children of Branch B: Child 1 evaluates to +20!
        c2_x1 = b2_x - 45
        c2_x2 = b2_x + 45 # The branch to prune!

        draw.line([(b2_x, b_y + 18), (c2_x1, c_y - 12)], fill=(220, 38, 38, 255) if f >= 5 else (100, 116, 139, 255), width=2)
        draw.rounded_rectangle([c2_x1 - 20, c_y - 12, c2_x1 + 20, c_y + 12], radius=4, fill=(254, 242, 242, 255), outline=(220, 38, 38, 255), width=1)
        draw.text((c2_x1, c_y), "+20", fill=(220, 38, 38, 255), font=get_font(10, bold=True), anchor="mm")

        # Child 2: PRUNED!
        if f >= 8:
            # Cutoff scissors & red dashed line
            draw.line([(b2_x, b_y + 18), (c2_x2, c_y - 12)], fill=(220, 38, 38, 160), width=1)
            draw.rounded_rectangle([c2_x2 - 25, c_y - 14, c2_x2 + 25, c_y + 14], radius=4, fill=(254, 242, 242, 255), outline=(220, 38, 38, 255), width=2)
            draw.text((c2_x2, c_y), "PRUNED", fill=(220, 38, 38, 255), font=get_font(8, bold=True), anchor="mm")
            
            # Big Scissors Icon / Cut symbol
            draw.text((b2_x + 80, c_y - 8), "✂ CUTOFF!", fill=(220, 38, 38, 255), font=get_font(12, bold=True))

            # Explanatory badge
            draw.rounded_rectangle([b2_x - 95, c_y + 22, b2_x + 95, c_y + 44], radius=4, fill=(254, 242, 242, 255), outline=(220, 38, 38, 255), width=1)
            draw.text((b2_x, c_y + 33), "Move B is <= +20 (Worse than Move A!)", fill=(220, 38, 38, 255), font=get_font(8, bold=True), anchor="mm")
        else:
            draw.line([(b2_x, b_y + 18), (c2_x2, c_y - 12)], fill=(203, 213, 225, 255), width=1)
            draw.rounded_rectangle([c2_x2 - 20, c_y - 12, c2_x2 + 20, c_y + 12], radius=4, fill=(248, 250, 252, 255), outline=(203, 213, 225, 255), width=1)
            draw.text((c2_x2, c_y), "?", fill=(148, 163, 184, 255), font=get_font(10, bold=True), anchor="mm")

        # Bottom Rule Explanation Box
        bot_y = cy + ch + 15
        draw.rounded_rectangle([30, bot_y, W - 30, H - 20], radius=8, fill=(241, 245, 249, 255), outline=(37, 99, 235, 255), width=1)
        
        draw.text((45, bot_y + 18), "WHY CAN WE SAFELY SKIP CHILD 2?", fill=(37, 99, 235, 255), font=get_font(11, bold=True))
        draw.text((45, bot_y + 38), "1. Move A already guarantees the AI at least +50.", fill=(15, 23, 42, 255), font=get_font(10))
        draw.text((45, bot_y + 54), "2. In Move B, the opponent can force a score of +20 (worse for AI). Opponent will never let AI get more than +20 here.", fill=(15, 23, 42, 255), font=get_font(10))
        draw.text((45, bot_y + 70), "3. Therefore, Move B can NEVER beat Move A. No need to calculate Child 2! Slashes 99.999% of moves.", fill=(220, 38, 38, 255), font=get_font(10, bold=True))

        frames.append(img.convert('RGB'))

    frames[0].save('/Users/mac/GOGO/media/explainer_light_alphabeta.gif', save_all=True, append_images=frames[1:], duration=170, loop=0)
    print("Successfully generated media/explainer_light_alphabeta.gif")

# ─────────────────────────────────────────────────────────────────────────────
# GIF 3 (LIGHT THEME): RADIUS-2 PROXIMITY RADAR (361 -> 15 CANDIDATES)
# ─────────────────────────────────────────────────────────────────────────────
def create_light_proximity_radar_gif():
    W, H = 840, 520
    frames = []
    total_frames = 20

    for f in range(total_frames):
        img = Image.new('RGBA', (W, H), (248, 250, 252, 255))
        draw = ImageDraw.Draw(img)

        # Header
        draw.text((W // 2, 30), "CANDIDATE MOVE RADAR (RADIUS-2 FILTER)", fill=(15, 23, 42, 255), font=get_font(18, bold=True), anchor="mm")
        draw.text((W // 2, 54), "How the engine instantly eliminates 95% of empty board intersections", fill=(100, 116, 139, 255), font=get_font(12), anchor="mm")

        # Board container on left
        bw, bh = 380, 380
        bx, by = 40, 85
        # Warm kaya board
        draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=8, fill=(245, 218, 175, 255), outline=(180, 120, 60, 255), width=2)

        # Grid (11x11 visual grid representing a 19x19 board window)
        cell_sz = 30
        gx0 = bx + 25
        gy0 = by + 25
        grid_dim = 11

        for i in range(grid_dim):
            pos_x = gx0 + i * cell_sz
            pos_y = gy0 + i * cell_sz
            draw.line([(pos_x, gy0), (pos_x, gy0 + (grid_dim - 1) * cell_sz)], fill=(160, 110, 50, 200), width=1)
            draw.line([(gx0, pos_y), (gx0 + (grid_dim - 1) * cell_sz, pos_y)], fill=(160, 110, 50, 200), width=1)

        # Stones placed in center: (5,5) Black, (5,6) White, (6,5) White
        stones = [(5, 5, 1), (5, 6, 2), (6, 5, 2)]

        # Animation Phases:
        # f < 8: All squares highlighted as "361 possible moves (Too slow!)"
        # f >= 8: Radius-2 blue window appears! Outside squares turn gray/faded.
        radar_on = (f >= 7)

        # Draw empty cell dots
        for r in range(grid_dim):
            for c in range(grid_dim):
                # Check distance to nearest stone
                min_dist = min(max(abs(r - sr), abs(c - sc)) for sr, sc, _ in stones)
                cx_pos = gx0 + c * cell_sz
                cy_pos = gy0 + r * cell_sz

                is_stone = any(r == sr and c == sc for sr, sc, _ in stones)
                if is_stone:
                    continue

                if not radar_on:
                    # Red dots everywhere: 361 moves
                    draw.ellipse([cx_pos - 3, cy_pos - 3, cx_pos + 3, cy_pos + 3], fill=(220, 38, 38, 160))
                else:
                    if min_dist <= 2:
                        # Inside Radius-2: Active candidate!
                        draw.ellipse([cx_pos - 4, cy_pos - 4, cx_pos + 4, cy_pos + 4], fill=(37, 99, 235, 255))
                    else:
                        # Outside: Pruned! Faded dot
                        draw.ellipse([cx_pos - 2, cy_pos - 2, cx_pos + 2, cy_pos + 2], fill=(200, 170, 130, 120))

        # Radius 2 blue boundary box around active zone
        if radar_on:
            rx1 = gx0 + (5 - 2) * cell_sz - 10
            ry1 = gy0 + (5 - 2) * cell_sz - 10
            rx2 = gx0 + (6 + 2) * cell_sz + 10
            ry2 = gy0 + (6 + 2) * cell_sz + 10
            draw.rounded_rectangle([rx1, ry1, rx2, ry2], radius=6, outline=(37, 99, 235, 255), width=2)
            draw.text((rx1 + 10, ry1 + 6), "Radius <= 2 Tactical Window", fill=(37, 99, 235, 255), font=get_font(9, bold=True))

        # Draw the actual stones
        for sr, sc, sp in stones:
            scx = gx0 + sc * cell_sz
            scy = gy0 + sr * cell_sz
            if sp == 1:
                draw.ellipse([scx - 12, scy - 12, scx + 12, scy + 12], fill=(15, 23, 42, 255))
                draw.ellipse([scx - 5, scy - 5, scx - 1, scy - 1], fill=(80, 90, 110, 200))
            else:
                draw.ellipse([scx - 12, scy - 12, scx + 12, scy + 12], fill=(255, 255, 255, 255), outline=(100, 116, 139, 255), width=2)

        # Right Panel: Explanation Cards
        rw = W - bx - bw - 70
        rx = bx + bw + 30
        draw.rounded_rectangle([rx, by, rx + rw, by + bh], radius=8, fill=(255, 255, 255, 255), outline=(226, 232, 240, 255), width=2)

        draw.text((rx + 20, by + 24), "THE 95% SPACE CUTOFF", fill=(15, 23, 42, 255), font=get_font(13, bold=True))

        # Card 1: Before filter
        c1_border = (203, 213, 225, 255) if radar_on else (220, 38, 38, 255)
        c1_bg = (248, 250, 252, 255) if radar_on else (254, 242, 242, 255)
        draw.rounded_rectangle([rx + 15, by + 55, rx + rw - 15, by + 125], radius=6, fill=c1_bg, outline=c1_border, width=1)
        draw.text((rx + 25, by + 68), "WITHOUT FILTER (Naive):", fill=(220, 38, 38, 255), font=get_font(10, bold=True))
        draw.text((rx + 25, by + 88), "• 361 total board squares evaluated.", fill=(15, 23, 42, 255), font=get_font(10))
        draw.text((rx + 25, by + 104), "• Evaluating empty corners wastes 95% of CPU time.", fill=(100, 116, 139, 255), font=get_font(9))

        # Card 2: After filter
        c2_border = (37, 99, 235, 255) if radar_on else (203, 213, 225, 255)
        c2_bg = (239, 246, 255, 255) if radar_on else (248, 250, 252, 255)
        draw.rounded_rectangle([rx + 15, by + 140, rx + rw - 15, by + 225], radius=6, fill=c2_bg, outline=c2_border, width=2 if radar_on else 1)
        draw.text((rx + 25, by + 153), "WITH RADIUS-2 RADAR (Our Engine):", fill=(37, 99, 235, 255), font=get_font(10, bold=True))
        draw.text((rx + 25, by + 173), "• Only squares within distance <= 2 of stones.", fill=(15, 23, 42, 255), font=get_font(10))
        draw.text((rx + 25, by + 190), "• Discards 345+ irrelevant squares immediately.", fill=(15, 23, 42, 255), font=get_font(10))
        draw.text((rx + 25, by + 206), "• Root candidates shrink: 361 -> 15 MOVES!", fill=(16, 185, 129, 255), font=get_font(10, bold=True))

        # Bottom result box
        draw.rounded_rectangle([rx + 15, by + 245, rx + rw - 15, by + bh - 20], radius=6, fill=(16, 185, 129, 255))
        draw.text((rx + rw // 2, by + 275), "95% SEARCH SPACE ELIMINATED", fill=(255, 255, 255, 255), font=get_font(12, bold=True), anchor="mm")
        draw.text((rx + rw // 2, by + 295), "Before tree recursion even begins!", fill=(240, 253, 244, 255), font=get_font(10), anchor="mm")

        frames.append(img.convert('RGB'))

    frames[0].save('/Users/mac/GOGO/media/explainer_light_proximity_radar.gif', save_all=True, append_images=frames[1:], duration=170, loop=0)
    print("Successfully generated media/explainer_light_proximity_radar.gif")

# ─────────────────────────────────────────────────────────────────────────────
# GIF 4 (LIGHT THEME): PAIR CAPTURE & ENDGAME DEFERRAL
# ─────────────────────────────────────────────────────────────────────────────
def create_light_pair_capture_gif():
    W, H = 840, 520
    frames = []
    total_frames = 20

    for f in range(total_frames):
        img = Image.new('RGBA', (W, H), (248, 250, 252, 255))
        draw = ImageDraw.Draw(img)

        # Header
        draw.text((W // 2, 30), "NINUKI-RENJU PAIR CAPTURE MECHANIC", fill=(15, 23, 42, 255), font=get_font(18, bold=True), anchor="mm")
        draw.text((W // 2, 54), "How flanking opponent stones removes pairs and defer endgame wins", fill=(100, 116, 139, 255), font=get_font(12), anchor="mm")

        # Goban Board on Left
        bw, bh = 400, 360
        bx, by = 40, 85
        draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=8, fill=(245, 218, 175, 255), outline=(180, 120, 60, 255), width=2)

        # 4 intersections on a horizontal line
        cs = 70
        gx0 = bx + 55
        gy0 = by + 130

        # Draw grid
        for i in range(5):
            draw.line([(gx0 + i * cs, gy0 - 70), (gx0 + i * cs, gy0 + 130)], fill=(160, 110, 50, 180), width=1)
        for j in range(4):
            draw.line([(gx0 - 30, gy0 - 70 + j * cs), (gx0 + 4 * cs + 30, gy0 - 70 + j * cs)], fill=(160, 110, 50, 180), width=1)

        def draw_stone(gx, gy, player, marked=False, scale=1.0):
            sx = gx0 + gx * cs
            sy = gy0 + gy * cs
            r = int(24 * scale)
            if r <= 2:
                return
            draw.ellipse([sx - r + 2, sy - r + 2, sx + r + 2, sy + r + 2], fill=(50, 30, 10, 80))
            if player == 1: # Black
                draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(15, 23, 42, 255))
                if r >= 10:
                    draw.ellipse([sx - r // 3, sy - r // 3, sx - 2, sy - 2], fill=(80, 90, 110, 200))
            else: # White
                draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 255, 255, 255), outline=(100, 116, 139, 255), width=2)
                if r >= 10:
                    draw.ellipse([sx - r // 3, sy - r // 3, sx - 2, sy - 2], fill=(255, 255, 255, 220))
            if marked:
                draw.ellipse([sx - r - 4, sy - r - 4, sx + r + 4, sy + r + 4], outline=(220, 38, 38, 255), width=2)
                draw.line([(sx - 10, sy - 10), (sx + 10, sy + 10)], fill=(220, 38, 38, 255), width=3)
                draw.line([(sx - 10, sy + 10), (sx + 10, sy - 10)], fill=(220, 38, 38, 255), width=3)

        # Flanking Pattern: [Black at 0] [White at 1] [White at 2] [Black at 3]
        draw_stone(0, 0, 1) # Black

        # White pair
        if f < 8:
            draw_stone(1, 0, 2)
            draw_stone(2, 0, 2)
        elif f < 13:
            s = max(0.1, 1.0 - (f - 7) * 0.2)
            draw_stone(1, 0, 2, marked=True, scale=s)
            draw_stone(2, 0, 2, marked=True, scale=s)
        # f >= 13: gone!

        # Black plays flanking move at f >= 4
        if f >= 4:
            draw_stone(3, 0, 1)
            draw.ellipse([gx0 + 3 * cs - 32, gy0 - 32, gx0 + 3 * cs + 32, gy0 + 32], outline=(37, 99, 235, 255), width=2)
            draw.text((gx0 + 3 * cs, gy0 - 45), "FLANKING MOVE", fill=(37, 99, 235, 255), font=get_font(9, bold=True), anchor="mm")

        # Bottom board indicator
        if f >= 8:
            draw.rounded_rectangle([bx + 40, by + bh - 55, bx + bw - 40, by + bh - 20], radius=6, fill=(220, 38, 38, 255))
            draw.text((bx + bw // 2, by + bh - 38), "PAIR FLANKED & REMOVED!", fill=(255, 255, 255, 255), font=get_font(11, bold=True), anchor="mm")

        # Right Panel: Step-by-Step Rule Breakdown
        rw = W - bx - bw - 70
        rx = bx + bw + 30
        draw.rounded_rectangle([rx, by, rx + rw, by + bh], radius=8, fill=(255, 255, 255, 255), outline=(226, 232, 240, 255), width=2)

        draw.text((rx + 20, by + 24), "OFFICIAL 42 TOURNAMENT RULES", fill=(15, 23, 42, 255), font=get_font(12, bold=True))

        # Rule 1 Card
        draw.rounded_rectangle([rx + 15, by + 50, rx + rw - 15, by + 130], radius=6, fill=(240, 253, 244, 255), outline=(16, 185, 129, 255), width=1)
        draw.text((rx + 25, by + 62), "1. PAIR CAPTURE (Ninuki):", fill=(16, 185, 129, 255), font=get_font(10, bold=True))
        draw.text((rx + 25, by + 80), "• Flanking [Me][Opp][Opp][Me] removes both stones.", fill=(15, 23, 42, 255), font=get_font(9))
        draw.text((rx + 25, by + 96), "• First player to capture 10 stones (5 pairs) wins!", fill=(15, 23, 42, 255), font=get_font(9))
        c_val = "2 / 10 STONES" if f >= 8 else "0 / 10 STONES"
        draw.text((rx + 25, by + 112), f"• Current Score: Black {c_val}", fill=(37, 99, 235, 255), font=get_font(9, bold=True))

        # Rule 2 Card
        draw.rounded_rectangle([rx + 15, by + 140, rx + rw - 15, by + 225], radius=6, fill=(254, 243, 199, 255), outline=(217, 119, 6, 255), width=1)
        draw.text((rx + 25, by + 152), "2. ENDGAME DEFERRAL (pendingWin):", fill=(180, 83, 9, 255), font=get_font(10, bold=True))
        draw.text((rx + 25, by + 170), "• Aligning 5 stones is NOT an instant win if the", fill=(15, 23, 42, 255), font=get_font(9))
        draw.text((rx + 25, by + 185), "  line can be broken by an immediate pair capture.", fill=(15, 23, 42, 255), font=get_font(9))
        draw.text((rx + 25, by + 203), "• Opponent gets exactly ONE move to defend!", fill=(180, 83, 9, 255), font=get_font(9, bold=True))

        # Rule 3 Card
        draw.rounded_rectangle([rx + 15, by + 235, rx + rw - 15, by + bh - 20], radius=6, fill=(239, 246, 255, 255), outline=(37, 99, 235, 255), width=1)
        draw.text((rx + 25, by + 248), "3. DOUBLE-THREE RESTRICTION:", fill=(37, 99, 235, 255), font=get_font(10, bold=True))
        draw.text((rx + 25, by + 266), "• Moves forming two open threes (.XXX.) are illegal.", fill=(15, 23, 42, 255), font=get_font(9))
        draw.text((rx + 25, by + 284), "• EXEMPTION: Legal if move makes a capture!", fill=(37, 99, 235, 255), font=get_font(9, bold=True))

        frames.append(img.convert('RGB'))

    frames[0].save('/Users/mac/GOGO/media/explainer_light_pair_capture.gif', save_all=True, append_images=frames[1:], duration=180, loop=0)
    print("Successfully generated media/explainer_light_pair_capture.gif")

create_light_10_moves_gif()
create_light_alphabeta_gif()
create_light_proximity_radar_gif()
create_light_pair_capture_gif()
