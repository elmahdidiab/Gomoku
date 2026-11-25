import os
import math
from PIL import Image, ImageDraw, ImageFont

os.makedirs('/Users/mac/GOGO/media', exist_ok=True)
os.makedirs('/Users/mac/GOGO/assets', exist_ok=True)

# Helper for fonts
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
# 1. GENERATE GUI PREVIEW (Authentic 1:1 replica matching GUI.cpp)
# ─────────────────────────────────────────────────────────────────────────────
def generate_gui_preview():
    W, H = 1140, 800
    BOARD_AREA = 800
    SIDEBAR_W = 340
    CELL_SIZE = 40
    BOARD_PAD = 40

    img = Image.new('RGBA', (W, H), (9, 10, 16, 255))
    draw = ImageDraw.Draw(img)

    # 1. Outer Mahogany Frame
    draw.rounded_rectangle([4, 4, BOARD_AREA - 4, BOARD_AREA - 4], radius=12, fill=(50, 28, 14, 255), outline=(30, 16, 8, 255), width=3)
    # 2. Rich warm Goban surface
    draw.rounded_rectangle([14, 14, BOARD_AREA - 14, BOARD_AREA - 14], radius=8, fill=(190, 130, 70, 255))

    # Horizontal wood grain texture
    for y in range(14, BOARD_AREA - 14, 3):
        phase = (y * 3) % 80
        mod = phase if phase < 40 else 80 - phase
        grain_color = (175 + mod // 4, 118 + mod // 5, 58 + mod // 6, 255)
        draw.line([(14, y), (BOARD_AREA - 14, y)], fill=grain_color, width=2)

    # Inner board border
    draw.rounded_rectangle([BOARD_PAD - 6, BOARD_PAD - 6, BOARD_PAD + 18 * CELL_SIZE + 6, BOARD_PAD + 18 * CELL_SIZE + 6],
                           radius=4, outline=(45, 24, 10, 230), width=2)

    # Grid lines (19x19)
    grid_col = (40, 22, 10, 240)
    for i in range(19):
        pos = BOARD_PAD + i * CELL_SIZE
        draw.line([(pos, BOARD_PAD), (pos, BOARD_PAD + 18 * CELL_SIZE)], fill=grid_col, width=1)
        draw.line([(BOARD_PAD, pos), (BOARD_PAD + 18 * CELL_SIZE, pos)], fill=grid_col, width=1)

    # Star points (hoshi) at (3,3), (3,9), (3,15), (9,3), (9,9), (9,15), (15,3), (15,9), (15,15)
    star_coords = [3, 9, 15]
    for r in star_coords:
        for c in star_coords:
            cx = BOARD_PAD + c * CELL_SIZE
            cy = BOARD_PAD + r * CELL_SIZE
            draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(35, 18, 8, 255))

    # Coordinates
    coord_font = get_font(12, bold=True, mono=True)
    letters = "ABCDEFGHJKLMNOPQRST"
    for i in range(19):
        cx = BOARD_PAD + i * CELL_SIZE
        cy = BOARD_PAD + i * CELL_SIZE
        # Top letter
        draw.text((cx, BOARD_PAD - 20), letters[i], fill=(75, 42, 16, 240), font=coord_font, anchor="mm")
        # Left number
        draw.text((BOARD_PAD - 18, cy), str(19 - i), fill=(75, 42, 16, 240), font=coord_font, anchor="mm")

    # Stone drawing helper
    def draw_stone(cx, cy, player, radius=17):
        # Drop shadow
        draw.ellipse([cx - radius + 2, cy - radius + 3, cx + radius + 4, cy + radius + 4], fill=(20, 10, 5, 120))
        if player == 1: # BLACK
            # Gradient base
            draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=(24, 25, 30, 255), outline=(10, 10, 12, 255), width=1)
            # Specular highlight
            hl_r = radius * 0.45
            draw.ellipse([cx - hl_r - 2, cy - hl_r - 3, cx - 1, cy - 2], fill=(85, 90, 105, 180))
        else: # WHITE
            # Marble white
            draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=(238, 240, 245, 255), outline=(170, 175, 185, 255), width=1)
            hl_r = radius * 0.45
            draw.ellipse([cx - hl_r - 2, cy - hl_r - 3, cx - 1, cy - 2], fill=(255, 255, 255, 230))

    # Mid-game Stones Configuration
    # Black is 1, White is 2
    stones = {
        # Center cluster
        (9, 9): 1, (9, 10): 2, (10, 9): 2, (10, 10): 1,
        (8, 9): 1, (7, 9): 1, (6, 9): 1, # Black vertical threat
        (9, 8): 2, (9, 7): 2, (9, 11): 2, # White horizontal
        (11, 9): 2, # White block
        (10, 11): 1, (11, 12): 1, (12, 13): 1, # Black diagonal
        (8, 11): 2, (7, 12): 2, # White defense
        (8, 8): 1, (7, 7): 1, (11, 10): 2, (12, 10): 2,
        (13, 10): 1, # Black capture threat flank!
        (10, 8): 1, (11, 8): 2, (12, 8): 2, (13, 8): 1, # Captured flank scenario
        (10, 7): 1, (8, 10): 2, (6, 11): 1, (5, 9): 2, # Strategic blocks
    }

    for (r, c), p in stones.items():
        cx = BOARD_PAD + c * CELL_SIZE
        cy = BOARD_PAD + r * CELL_SIZE
        draw_stone(cx, cy, p)

    # Last Move Marker at (13, 8) - Black stone
    lm_r, lm_c = 13, 8
    lm_x = BOARD_PAD + lm_c * CELL_SIZE
    lm_y = BOARD_PAD + lm_r * CELL_SIZE
    draw.ellipse([lm_x - 19, lm_y - 19, lm_x + 19, lm_y + 19], outline=(255, 255, 255, 240), width=2)
    draw.ellipse([lm_x - 11, lm_y - 11, lm_x + 11, lm_y + 11], outline=(255, 255, 255, 240), width=2)

    # Hint Marker at (5, 9) or (7, 10) - Suggested counter-move
    h_r, h_c = 7, 10
    hx = BOARD_PAD + h_c * CELL_SIZE
    hy = BOARD_PAD + h_r * CELL_SIZE
    draw.ellipse([hx - 19, hy - 19, hx + 19, hy + 19], outline=(0, 230, 245, 230), width=3)
    draw.ellipse([hx - 11, hy - 11, hx + 11, hy + 11], outline=(50, 245, 255, 200), width=2)
    draw.ellipse([hx - 4, hy - 4, hx + 4, hy + 4], fill=(220, 255, 255, 255))
    hint_font = get_font(11, bold=True)
    draw.text((hx, hy - 28), "HINT", fill=(0, 230, 245, 255), font=hint_font, anchor="mm")

    # ─────────────────────────────────────────────────────────────
    # SIDEBAR RENDERING
    # ─────────────────────────────────────────────────────────────
    sx = BOARD_AREA
    draw.rectangle([sx, 0, W, H], fill=(13, 16, 26, 255))
    draw.line([(sx, 0), (sx, H)], fill=(38, 48, 72, 255), width=2)

    cx = sx + SIDEBAR_W // 2
    py = 28

    # Title
    t_font = get_font(26, bold=True)
    draw.text((cx, py), "GOMOKU", fill=(248, 250, 252, 255), font=t_font, anchor="mm")
    py += 24
    sub_font = get_font(13, bold=True)
    draw.text((cx, py), "PRO EDITION  19x19", fill=(100, 116, 139, 255), font=sub_font, anchor="mm")
    py += 18
    draw.rounded_rectangle([sx + 25, py, sx + SIDEBAR_W - 25, py + 2], radius=1, fill=(30, 41, 59, 255))
    py += 16

    card_font_title = get_font(11, bold=True)
    card_font_val = get_font(13, bold=True)

    # Current Turn Card
    draw.rounded_rectangle([sx + 25, py, sx + SIDEBAR_W - 25, py + 54], radius=8, fill=(20, 25, 40, 255), outline=(245, 158, 11, 220), width=1)
    draw.text((cx, py + 14), "CURRENT TURN", fill=(148, 163, 184, 255), font=card_font_title, anchor="mm")
    draw_stone(cx - 65, py + 36, 1, radius=9)
    draw.text((cx - 45, py + 36), "BLACK (HUMAN)", fill=(245, 158, 11, 255), font=card_font_val, anchor="lm")
    py += 68

    # Match Scoreboard Card
    draw.rounded_rectangle([sx + 25, py, sx + SIDEBAR_W - 25, py + 54], radius=8, fill=(18, 24, 38, 255), outline=(56, 189, 248, 140), width=1)
    draw.text((cx, py + 14), "MATCH SCOREBOARD", fill=(148, 163, 184, 255), font=card_font_title, anchor="mm")
    draw_stone(sx + 50, py + 36, 1, radius=8)
    draw.text((sx + 65, py + 36), "BLACK: 2", fill=(245, 158, 11, 255), font=card_font_val, anchor="lm")
    draw.text((cx, py + 36), "VS", fill=(148, 163, 184, 255), font=card_font_title, anchor="mm")
    draw_stone(sx + 195, py + 36, 2, radius=8)
    draw.text((sx + 210, py + 36), "WHITE: 1", fill=(56, 189, 248, 255), font=card_font_val, anchor="lm")
    py += 68

    # Captured Stones Card
    draw.rounded_rectangle([sx + 25, py, sx + SIDEBAR_W - 25, py + 54], radius=8, fill=(20, 25, 40, 255), outline=(38, 48, 72, 255), width=1)
    draw.text((cx, py + 14), "CAPTURED STONES (PAIRS)", fill=(148, 163, 184, 255), font=card_font_title, anchor="mm")
    draw_stone(sx + 50, py + 36, 1, radius=8)
    draw.text((sx + 65, py + 36), "BLACK: 2/10", fill=(226, 232, 240, 255), font=card_font_val, anchor="lm")
    draw.text((cx, py + 36), "|", fill=(71, 85, 105, 255), font=card_font_title, anchor="mm")
    draw_stone(sx + 195, py + 36, 2, radius=8)
    draw.text((sx + 210, py + 36), "WHITE: 0/10", fill=(226, 232, 240, 255), font=card_font_val, anchor="lm")
    py += 68

    # AI Timer Card
    timer_font = get_font(13, bold=True, mono=True)
    draw.rounded_rectangle([sx + 25, py, sx + SIDEBAR_W - 25, py + 42], radius=8, fill=(18, 22, 36, 255), outline=(56, 189, 248, 200), width=1)
    draw.text((cx, py + 21), "AI TIMER: 448.2 MS  (DEPTH 10)", fill=(56, 189, 248, 255), font=timer_font, anchor="mm")
    py += 54

    # Move Counter Info
    info_font = get_font(12, bold=True)
    draw.text((cx, py), "MOVES: 24   |   LAST: J8", fill=(148, 163, 184, 255), font=info_font, anchor="mm")
    py += 26

    # Action Buttons
    btn_w = SIDEBAR_W - 50
    btn_x = sx + 25

    def draw_button(bx, by, bw, bh, text, active=False, accent=False):
        b_font = get_font(12, bold=True)
        if active:
            draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=6, fill=(30, 58, 100, 255), outline=(56, 189, 248, 255), width=2)
            draw.text((bx + bw // 2, by + bh // 2), text, fill=(255, 255, 255, 255), font=b_font, anchor="mm")
        elif accent:
            draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=6, fill=(16, 40, 55, 255), outline=(0, 220, 240, 200), width=1)
            draw.text((bx + bw // 2, by + bh // 2), text, fill=(0, 230, 245, 255), font=b_font, anchor="mm")
        else:
            draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=6, fill=(24, 30, 48, 255), outline=(51, 65, 85, 255), width=1)
            draw.text((bx + bw // 2, by + bh // 2), text, fill=(226, 232, 240, 255), font=b_font, anchor="mm")

    # Mode Buttons
    half_w = (btn_w - 10) // 2
    draw_button(btn_x, py, half_w, 36, "VS FRIEND", active=False)
    draw_button(btn_x + half_w + 10, py, half_w, 36, "VS AI", active=True)
    py += 44

    # Hint Button
    draw_button(btn_x, py, btn_w, 38, "💡 SUGGEST MOVE (HINT)", accent=True)
    py += 46

    # Undo Button
    draw_button(btn_x, py, btn_w, 38, "↩ UNDO LAST MOVE", active=False)
    py += 46

    # Restart Button
    draw_button(btn_x, py, btn_w, 38, "🔄 RESTART GAME", active=False)

    img.save('/Users/mac/GOGO/media/gui_preview.png')
    img.save('/Users/mac/GOGO/assets/gui_preview.png')
    print("Successfully generated media/gui_preview.png and assets/gui_preview.png")

# ─────────────────────────────────────────────────────────────────────────────
# 2. GENERATE RULES & GAME MECHANICS INFOGRAPHIC
# ─────────────────────────────────────────────────────────────────────────────
def generate_rules_diagram():
    W, H = 1200, 720
    img = Image.new('RGBA', (W, H), (15, 18, 28, 255))
    draw = ImageDraw.Draw(img)

    # Header
    title_font = get_font(28, bold=True)
    sub_font = get_font(14)
    draw.text((W // 2, 38), "GOMOKU ENGINE — RULES & TACTICAL MECHANICS", fill=(248, 250, 252, 255), font=title_font, anchor="mm")
    draw.text((W // 2, 70), "Strict enforcement of 42 School Ninuki-Renju / Pente variant specifications", fill=(148, 163, 184, 255), font=sub_font, anchor="mm")

    # Three Columns for Rules
    col_w = 360
    col_h = 560
    start_y = 110

    columns = [
        {
            "x": 30,
            "title": "1. PAIR CAPTURE (NINUKI-RENJU)",
            "subtitle": "Flank opponent pair to capture & eliminate",
            "badge": "10 Stones (5 Pairs) = Win",
            "accent": (245, 158, 11, 255),
            "type": "capture"
        },
        {
            "x": 420,
            "title": "2. ENDGAME CAPTURE DEFERRAL",
            "subtitle": "pendingWin State: 5-in-a-row with vulnerability",
            "badge": "Alignment can be broken by capture",
            "accent": (56, 189, 248, 255),
            "type": "deferral"
        },
        {
            "x": 810,
            "title": "3. DOUBLE-THREE RESTRICTION",
            "subtitle": "Forbidden to form 2 open threes at once",
            "badge": "Legal if move makes a capture",
            "accent": (239, 68, 68, 255),
            "type": "double_three"
        }
    ]

    card_t_font = get_font(14, bold=True)
    card_sub_font = get_font(11)
    body_font = get_font(12)
    badge_font = get_font(11, bold=True)

    for col in columns:
        bx = col["x"]
        by = start_y
        draw.rounded_rectangle([bx, by, bx + col_w, by + col_h], radius=10, fill=(22, 27, 44, 255), outline=col["accent"], width=2)
        
        # Header
        draw.text((bx + col_w // 2, by + 26), col["title"], fill=col["accent"], font=card_t_font, anchor="mm")
        draw.text((bx + col_w // 2, by + 48), col["subtitle"], fill=(148, 163, 184, 255), font=card_sub_font, anchor="mm")

        # Badge
        draw.rounded_rectangle([bx + 20, by + 68, bx + col_w - 20, by + 94], radius=6, fill=(15, 20, 32, 255), outline=col["accent"], width=1)
        draw.text((bx + col_w // 2, by + 81), col["badge"], fill=col["accent"], font=badge_font, anchor="mm")

        # Mini Goban Canvas inside card
        board_x = bx + 30
        board_y = by + 115
        board_w = 300
        board_h = 240
        draw.rounded_rectangle([board_x, board_y, board_x + board_w, board_y + board_h], radius=8, fill=(185, 125, 65, 255), outline=(40, 20, 10, 255), width=2)

        # Draw grid inside mini Goban (6x5 grid)
        cell_sz = 40
        gx_start = board_x + 30
        gy_start = board_y + 30
        for i in range(7):
            draw.line([(gx_start + i * cell_sz, gy_start), (gx_start + i * cell_sz, gy_start + 4 * cell_sz)], fill=(50, 25, 12, 220), width=1)
        for j in range(5):
            draw.line([(gx_start, gy_start + j * cell_sz), (gx_start + 6 * cell_sz, gy_start + j * cell_sz)], fill=(50, 25, 12, 220), width=1)

        def draw_mini_stone(gx, gy, player, marked=False, mark_text=""):
            sx = gx_start + gx * cell_sz
            sy = gy_start + gy * cell_sz
            r = 14
            draw.ellipse([sx - r + 2, sy - r + 2, sx + r + 2, sy + r + 2], fill=(20, 10, 5, 100))
            if player == 1: # Black
                draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(25, 25, 30, 255))
                draw.ellipse([sx - 6, sy - 6, sx - 2, sy - 2], fill=(80, 85, 95, 200))
            else: # White
                draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(240, 240, 245, 255))
                draw.ellipse([sx - 6, sy - 6, sx - 2, sy - 2], fill=(255, 255, 255, 220))
            if marked:
                draw.ellipse([sx - r - 2, sy - r - 2, sx + r + 2, sy + r + 2], outline=(239, 68, 68, 255), width=2)
                draw.line([(sx - 8, sy - 8), (sx + 8, sy + 8)], fill=(239, 68, 68, 255), width=2)
                draw.line([(sx - 8, sy + 8), (sx + 8, sy - 8)], fill=(239, 68, 68, 255), width=2)
            if mark_text:
                m_font = get_font(11, bold=True)
                draw.text((sx, sy - 22), mark_text, fill=(255, 255, 255, 255), font=m_font, anchor="mm")

        # Specific illustration per column
        if col["type"] == "capture":
            # Scenario: Black flanks White pair [Black][White][White][Black]
            draw_mini_stone(1, 2, 1) # Black
            draw_mini_stone(2, 2, 2, marked=True) # White (Captured)
            draw_mini_stone(3, 2, 2, marked=True) # White (Captured)
            draw_mini_stone(4, 2, 1, mark_text="MOVE") # Black placed here!
            
            # Arrows & description
            desc_y = by + 375
            desc_lines = [
                "• Flanking pattern: [Player][Opp][Opp][Player]",
                "• Exactly 2 opponent stones captured.",
                "• Removed from board permanently.",
                "• First player to capture 5 pairs (10 stones)",
                "  achieves immediate GAME VICTORY.",
                "• One cannot 'move into' a suicide capture."
            ]
            for dl in desc_lines:
                draw.text((bx + 20, desc_y), dl, fill=(203, 213, 225, 255), font=body_font)
                desc_y += 24

        elif col["type"] == "deferral":
            # Scenario: 5 aligned, but White can flank Black pair
            draw_mini_stone(1, 2, 1)
            draw_mini_stone(2, 2, 1) # Flankable
            draw_mini_stone(3, 2, 1) # Flankable
            draw_mini_stone(4, 2, 1)
            draw_mini_stone(5, 2, 1, mark_text="5-LINE")
            draw_mini_stone(4, 1, 2) # Opponent threat
            
            desc_y = by + 375
            desc_lines = [
                "• Standard Gomoku: 5-in-a-row wins instantly.",
                "• Ninuki Rule: If 5-line is capturable by opponent",
                "  on immediate next move, win is DEFERRED.",
                "• Sets pendingWin = true.",
                "• If opponent breaks alignment via capture:",
                "  Game continues!",
                "• If opponent fails to break it: Player wins."
            ]
            for dl in desc_lines:
                draw.text((bx + 20, desc_y), dl, fill=(203, 213, 225, 255), font=body_font)
                desc_y += 24

        elif col["type"] == "double_three":
            # Scenario: Move creates .XXX. and .XX.X.
            draw_mini_stone(3, 2, 1, mark_text="ILLEGAL") # Intersection
            draw_mini_stone(2, 2, 1)
            draw_mini_stone(1, 2, 1) # Horizontal three
            draw_mini_stone(3, 1, 1)
            draw_mini_stone(3, 0, 1) # Vertical three
            
            desc_y = by + 375
            desc_lines = [
                "• Free-three: 3 stones that can become an",
                "  unblockable open four (.XXXX.).",
                "• Patterns: .XXX. , .XX.X. , .X.XX.",
                "• Creating TWO simultaneous free-threes is",
                "  FORBIDDEN (illegal move rejected).",
                "• EXEMPTION: Legal if the move simultaneously",
                "  captures an opponent pair!"
            ]
            for dl in desc_lines:
                draw.text((bx + 20, desc_y), dl, fill=(203, 213, 225, 255), font=body_font)
                desc_y += 24

    img.save('/Users/mac/GOGO/media/rules_ninuki_renju.png')
    print("Successfully generated media/rules_ninuki_renju.png")

# ─────────────────────────────────────────────────────────────────────────────
# 3. GENERATE SEARCH ARCHITECTURE & PERFORMANCE DIAGRAM
# ─────────────────────────────────────────────────────────────────────────────
def generate_search_diagram():
    W, H = 1200, 700
    img = Image.new('RGBA', (W, H), (12, 15, 25, 255))
    draw = ImageDraw.Draw(img)

    title_font = get_font(28, bold=True)
    sub_font = get_font(14)
    draw.text((W // 2, 38), "ADVERSARIAL SEARCH ENGINE ARCHITECTURE", fill=(248, 250, 252, 255), font=title_font, anchor="mm")
    draw.text((W // 2, 70), "Sub-500ms Negamax Tree Search with Alpha-Beta Pruning & Iterative Deepening", fill=(148, 163, 184, 255), font=sub_font, anchor="mm")

    # Flowchart Blocks
    stages = [
        {
            "step": "STAGE 1",
            "title": "Radius-2 Proximity Filter",
            "desc": "361 Board Intersections\nPruned to 10-20 Candidates\nDiscards uninformative squares",
            "badge": "95% Space Reduction",
            "color": (59, 130, 246, 255),
            "x": 40, "y": 120, "w": 250, "h": 220
        },
        {
            "step": "STAGE 2",
            "title": "Zero-Allocation Heuristic",
            "desc": "fastEval() & getRankedMoves()\nOffensive & defensive patterns\nZero heap copies in hot path",
            "badge": "Sub-10ms Move Ordering",
            "color": (16, 185, 129, 255),
            "x": 330, "y": 120, "w": 250, "h": 220
        },
        {
            "step": "STAGE 3",
            "title": "Iterative Deepening",
            "desc": "Depth 1 -> 2 -> 3 -> ... -> N\nCommits best completed depth\nFail-safe fallback move buffer",
            "badge": "Adaptive Tree Expansion",
            "color": (245, 158, 11, 255),
            "x": 620, "y": 120, "w": 250, "h": 220
        },
        {
            "step": "STAGE 4",
            "title": "Alpha-Beta Cutoffs & Hard Wall",
            "desc": "Negamax zero-sum search\nAlpha-Beta: O(b^d) -> O(b^(d/2))\ntimesUp() wall at 450.0ms",
            "badge": "Sub-500ms Guaranteed",
            "color": (139, 92, 246, 255),
            "x": 910, "y": 120, "w": 250, "h": 220
        }
    ]

    st_font = get_font(12, bold=True)
    card_t_font = get_font(15, bold=True)
    body_font = get_font(12)
    badge_font = get_font(11, bold=True)

    for i, st in enumerate(stages):
        bx, by, bw, bh = st["x"], st["y"], st["w"], st["h"]
        draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=10, fill=(19, 24, 38, 255), outline=st["color"], width=2)
        
        # Header
        draw.text((bx + 16, by + 20), st["step"], fill=st["color"], font=st_font)
        draw.text((bx + 16, by + 46), st["title"], fill=(248, 250, 252, 255), font=card_t_font)
        
        # Desc lines
        dy = by + 80
        for line in st["desc"].split('\n'):
            draw.text((bx + 16, dy), line, fill=(148, 163, 184, 255), font=body_font)
            dy += 22

        # Badge
        draw.rounded_rectangle([bx + 14, by + bh - 40, bx + bw - 14, by + bh - 12], radius=6, fill=(13, 16, 26, 255), outline=st["color"], width=1)
        draw.text((bx + bw // 2, by + bh - 26), st["badge"], fill=st["color"], font=badge_font, anchor="mm")

        # Connective arrow to next stage
        if i < len(stages) - 1:
            ax = bx + bw + 8
            ay = by + bh // 2
            draw.polygon([(ax + 20, ay), (ax, ay - 8), (ax, ay + 8)], fill=(100, 116, 139, 255))
            draw.line([(bx + bw, ay), (ax, ay)], fill=(100, 116, 139, 255), width=2)

    # Lower Section: Search Tree Visualization Graphic
    tree_box_y = 380
    tree_box_h = 280
    draw.rounded_rectangle([40, tree_box_y, W - 40, tree_box_y + tree_box_h], radius=10, fill=(18, 22, 34, 255), outline=(51, 65, 85, 255), width=1)

    t_header_font = get_font(14, bold=True)
    draw.text((60, tree_box_y + 24), "ALPHA-BETA BRANCH PRUNING TREE VISUALIZATION", fill=(56, 189, 248, 255), font=t_header_font)

    # Draw stylized tree
    root_x, root_y = W // 2, tree_box_y + 65
    draw.ellipse([root_x - 16, root_y - 16, root_x + 16, root_y + 16], fill=(59, 130, 246, 255), outline=(255, 255, 255, 255), width=2)
    draw.text((root_x, root_y), "ROOT", fill=(255, 255, 255, 255), font=get_font(10, bold=True), anchor="mm")

    # Depth 1 nodes
    d1_y = root_y + 60
    d1_xs = [root_x - 300, root_x - 100, root_x + 100, root_x + 300]
    labels_d1 = ["M1 (+850)", "M2 (+1200)", "M3 (+400)", "M4 (-200)"]

    for i, x in enumerate(d1_xs):
        # Line from root
        is_best = (i == 1)
        line_col = (16, 185, 129, 255) if is_best else (71, 85, 105, 255)
        line_w = 3 if is_best else 1
        draw.line([(root_x, root_y + 16), (x, d1_y - 14)], fill=line_col, width=line_w)

        node_col = (16, 185, 129, 255) if is_best else (30, 41, 59, 255)
        draw.ellipse([x - 14, d1_y - 14, x + 14, d1_y + 14], fill=node_col, outline=(148, 163, 184, 255), width=1)
        draw.text((x, d1_y + 24), labels_d1[i], fill=(226, 232, 240, 255), font=get_font(11, bold=is_best), anchor="mm")

        # Depth 2 nodes & Cutoffs
        d2_y = d1_y + 70
        child_xs = [x - 45, x + 45]
        for j, cx in enumerate(child_xs):
            if i == 0 or i == 1:
                # Evaluated branch
                draw.line([(x, d1_y + 14), (cx, d2_y - 10)], fill=(71, 85, 105, 255), width=1)
                draw.ellipse([cx - 10, d2_y - 10, cx + 10, d2_y + 10], fill=(51, 65, 85, 255))
            else:
                # PRUNED Branch!
                draw.line([(x, d1_y + 14), (cx, d2_y - 10)], fill=(239, 68, 68, 180), width=1)
                draw.ellipse([cx - 10, d2_y - 10, cx + 10, d2_y + 10], fill=(45, 20, 25, 255), outline=(239, 68, 68, 255), width=1)
                draw.line([(cx - 5, d2_y - 5), (cx + 5, d2_y + 5)], fill=(239, 68, 68, 255), width=2)
                draw.line([(cx - 5, d2_y + 5), (cx + 5, d2_y - 5)], fill=(239, 68, 68, 255), width=2)

    # Cutoff legend
    draw.text((W - 240, tree_box_y + 30), "✂ ALPHA-BETA CUTOFF (PRUNED)", fill=(239, 68, 68, 255), font=get_font(11, bold=True))
    draw.text((W - 240, tree_box_y + 50), "★ PRINCIPAL VARIATION (BEST)", fill=(16, 185, 129, 255), font=get_font(11, bold=True))

    img.save('/Users/mac/GOGO/media/search_architecture.png')
    print("Successfully generated media/search_architecture.png")

generate_gui_preview()
generate_rules_diagram()
generate_search_diagram()
