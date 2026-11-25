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
# ALL RULES IN ONE SINGLE COMPREHENSIVE IMAGE (STATIC + ANIMATED GIF)
# ─────────────────────────────────────────────────────────────────────────────
def draw_mini_board(draw, bx, by, bw, bh, cols=6, rows=5):
    # Warm Kaya wooden board
    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=8, fill=(245, 218, 175, 255), outline=(180, 120, 60, 255), width=2)
    # Grid lines
    cs_x = (bw - 30) // (cols - 1)
    cs_y = (bh - 30) // (rows - 1)
    gx0 = bx + 15
    gy0 = by + 15
    for c in range(cols):
        draw.line([(gx0 + c * cs_x, gy0), (gx0 + c * cs_x, gy0 + (rows - 1) * cs_y)], fill=(160, 110, 50, 180), width=1)
    for r in range(rows):
        draw.line([(gx0, gy0 + r * cs_y), (gx0 + (cols - 1) * cs_x, gy0 + r * cs_y)], fill=(160, 110, 50, 180), width=1)
    return gx0, gy0, cs_x, cs_y

def draw_stone(draw, sx, sy, player, r=13, marked_red=False, marked_green=False, badge_txt="", badge_pos="top"):
    # Drop shadow
    draw.ellipse([sx - r + 2, sy - r + 2, sx + r + 2, sy + r + 2], fill=(60, 40, 20, 70))
    if player == 1: # Black
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(15, 23, 42, 255))
        if r >= 8:
            draw.ellipse([sx - r // 3, sy - r // 3, sx - 2, sy - 2], fill=(80, 90, 110, 200))
    elif player == 2: # White
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 255, 255, 255), outline=(100, 116, 139, 255), width=2)
        if r >= 8:
            draw.ellipse([sx - r // 3, sy - r // 3, sx - 2, sy - 2], fill=(255, 255, 255, 220))
    
    if marked_red:
        draw.ellipse([sx - r - 3, sy - r - 3, sx + r + 3, sy + r + 3], outline=(220, 38, 38, 255), width=2)
        draw.line([(sx - 7, sy - 7), (sx + 7, sy + 7)], fill=(220, 38, 38, 255), width=2)
        draw.line([(sx - 7, sy + 7), (sx + 7, sy - 7)], fill=(220, 38, 38, 255), width=2)

    if marked_green:
        draw.ellipse([sx - r - 3, sy - r - 3, sx + r + 3, sy + r + 3], outline=(16, 185, 129, 255), width=2)

    if badge_txt:
        bw = len(badge_txt) * 6 + 10
        if badge_pos == "right":
            bx1 = sx + r + 6
            by1 = sy - 8
            draw.rounded_rectangle([bx1, by1, bx1 + bw, by1 + 16], radius=3, fill=(15, 23, 42, 255))
            draw.text((bx1 + bw // 2, sy), badge_txt, fill=(255, 255, 255, 255), font=get_font(8, bold=True), anchor="mm")
        elif badge_pos == "bottom":
            by1 = sy + r + 4
            draw.rounded_rectangle([sx - bw // 2, by1, sx + bw // 2, by1 + 14], radius=3, fill=(15, 23, 42, 255))
            draw.text((sx, by1 + 7), badge_txt, fill=(255, 255, 255, 255), font=get_font(8, bold=True), anchor="mm")
        else: # top
            by1 = sy - r - 16
            draw.rounded_rectangle([sx - bw // 2, by1, sx + bw // 2, by1 + 14], radius=3, fill=(15, 23, 42, 255))
            draw.text((sx, by1 + 7), badge_txt, fill=(255, 255, 255, 255), font=get_font(8, bold=True), anchor="mm")

# ─────────────────────────────────────────────────────────────────────────────
# 1. GENERATE STATIC ALL-IN-ONE RULES INFOGRAPHIC (1200 x 820)
# ─────────────────────────────────────────────────────────────────────────────
def generate_all_rules_static(active_highlight=-1):
    W, H = 1200, 840
    img = Image.new('RGBA', (W, H), (248, 250, 252, 255))
    draw = ImageDraw.Draw(img)

    # Top Header
    draw.text((W // 2, 34), "GOMOKU & NINUKI-RENJU — ALL 5 OFFICIAL RULES", fill=(15, 23, 42, 255), font=get_font(24, bold=True), anchor="mm")
    draw.text((W // 2, 60), "Complete rule enforcement required by the 42 School tournament curriculum (19x19 Goban)", fill=(100, 116, 139, 255), font=get_font(12), anchor="mm")

    # Grid of Cards:
    # Top Row: 3 Cards (Rule 1, Rule 2, Rule 3) -> width 360 each
    # Bottom Row: 2 Cards (Rule 4, Rule 5) -> width 550 each

    top_y = 90
    card_h_top = 340
    card_w_top = 360
    gap = 20

    # ── RULE 1: 5-IN-A-ROW (PRIMARY WIN) ──
    c1_x = 40
    c1_border = (37, 99, 235, 255) if active_highlight in (-1, 0) else (203, 213, 225, 255)
    draw.rounded_rectangle([c1_x, top_y, c1_x + card_w_top, top_y + card_h_top], radius=10, fill=(255, 255, 255, 255), outline=c1_border, width=2)
    
    # Header tag
    draw.rounded_rectangle([c1_x + 18, top_y + 16, c1_x + 140, top_y + 38], radius=4, fill=(239, 246, 255, 255), outline=(37, 99, 235, 255), width=1)
    draw.text((c1_x + 79, top_y + 27), "RULE 1: ALIGNMENT", fill=(37, 99, 235, 255), font=get_font(9, bold=True), anchor="mm")
    draw.text((c1_x + card_w_top - 20, top_y + 27), "WIN CONDITION", fill=(16, 185, 129, 255), font=get_font(9, bold=True), anchor="ra")

    draw.text((c1_x + 20, top_y + 52), "5 or More in a Row Wins", fill=(15, 23, 42, 255), font=get_font(13, bold=True))

    # Board 1
    gx, gy, cs_x, cs_y = draw_mini_board(draw, c1_x + 20, top_y + 75, card_w_top - 40, 150, cols=6, rows=5)
    # Draw 5 consecutive black stones
    for c in range(5):
        draw_stone(draw, gx + c * cs_x, gy + 2 * cs_y, 1, r=13, marked_green=(c == 4), badge_txt="WIN!" if c == 2 else "")

    # Bullet descriptions
    d1_y = top_y + 238
    draw.text((c1_x + 20, d1_y), "• Align 5 consecutive stones in any direction", fill=(15, 23, 42, 255), font=get_font(10, bold=True))
    draw.text((c1_x + 20, d1_y + 20), "• Directions: Horizontal, Vertical, or Diagonal", fill=(100, 116, 139, 255), font=get_font(9))
    draw.text((c1_x + 20, d1_y + 38), "• 5 or more (overline) counts as victory", fill=(100, 116, 139, 255), font=get_font(9))
    draw.text((c1_x + 20, d1_y + 56), "• Instant game over (unless capturable)", fill=(37, 99, 235, 255), font=get_font(9, bold=True))

    # ── RULE 2: PAIR CAPTURE (NINUKI-RENJU) ──
    c2_x = c1_x + card_w_top + gap
    c2_border = (16, 185, 129, 255) if active_highlight in (-1, 1) else (203, 213, 225, 255)
    draw.rounded_rectangle([c2_x, top_y, c2_x + card_w_top, top_y + card_h_top], radius=10, fill=(255, 255, 255, 255), outline=c2_border, width=2)
    
    draw.rounded_rectangle([c2_x + 18, top_y + 16, c2_x + 155, top_y + 38], radius=4, fill=(240, 253, 244, 255), outline=(16, 185, 129, 255), width=1)
    draw.text((c2_x + 86, top_y + 27), "RULE 2: PAIR CAPTURE", fill=(16, 185, 129, 255), font=get_font(9, bold=True), anchor="mm")
    draw.text((c2_x + card_w_top - 20, top_y + 27), "10 STONES = WIN", fill=(16, 185, 129, 255), font=get_font(9, bold=True), anchor="ra")

    draw.text((c2_x + 20, top_y + 52), "Flank Enemy Pair to Eliminate", fill=(15, 23, 42, 255), font=get_font(13, bold=True))

    # Board 2: [Black] [White] [White] [Black]
    gx, gy, cs_x, cs_y = draw_mini_board(draw, c2_x + 20, top_y + 75, card_w_top - 40, 150, cols=6, rows=5)
    draw_stone(draw, gx + 1 * cs_x, gy + 2 * cs_y, 1) # Black
    draw_stone(draw, gx + 2 * cs_x, gy + 2 * cs_y, 2, marked_red=True) # White (Captured)
    draw_stone(draw, gx + 3 * cs_x, gy + 2 * cs_y, 2, marked_red=True) # White (Captured)
    draw_stone(draw, gx + 4 * cs_x, gy + 2 * cs_y, 1, badge_txt="FLANK") # Black flanking move

    d2_y = top_y + 238
    draw.text((c2_x + 20, d2_y), "• Pattern: [Me] [Opponent] [Opponent] [Me]", fill=(15, 23, 42, 255), font=get_font(10, bold=True))
    draw.text((c2_x + 20, d2_y + 20), "• Flanked pair is permanently removed from board", fill=(100, 116, 139, 255), font=get_font(9))
    draw.text((c2_x + 20, d2_y + 38), "• Cannot move into suicide capture", fill=(100, 116, 139, 255), font=get_font(9))
    draw.text((c2_x + 20, d2_y + 56), "• First to capture 10 stones (5 pairs) WINS!", fill=(16, 185, 129, 255), font=get_font(9, bold=True))

    # ── RULE 3: ENDGAME CAPTURE DEFERRAL (pendingWin) ──
    c3_x = c2_x + card_w_top + gap
    c3_border = (245, 158, 11, 255) if active_highlight in (-1, 2) else (203, 213, 225, 255)
    draw.rounded_rectangle([c3_x, top_y, c3_x + card_w_top, top_y + card_h_top], radius=10, fill=(255, 255, 255, 255), outline=c3_border, width=2)
    
    draw.rounded_rectangle([c3_x + 18, top_y + 16, c3_x + 165, top_y + 38], radius=4, fill=(254, 243, 199, 255), outline=(245, 158, 11, 255), width=1)
    draw.text((c3_x + 91, top_y + 27), "RULE 3: PENDING WIN", fill=(180, 83, 9, 255), font=get_font(9, bold=True), anchor="mm")
    draw.text((c3_x + card_w_top - 20, top_y + 27), "LAST CHANCE", fill=(220, 38, 38, 255), font=get_font(9, bold=True), anchor="ra")

    draw.text((c3_x + 20, top_y + 52), "5-Line Vulnerable to Capture", fill=(15, 23, 42, 255), font=get_font(13, bold=True))

    # Board 3: 5 aligned, but White can flank a pair within the 5
    gx, gy, cs_x, cs_y = draw_mini_board(draw, c3_x + 20, top_y + 75, card_w_top - 40, 150, cols=6, rows=5)
    for c in range(5):
        draw_stone(draw, gx + c * cs_x, gy + 2 * cs_y, 1) # Black 5-line
    # White flank threat on Black stones at (1,2) and (2,2)
    draw_stone(draw, gx + 2 * cs_x, gy + 1 * cs_y, 2, badge_txt="THREAT") # White above

    d3_y = top_y + 238
    draw.text((c3_x + 20, d3_y), "• Aligning 5 does NOT win if line is breakable", fill=(15, 23, 42, 255), font=get_font(10, bold=True))
    draw.text((c3_x + 20, d3_y + 20), "• Sets pendingWin = true (Defers termination)", fill=(100, 116, 139, 255), font=get_font(9))
    draw.text((c3_x + 20, d3_y + 38), "• Opponent gets exactly 1 turn to break via capture", fill=(100, 116, 139, 255), font=get_font(9))
    draw.text((c3_x + 20, d3_y + 56), "• If broken: Game continues! If not: Player wins", fill=(180, 83, 9, 255), font=get_font(9, bold=True))

    # ── BOTTOM ROW: RULES 4 & 5 (DOUBLE-THREE & EXEMPTION) ──
    bot_y = top_y + card_h_top + gap
    card_h_bot = 350
    card_w_bot = (W - 80 - gap) // 2

    # ── RULE 4: DOUBLE-THREE PROHIBITION ──
    c4_x = 40
    c4_border = (220, 38, 38, 255) if active_highlight in (-1, 3) else (203, 213, 225, 255)
    draw.rounded_rectangle([c4_x, bot_y, c4_x + card_w_bot, bot_y + card_h_bot], radius=10, fill=(255, 255, 255, 255), outline=c4_border, width=2)
    
    draw.rounded_rectangle([c4_x + 18, bot_y + 16, c4_x + 180, bot_y + 38], radius=4, fill=(254, 242, 242, 255), outline=(220, 38, 38, 255), width=1)
    draw.text((c4_x + 99, bot_y + 27), "RULE 4: DOUBLE-THREE", fill=(220, 38, 38, 255), font=get_font(9, bold=True), anchor="mm")
    draw.text((c4_x + card_w_bot - 20, bot_y + 27), "FORBIDDEN MOVE", fill=(220, 38, 38, 255), font=get_font(9, bold=True), anchor="ra")

    draw.text((c4_x + 20, bot_y + 52), "Forbidden to Create Two Free-Threes at Once", fill=(15, 23, 42, 255), font=get_font(13, bold=True))

    # Board 4: Showing two crossing free-threes: .XXX. horizontal and .XXX. vertical
    gx, gy, cs_x, cs_y = draw_mini_board(draw, c4_x + 20, bot_y + 75, card_w_bot - 40, 160, cols=7, rows=5)
    # Status Pill on Mini Board
    draw.rounded_rectangle([gx + card_w_bot - 165, gy + 8, gx + card_w_bot - 50, gy + 28], radius=4, fill=(254, 242, 242, 255), outline=(220, 38, 38, 255), width=1)
    draw.text((gx + card_w_bot - 107, gy + 18), "ILLEGAL INTERSECTION", fill=(220, 38, 38, 255), font=get_font(8, bold=True), anchor="mm")
    
    # Intersection at (3, 2)
    draw_stone(draw, gx + 3 * cs_x, gy + 2 * cs_y, 1, marked_red=True) # Intersection move!
    # Horizontal open three
    draw_stone(draw, gx + 2 * cs_x, gy + 2 * cs_y, 1)
    draw_stone(draw, gx + 4 * cs_x, gy + 2 * cs_y, 1)
    # Vertical open three
    draw_stone(draw, gx + 3 * cs_x, gy + 1 * cs_y, 1)
    draw_stone(draw, gx + 3 * cs_x, gy + 3 * cs_y, 1)

    d4_y = bot_y + 248
    draw.text((c4_x + 20, d4_y), "• Free-Three: 3 stones that can form an unblockable open-4 (.XXXX.)", fill=(15, 23, 42, 255), font=get_font(10, bold=True))
    draw.text((c4_x + 20, d4_y + 20), "• Valid patterns: .XXX. , .XX.X. , and .X.XX.", fill=(100, 116, 139, 255), font=get_font(9))
    draw.text((c4_x + 20, d4_y + 38), "• Introducing 2 simultaneous free-threes creates an undefendable win", fill=(100, 116, 139, 255), font=get_font(9))
    draw.text((c4_x + 20, d4_y + 56), "• Engine immediately REJECTS move as illegal!", fill=(220, 38, 38, 255), font=get_font(10, bold=True))

    # ── RULE 5: THE CAPTURE EXEMPTION (SPECIAL CASE) ──
    c5_x = c4_x + card_w_bot + gap
    c5_border = (147, 51, 234, 255) if active_highlight in (-1, 4) else (203, 213, 225, 255)
    draw.rounded_rectangle([c5_x, bot_y, c5_x + card_w_bot, bot_y + card_h_bot], radius=10, fill=(255, 255, 255, 255), outline=c5_border, width=2)
    
    draw.rounded_rectangle([c5_x + 18, bot_y + 16, c5_x + 210, bot_y + 38], radius=4, fill=(250, 245, 255, 255), outline=(147, 51, 234, 255), width=1)
    draw.text((c5_x + 114, bot_y + 27), "RULE 5: CAPTURE EXEMPTION", fill=(147, 51, 234, 255), font=get_font(9, bold=True), anchor="mm")
    draw.text((c5_x + card_w_bot - 20, bot_y + 27), "EXPLICITLY LEGAL", fill=(16, 185, 129, 255), font=get_font(9, bold=True), anchor="ra")

    draw.text((c5_x + 20, bot_y + 52), "Double-Three is Allowed IF Move Makes a Capture", fill=(15, 23, 42, 255), font=get_font(13, bold=True))

    # Board 5: Double-three formation that SIMULTANEOUSLY flanks a White pair!
    gx, gy, cs_x, cs_y = draw_mini_board(draw, c5_x + 20, bot_y + 75, card_w_bot - 40, 160, cols=7, rows=5)
    # Status Pill on Mini Board
    draw.rounded_rectangle([gx + card_w_bot - 165, gy + 8, gx + card_w_bot - 50, gy + 28], radius=4, fill=(240, 253, 244, 255), outline=(16, 185, 129, 255), width=1)
    draw.text((gx + card_w_bot - 107, gy + 18), "OVERRIDDEN -> LEGAL!", fill=(16, 185, 129, 255), font=get_font(8, bold=True), anchor="mm")

    # Black places at (2, 2) which completes two threes AND flanks White at (3,2) & (4,2)
    draw_stone(draw, gx + 2 * cs_x, gy + 2 * cs_y, 1, marked_green=True) # Key move
    draw_stone(draw, gx + 1 * cs_x, gy + 2 * cs_y, 1) # Threes branch
    draw_stone(draw, gx + 2 * cs_x, gy + 1 * cs_y, 1)
    draw_stone(draw, gx + 2 * cs_x, gy + 3 * cs_y, 1)
    # The White pair captured
    draw_stone(draw, gx + 3 * cs_x, gy + 2 * cs_y, 2, marked_red=True)
    draw_stone(draw, gx + 4 * cs_x, gy + 2 * cs_y, 2, marked_red=True)
    draw_stone(draw, gx + 5 * cs_x, gy + 2 * cs_y, 1) # Friendly end

    d5_y = bot_y + 248
    draw.text((c5_x + 20, d5_y), "• Official 42 Subject Appendix VI.2 Specification", fill=(15, 23, 42, 255), font=get_font(10, bold=True))
    draw.text((c5_x + 20, d5_y + 20), "• If a move creates 2 free-threes WHILE capturing an opponent pair:", fill=(100, 116, 139, 255), font=get_font(9))
    draw.text((c5_x + 20, d5_y + 38), "• The double-three restriction is explicitly OVERRIDDEN.", fill=(100, 116, 139, 255), font=get_font(9))
    draw.text((c5_x + 20, d5_y + 56), "• The move is 100% VALID and accepted by the engine!", fill=(16, 185, 129, 255), font=get_font(10, bold=True))

    return img

# Save Static Image
static_img = generate_all_rules_static()
static_img.save('/Users/mac/GOGO/media/all_rules_complete.png')
print("Successfully generated media/all_rules_complete.png")

# ─────────────────────────────────────────────────────────────────────────────
# 2. GENERATE ANIMATED GIF VERSION (Cycling Highlight Across Each Rule)
# ─────────────────────────────────────────────────────────────────────────────
def generate_all_rules_gif():
    frames = []
    # 5 rules: create 3 frames per rule (total 15 frames)
    for rule_idx in range(5):
        frame_img = generate_all_rules_static(active_highlight=rule_idx)
        # Duplicate frame for smooth dwell time
        frames.append(frame_img.convert('RGB'))
        frames.append(frame_img.convert('RGB'))
        frames.append(frame_img.convert('RGB'))

    frames[0].save('/Users/mac/GOGO/media/all_rules_animated.gif', save_all=True, append_images=frames[1:], duration=700, loop=0)
    print("Successfully generated media/all_rules_animated.gif")

generate_all_rules_gif()
