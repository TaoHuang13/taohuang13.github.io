#!/usr/bin/env python3
"""Generate a 3:1 academic figure for sim-to-real gap / real-time execution."""

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

W, H = 2400, 800  # exact 3:1
OUT = Path(__file__).resolve().parent

# Colors
BG = (248, 250, 252)
WHITE = (255, 255, 255)
SLATE_800 = (30, 41, 59)
SLATE_600 = (71, 85, 105)
SLATE_500 = (100, 116, 139)
SLATE_300 = (203, 213, 225)
SLATE_200 = (226, 232, 240)
RED = (185, 28, 28)
RED_BG = (254, 242, 242)
RED_BD = (220, 38, 38)
ORANGE = (154, 52, 18)
ORANGE_BG = (255, 247, 237)
ORANGE_BD = (234, 88, 12)
BLUE = (30, 64, 175)
BLUE_BG = (239, 246, 255)
BLUE_BD = (59, 130, 246)
GREEN = (20, 83, 45)
GREEN_BG = (240, 253, 244)
GREEN_BD = (34, 197, 94)
PURPLE = (88, 28, 135)
PURPLE_BG = (250, 245, 255)
PURPLE_BD = (168, 85, 247)
YELLOW = (133, 77, 14)
YELLOW_BG = (254, 252, 232)
YELLOW_BD = (202, 138, 4)
ROSE = (159, 18, 57)
ROSE_BG = (255, 241, 242)
ROSE_BD = (225, 29, 72)


def font(size, bold=False):
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf" if bold else "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/Library/Fonts/Arial.ttf",
    ]
    for p in candidates:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            continue
    return ImageFont.load_default()


def round_rect(draw, box, radius, fill, outline=None, width=2):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def center_text(draw, cx, cy, text, fnt, fill):
    bbox = draw.textbbox((0, 0), text, font=fnt)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text((cx - tw / 2, cy - th / 2), text, font=fnt, fill=fill)


def arrow(draw, x0, y0, x1, y1, color=SLATE_800, width=3):
    draw.line([(x0, y0), (x1, y1)], fill=color, width=width)
    # arrow head
    import math
    ang = math.atan2(y1 - y0, x1 - x0)
    s = 10
    p1 = (x1 - s * math.cos(ang - 0.4), y1 - s * math.sin(ang - 0.4))
    p2 = (x1 - s * math.cos(ang + 0.4), y1 - s * math.sin(ang + 0.4))
    draw.polygon([(x1, y1), p1, p2], fill=color)


def dashed_hline_path(draw, pts, color, width=2, dash=8, gap=6):
    """Draw dashed polyline along pts."""
    import math
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy) or 1
        ux, uy = dx / length, dy / length
        dist = 0.0
        draw_on = True
        while dist < length:
            seg = dash if draw_on else gap
            seg = min(seg, length - dist)
            xa, ya = x0 + ux * dist, y0 + uy * dist
            xb, yb = x0 + ux * (dist + seg), y0 + uy * (dist + seg)
            if draw_on:
                draw.line([(xa, ya), (xb, yb)], fill=color, width=width)
            dist += seg
            draw_on = not draw_on


def panel(draw, box, title, title_font):
    round_rect(draw, box, 14, WHITE, SLATE_300, 2)
    draw.text((box[0] + 18, box[1] + 12), title, font=title_font, fill=SLATE_800)


def main():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    f_title = font(28, bold=True)
    f_sec = font(18, bold=True)
    f_node = font(22, bold=True)
    f_label = font(14)
    f_small = font(13)
    f_box_t = font(16, bold=True)
    f_box_b = font(13)
    f_eq = font(16, bold=True)

    # Title
    center_text(draw, W // 2, 28, "Real-Time Execution with Sim-to-Real Gap", f_title, SLATE_800)

    # ---- Top-left: control loop ----
    panel(draw, (30, 55, 1480, 285), "Real-time control loop", f_sec)

    nodes = [
        (90, 120, 230, 210, BLUE_BG, BLUE_BD, BLUE, "o_t", "Observation"),
        (280, 120, 460, 210, GREEN_BG, GREEN_BD, GREEN, "ŝ_t", "State estimation"),
        (510, 120, 690, 210, PURPLE_BG, PURPLE_BD, PURPLE, "π(ŝ_t)", "Learned policy"),
        (740, 120, 880, 210, ORANGE_BG, ORANGE_BD, ORANGE, "a_t", "Control cmd"),
        (930, 120, 1160, 210, RED_BG, RED_BD, RED, "Physical plant", "Robot + environment"),
        (1210, 120, 1410, 210, BLUE_BG, BLUE_BD, BLUE, "o_{t+1}", "Next observation"),
    ]
    for x0, y0, x1, y1, fill, outline, tc, main, sub in nodes:
        round_rect(draw, (x0, y0, x1, y1), 12, fill, outline, 3)
        center_text(draw, (x0 + x1) / 2, (y0 + y1) / 2 - 12, main, f_node, tc)
        center_text(draw, (x0 + x1) / 2, (y0 + y1) / 2 + 18, sub, f_label, SLATE_600)

    # arrows between nodes
    xs = [230, 280, 460, 510, 690, 740, 880, 930, 1160, 1210]
    for i in range(0, len(xs), 2):
        arrow(draw, xs[i] + 4, 165, xs[i + 1] - 4, 165)

    # feedback path
    dashed_hline_path(
        draw,
        [(1310, 210), (1310, 250), (160, 250), (160, 210)],
        SLATE_500,
        width=2,
    )
    # small arrow up into o_t
    arrow(draw, 160, 218, 160, 212, SLATE_500, 2)
    center_text(draw, 740, 268, "closed-loop execution (control period Δt)", f_small, SLATE_500)

    # ---- Top-right: latency ----
    panel(draw, (1500, 55, 2370, 285), "Control latency & asynchronous execution", f_sec)
    center_text(
        draw,
        1935,
        115,
        "τ_total = τ_perc + τ_state + τ_policy + τ_comm + τ_act",
        f_eq,
        SLATE_800,
    )

    lat = [
        (1540, 145, 1680, 195, BLUE_BG, BLUE_BD, BLUE, "perception"),
        (1700, 145, 1820, 195, GREEN_BG, GREEN_BD, GREEN, "state"),
        (1840, 145, 1960, 195, PURPLE_BG, PURPLE_BD, PURPLE, "policy"),
        (1980, 145, 2120, 195, ORANGE_BG, ORANGE_BD, ORANGE, "comm."),
        (2140, 145, 2300, 195, RED_BG, RED_BD, RED, "actuation"),
    ]
    for x0, y0, x1, y1, fill, outline, tc, lab in lat:
        round_rect(draw, (x0, y0, x1, y1), 8, fill, outline, 2)
        center_text(draw, (x0 + x1) / 2, (y0 + y1) / 2, lab, f_label, tc)

    center_text(
        draw,
        1935,
        235,
        "Large τ_total  ⇒  action from outdated state  ⇒  phase lag",
        f_label,
        RED,
    )
    center_text(
        draw,
        1935,
        262,
        "Variable delays under asynchronous execution further distort control dynamics",
        f_small,
        SLATE_500,
    )

    # ---- Middle: gap sources ----
    panel(draw, (30, 300, 2370, 505), "Major sources of the sim-to-real gap", f_sec)

    sources = [
        (ROSE_BG, ROSE_BD, ROSE, "1. Dynamics mismatch", "mass, inertia, friction,", "damping, contact params"),
        (ORANGE_BG, ORANGE_BD, ORANGE, "2. Actuation mismatch", "torque tracking, bandwidth,", "saturation, dead zones"),
        (BLUE_BG, BLUE_BD, BLUE, "3. Perception / state est.", "sensor noise, delay,", "occlusion, calibration"),
        (GREEN_BG, GREEN_BD, GREEN, "4. Contact / environment", "friction, compliance,", "impacts, disturbances"),
        (PURPLE_BG, PURPLE_BD, PURPLE, "5. Reference tracking", "planner vs executed,", "trajectory drift"),
        (YELLOW_BG, YELLOW_BD, YELLOW, "6. Latency / asynchrony", "phase lag, variable delay,", "outdated state for policy"),
    ]
    gap = 16
    left = 55
    right = 2345
    n = len(sources)
    bw = (right - left - gap * (n - 1)) / n
    top, bot = 345, 485
    for i, (fill, outline, tc, t, l1, l2) in enumerate(sources):
        x0 = left + i * (bw + gap)
        x1 = x0 + bw
        round_rect(draw, (x0, top, x1, bot), 10, fill, outline, 2)
        center_text(draw, (x0 + x1) / 2, top + 35, t, f_box_t, tc)
        center_text(draw, (x0 + x1) / 2, top + 70, l1, f_box_b, SLATE_600)
        center_text(draw, (x0 + x1) / 2, top + 92, l2, f_box_b, SLATE_600)

    # ---- Bottom: error accumulation ----
    panel(
        draw,
        (30, 520, 2370, 780),
        "Error accumulation in hierarchical & autoregressive systems (planner → tracker)",
        f_sec,
    )

    chain = [
        (55, 575, 340, 695, RED_BG, RED_BD, RED, "Sim / model mismatch", "dynamics · actuation · contact"),
        (390, 575, 640, 695, ORANGE_BG, ORANGE_BD, ORANGE, "Tracking error e_t", "q_ref vs executed"),
        (690, 575, 940, 695, YELLOW_BG, YELLOW_BD, YELLOW, "State deviation", "drift from planned state"),
        (990, 575, 1320, 695, BLUE_BG, BLUE_BD, BLUE, "Planning error", "q̂_{t+1}=f(q̂_{0:t}, c_t)"),
        (1370, 575, 1660, 695, PURPLE_BG, PURPLE_BD, PURPLE, "Further tracking error", "amplified over horizon"),
    ]
    for x0, y0, x1, y1, fill, outline, tc, t, s in chain:
        round_rect(draw, (x0, y0, x1, y1), 10, fill, outline, 3)
        center_text(draw, (x0 + x1) / 2, (y0 + y1) / 2 - 14, t, f_box_t, tc)
        center_text(draw, (x0 + x1) / 2, (y0 + y1) / 2 + 16, s, f_box_b, SLATE_600)

    # arrows in chain
    for xa, xb in [(340, 390), (640, 690), (940, 990), (1320, 1370)]:
        arrow(draw, xa + 4, 635, xb - 4, 635, RED, 3)

    # feedback loop
    dashed_hline_path(
        draw,
        [(1515, 695), (1515, 730), (198, 730), (198, 695)],
        RED,
        width=2,
    )
    arrow(draw, 198, 702, 198, 697, RED, 2)
    center_text(
        draw,
        860,
        755,
        "error propagation loop  (esp. long-horizon / highly dynamic behaviors, e.g. AdaPT)",
        f_small,
        RED,
    )

    # key insight box
    round_rect(draw, (1710, 575, 2345, 695), 10, (248, 250, 252), SLATE_500, 2)
    # dashed effect via second lighter rect border already solid; label insight
    center_text(draw, 2027, 605, "Key insight", f_box_t, SLATE_800)
    center_text(draw, 2027, 640, "Local sim–real discrepancy", f_box_b, SLATE_600)
    center_text(draw, 2027, 665, "→ progressive amplification over horizon", f_box_b, SLATE_600)

    png = OUT / "sim2real_gap.png"
    pdf = OUT / "sim2real_gap.pdf"
    img.save(png, "PNG")
    img.save(pdf, "PDF", resolution=150.0)
    # also keep SVG as editable source reference
    print(f"Wrote {png} ({W}x{H}, ratio={W/H:.1f}:1)")
    print(f"Wrote {pdf}")


if __name__ == "__main__":
    main()
