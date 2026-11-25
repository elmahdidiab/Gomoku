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
# GIF 1: SCALE EXPLOSION (10.2 Trillion -> 448ms)
# ─────────────────────────────────────────────────────────────────────────────
def create_scale_gif():
    W, H = 800, 480
    frames = []
    total_frames = 20

    for f in range(total_frames):
        img = Image.new('RGBA', (W, H), (7, 10, 18, 255))
        draw = ImageDraw.Draw(img)

        # Background radial glow in center
        cx, cy = W // 2, H // 2
        glow_r = 160 + int(20 * math.sin(f * 0.4))
        for r in range(glow_r, 40, -15):
            alpha = int(25 * (1.0 - r / glow_r))
            draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(0, 240, 255, alpha))

        # Big Badge at Top
        draw.text((cx, 45), "THE 10-MOVE HORIZON", fill=(148, 163, 184, 255), font=get_font(14, bold=True), anchor="mm")

        # Dynamic phase:
        # Frames 0-10: Explosion of branches (counting to 10.2 Trillion)
        # Frames 11-19: Laser compression into 448ms
        if f <= 10:
            progress = f / 10.0
            # Expanding circle rings
            for ring_idx in range(1, 5):
                r_rad = int(35 * ring_idx * (1.0 + 0.4 * progress))
                alpha = int(180 * (1.0 - progress * 0.5))
                draw.ellipse([cx - r_rad, cy - r_rad, cx + r_rad, cy + r_rad], outline=(0, 240, 255, alpha), width=1)

            # Floating particles
            for i in range(12):
                angle = i * (math.pi / 6) + progress
                dist = 60 + 110 * progress
                px = cx + int(dist * math.cos(angle))
                py = cy + int(dist * math.sin(angle))
                draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 180, 0, 220))

            # Massive Count Number
            counts = ["20", "400", "8,000", "160,000", "3.2M", "64M", "1.28B", "25.6B", "512B", "10.2 TRILLION", "10.2 TRILLION"]
            val_str = counts[min(f, len(counts) - 1)]
            
            draw.text((cx, cy - 25), val_str, fill=(255, 255, 255, 255), font=get_font(42, bold=True), anchor="mm")
            draw.text((cx, cy + 25), "POSSIBLE FUTURE TIMELINES", fill=(255, 180, 0, 255), font=get_font(15, bold=True), anchor="mm")
            draw.text((cx, H - 45), "Depth 10 Adversarial Tree Expansion", fill=(100, 116, 139, 255), font=get_font(12, bold=True), anchor="mm")

        else:
            # Compression phase: Red/Cyan lasers compress it down
            comp_f = f - 10
            c_ratio = comp_f / 9.0
            
            # Laser beams converging inward
            b_alpha = int(220 * math.sin(c_ratio * math.pi))
            draw.line([(0, cy), (cx, cy)], fill=(0, 255, 180, b_alpha), width=3)
            draw.line([(W, cy), (cx, cy)], fill=(0, 255, 180, b_alpha), width=3)

            # Core Energy Orb
            orb_r = 50 + int(8 * math.sin(comp_f * 0.8))
            draw.ellipse([cx - orb_r, cy - orb_r, cx + orb_r, cy + orb_r], fill=(16, 185, 129, 60), outline=(0, 255, 180, 255), width=3)

            # Hero Text
            draw.text((cx, cy - 25), "448.2 ms", fill=(0, 255, 180, 255), font=get_font(48, bold=True, mono=True), anchor="mm")
            draw.text((cx, cy + 25), "1 WINNING MOVE EXTRACTED", fill=(255, 255, 255, 255), font=get_font(16, bold=True), anchor="mm")
            
            # Speed badge
            draw.rounded_rectangle([cx - 140, H - 65, cx + 140, H - 35], radius=6, fill=(18, 25, 42, 255), outline=(0, 255, 180, 200), width=1)
            draw.text((cx, H - 50), "GUARANTEED SUB-500ms REAL-TIME", fill=(0, 255, 180, 255), font=get_font(11, bold=True), anchor="mm")

        frames.append(img.convert('RGB'))

    frames[0].save('/Users/mac/GOGO/media/gif_1_scale_10_trillion.gif', save_all=True, append_images=frames[1:], duration=150, loop=0)
    print("Successfully generated media/gif_1_scale_10_trillion.gif")

# ─────────────────────────────────────────────────────────────────────────────
# GIF 2: ALPHA-BETA PRUNING (Cutting 99.999% of branches)
# ─────────────────────────────────────────────────────────────────────────────
def create_pruning_gif():
    W, H = 800, 480
    frames = []
    total_frames = 18

    for f in range(total_frames):
        img = Image.new('RGBA', (W, H), (8, 11, 20, 255))
        draw = ImageDraw.Draw(img)

        # Title
        draw.text((W // 2, 38), "ALPHA-BETA PRUNING IN ACTION", fill=(248, 250, 252, 255), font=get_font(18, bold=True), anchor="mm")

        # Tree layout
        root_x, root_y = W // 2, 85
        draw.ellipse([root_x - 16, root_y - 16, root_x + 16, root_y + 16], fill=(30, 58, 100, 255), outline=(0, 240, 255, 255), width=2)
        draw.text((root_x, root_y), "ROOT", fill=(255, 255, 255, 255), font=get_font(9, bold=True), anchor="mm")

        # 4 Main branches
        l1_xs = [root_x - 240, root_x - 80, root_x + 80, root_x + 240]
        l1_y = 175

        # f < 6: all branches exploring
        # f >= 6: cutoffs flash in red, branches 1, 3, 4 pruned! Branch 2 (best) glows cyan!
        for i, x in enumerate(l1_xs):
            is_best = (i == 1)

            if is_best:
                # Glowing cyan optimal path
                pulse_w = 2 + (f % 3)
                draw.line([(root_x, root_y + 16), (x, l1_y - 14)], fill=(0, 255, 180, 255), width=pulse_w)
                draw.ellipse([x - 15, l1_y - 15, x + 15, l1_y + 15], fill=(16, 185, 129, 255), outline=(255, 255, 255, 255), width=2)
                draw.text((x, l1_y), "BEST", fill=(255, 255, 255, 255), font=get_font(9, bold=True), anchor="mm")

                # Deeper sub-branches
                for sub_i, sx in enumerate([x - 40, x + 40]):
                    sy = l1_y + 70
                    draw.line([(x, l1_y + 15), (sx, sy - 12)], fill=(0, 255, 180, 220), width=2)
                    draw.ellipse([sx - 12, sy - 12, sx + 12, sy + 12], fill=(20, 35, 55, 255), outline=(0, 255, 180, 255), width=1)
                    # Even deeper
                    if f >= 10:
                        for s3x in [sx - 18, sx + 18]:
                            s3y = sy + 55
                            draw.line([(sx, sy + 12), (s3x, s3y - 8)], fill=(0, 255, 180, 180), width=1)
                            draw.ellipse([s3x - 8, s3y - 8, s3x + 8, s3y + 8], fill=(0, 255, 180, 255))
            else:
                # Bad branches
                if f < 6:
                    # Still exploring
                    draw.line([(root_x, root_y + 16), (x, l1_y - 14)], fill=(71, 85, 105, 200), width=1)
                    draw.ellipse([x - 14, l1_y - 14, x + 14, l1_y + 14], fill=(24, 30, 48, 255), outline=(100, 116, 139, 255), width=1)
                else:
                    # Cutoff activated! Red line & big X
                    draw.line([(root_x, root_y + 16), (x, l1_y - 14)], fill=(255, 42, 95, 160), width=1)
                    draw.ellipse([x - 14, l1_y - 14, x + 14, l1_y + 14], fill=(45, 15, 25, 255), outline=(255, 42, 95, 255), width=1)
                    
                    # Red scissors / Cut marker
                    draw.line([(x - 7, l1_y - 7), (x + 7, l1_y + 7)], fill=(255, 42, 95, 255), width=2)
                    draw.line([(x - 7, l1_y + 7), (x + 7, l1_y - 7)], fill=(255, 42, 95, 255), width=2)
                    
                    # Faded red children
                    sy = l1_y + 70
                    for sx in [x - 35, x + 35]:
                        draw.line([(x, l1_y + 14), (sx, sy - 8)], fill=(80, 20, 30, 100), width=1)
                        draw.ellipse([sx - 8, sy - 8, sx + 8, sy + 8], fill=(30, 12, 18, 150))

        # Bottom HUD Metric Box
        box_y = H - 90
        draw.rounded_rectangle([W // 2 - 250, box_y, W // 2 + 250, box_y + 60], radius=8, fill=(14, 18, 30, 255), outline=(0, 240, 255, 180), width=1)
        
        if f < 6:
            draw.text((W // 2, box_y + 20), "EXPLORING TREE (O(b^d) Exponential)", fill=(148, 163, 184, 255), font=get_font(12, bold=True), anchor="mm")
            draw.text((W // 2, box_y + 40), "Searching Candidate Branches...", fill=(0, 240, 255, 255), font=get_font(11, bold=True), anchor="mm")
        else:
            pulse_a = int(200 + 55 * math.sin(f))
            draw.text((W // 2, box_y + 18), "✂ 99.999% OF BRANCHES PRUNED (v >= beta)", fill=(255, 42, 95, pulse_a), font=get_font(13, bold=True), anchor="mm")
            draw.text((W // 2, box_y + 40), "Asymptotic Complexity Reduced: O(b^d) -> O(b^(d/2))", fill=(0, 255, 180, 255), font=get_font(11, bold=True, mono=True), anchor="mm")

        frames.append(img.convert('RGB'))

    frames[0].save('/Users/mac/GOGO/media/gif_2_alphabeta_pruning.gif', save_all=True, append_images=frames[1:], duration=150, loop=0)
    print("Successfully generated media/gif_2_alphabeta_pruning.gif")

# ─────────────────────────────────────────────────────────────────────────────
# GIF 3: REAL-TIME STOPWATCH & HARD TIME WALL (450ms Wall)
# ─────────────────────────────────────────────────────────────────────────────
def create_timer_gif():
    W, H = 800, 480
    frames = []
    total_frames = 20

    for f in range(total_frames):
        img = Image.new('RGBA', (W, H), (9, 12, 22, 255))
        draw = ImageDraw.Draw(img)

        # Header
        draw.text((W // 2, 38), "STRICT REAL-TIME TIME-WALL GUARD", fill=(248, 250, 252, 255), font=get_font(18, bold=True), anchor="mm")

        cx, cy = W // 2, 205
        radius = 95

        # Speedometer Arc / Gauge
        # Time counts from 0ms up to 448.2ms
        ms_val = min(448.2, f * 24.5)
        gauge_ratio = ms_val / 500.0 # 500ms max

        # Background Track Arc
        draw.arc([cx - radius, cy - radius, cx + radius, cy + radius], start=140, end=400, fill=(30, 41, 59, 255), width=14)

        # Active Progress Arc
        end_angle = 140 + int(260 * gauge_ratio)
        arc_col = (0, 240, 255, 255) if ms_val < 380 else ((255, 180, 0, 255) if ms_val < 440 else (0, 255, 180, 255))
        draw.arc([cx - radius, cy - radius, cx + radius, cy + radius], start=140, end=end_angle, fill=arc_col, width=14)

        # Red Barrier Line at 500ms (end of arc: 400 deg)
        rad_500 = math.radians(400)
        bx1 = cx + int((radius - 16) * math.cos(rad_500))
        by1 = cy + int((radius - 16) * math.sin(rad_500))
        bx2 = cx + int((radius + 16) * math.cos(rad_500))
        by2 = cy + int((radius + 16) * math.sin(rad_500))
        draw.line([(bx1, by1), (bx2, by2)], fill=(255, 42, 95, 255), width=3)
        draw.text((bx2 + 25, by2), "500ms HARD WALL", fill=(255, 42, 95, 255), font=get_font(10, bold=True))

        # Digital Timer Text in Center
        draw.text((cx, cy - 10), f"{ms_val:.1f} ms", fill=(255, 255, 255, 255), font=get_font(38, bold=True, mono=True), anchor="mm")
        
        status_label = "ITERATIVE DEEPENING..." if f < 18 else "BEST MOVE LOCKED"
        status_col = (0, 240, 255, 255) if f < 18 else (0, 255, 180, 255)
        draw.text((cx, cy + 32), status_label, fill=status_col, font=get_font(12, bold=True), anchor="mm")

        # Bottom 3 HUD Cards
        by = H - 105
        cw = 220
        ch = 60
        cards = [
            {"val": "DEPTH 10+", "lbl": "SEARCH DEPTH", "col": (56, 189, 248, 255), "x": W // 2 - 350},
            {"val": "< 0.5 ms", "lbl": "ABORT TRUNCATION", "col": (0, 255, 180, 255), "x": W // 2 - 110},
            {"val": "83 / 83 PASS", "lbl": "TIMING TEST SUITE", "col": (245, 158, 11, 255), "x": W // 2 + 130}
        ]
        for c in cards:
            draw.rounded_rectangle([c["x"], by, c["x"] + cw, by + ch], radius=6, fill=(16, 22, 36, 255), outline=c["col"], width=1)
            draw.text((c["x"] + cw // 2, by + 22), c["val"], fill=c["col"], font=get_font(14, bold=True, mono=True), anchor="mm")
            draw.text((c["x"] + cw // 2, by + 42), c["lbl"], fill=(148, 163, 184, 255), font=get_font(9, bold=True), anchor="mm")

        frames.append(img.convert('RGB'))

    frames[0].save('/Users/mac/GOGO/media/gif_3_realtime_speed.gif', save_all=True, append_images=frames[1:], duration=150, loop=0)
    print("Successfully generated media/gif_3_realtime_speed.gif")

# ─────────────────────────────────────────────────────────────────────────────
# GIF 4: NINUKI-RENJU PAIR CAPTURE IMPACT
# ─────────────────────────────────────────────────────────────────────────────
def create_capture_impact_gif():
    W, H = 800, 480
    frames = []
    total_frames = 18

    for f in range(total_frames):
        img = Image.new('RGBA', (W, H), (8, 10, 18, 255))
        draw = ImageDraw.Draw(img)

        # Header
        draw.text((W // 2, 38), "NINUKI-RENJU PAIR CAPTURE DYNAMICS", fill=(248, 250, 252, 255), font=get_font(18, bold=True), anchor="mm")

        # Board segment
        cy = 205
        # 4 intersections on a line
        spacing = 110
        xs = [W // 2 - int(1.5 * spacing), W // 2 - int(0.5 * spacing), W // 2 + int(0.5 * spacing), W // 2 + int(1.5 * spacing)]
        
        # Grid line
        draw.line([(xs[0] - 60, cy), (xs[3] + 60, cy)], fill=(180, 120, 60, 255), width=3)
        for x in xs:
            draw.line([(x, cy - 50), (x, cy + 50)], fill=(180, 120, 60, 255), width=2)

        def draw_stone(cx, cy, player, scale=1.0, glow=False):
            r = int(32 * scale)
            if r <= 2:
                return
            if glow:
                for gr in range(r + 14, r, -3):
                    draw.ellipse([cx - gr, cy - gr, cx + gr, cy + gr], fill=(255, 180, 0, 40))
            if player == 1: # Black
                draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(24, 25, 30, 255), outline=(0, 240, 255, 255), width=2)
                if r >= 10:
                    draw.ellipse([cx - r // 3, cy - r // 3, cx - 1, cy - 1], fill=(80, 90, 110, 200))
            else: # White
                draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(240, 240, 245, 255), outline=(255, 42, 95, 255), width=2)
                if r >= 10:
                    draw.ellipse([cx - r // 3, cy - r // 3, cx - 1, cy - 1], fill=(255, 255, 255, 220))

        # Stone 0: Black (Flanking end A)
        draw_stone(xs[0], cy, 1)

        # Stone 1 & 2: White Pair
        # f < 7: normal
        # f 7-11: captured & shrinking
        # f >= 12: gone!
        if f < 7:
            draw_stone(xs[1], cy, 2)
            draw_stone(xs[2], cy, 2)
        elif f < 12:
            s_scale = max(0.1, 1.0 - (f - 6) * 0.22)
            draw_stone(xs[1], cy, 2, scale=s_scale)
            draw_stone(xs[2], cy, 2, scale=s_scale)
            # Energy burst ring
            burst_r = int(50 * ((f - 6) / 5.0))
            draw.ellipse([xs[1] - burst_r, cy - burst_r, xs[1] + burst_r, cy + burst_r], outline=(255, 180, 0, 200), width=2)
            draw.ellipse([xs[2] - burst_r, cy - burst_r, xs[2] + burst_r, cy + burst_r], outline=(255, 180, 0, 200), width=2)

        # Stone 3: Black (Flanking end B - plays at f >= 4)
        if f >= 4:
            draw_stone(xs[3], cy, 1, glow=True)
            draw.text((xs[3], cy - 50), "FLANKING MOVE", fill=(0, 240, 255, 255), font=get_font(10, bold=True), anchor="mm")

        # Bottom Callout Box
        by = H - 95
        draw.rounded_rectangle([W // 2 - 240, by, W // 2 + 240, by + 55], radius=8, fill=(16, 22, 36, 255), outline=(0, 255, 180, 180), width=1)
        
        if f < 4:
            draw.text((W // 2, by + 27), "Pattern: [Player] [Opponent] [Opponent] ...", fill=(148, 163, 184, 255), font=get_font(12, bold=True), anchor="mm")
        elif f < 12:
            draw.text((W // 2, by + 27), "⚡ PAIR FLANKED! REMOVING 2 ENEMY STONES", fill=(255, 180, 0, 255), font=get_font(13, bold=True), anchor="mm")
        else:
            draw.text((W // 2, by + 27), "★ CAPTURE SCORE: +1 PAIR (First to 5 Pairs Wins!)", fill=(0, 255, 180, 255), font=get_font(13, bold=True), anchor="mm")

        frames.append(img.convert('RGB'))

    frames[0].save('/Users/mac/GOGO/media/gif_4_pair_capture_clash.gif', save_all=True, append_images=frames[1:], duration=150, loop=0)
    print("Successfully generated media/gif_4_pair_capture_clash.gif")

create_scale_gif()
create_pruning_gif()
create_timer_gif()
create_capture_impact_gif()
