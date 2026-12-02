import math
from pathlib import Path
import cairo

OUT = Path(__file__).resolve().with_name("vondera-dock-widget.png")
OUT.parent.mkdir(parents=True, exist_ok=True)

SIZE = 256
surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, SIZE, SIZE)
cr = cairo.Context(surf)
cr.set_antialias(cairo.ANTIALIAS_BEST)

def rounded_rect(x, y, w, h, r):
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    cr.close_path()

# 1. Outer soft drop glow + WhiteSur-style dark violet gradient squircle
pad = 16
w = h = SIZE - pad * 2
r = 54

rounded_rect(pad, pad, w, h, r)
bg = cairo.LinearGradient(pad, pad, pad + w, pad + h)
bg.add_color_stop_rgb(0.0, 0.24, 0.08, 0.45)
bg.add_color_stop_rgb(0.5, 0.12, 0.05, 0.25)
bg.add_color_stop_rgb(1.0, 0.06, 0.03, 0.14)
cr.set_source(bg)
cr.fill_preserve()

# Subtle radial highlight glow inside top center
glow = cairo.RadialGradient(SIZE * 0.5, SIZE * 0.35, 10, SIZE * 0.5, SIZE * 0.48, 120)
glow.add_color_stop_rgba(0.0, 0.65, 0.32, 0.98, 0.55)
glow.add_color_stop_rgba(0.6, 0.92, 0.28, 0.60, 0.18)
glow.add_color_stop_rgba(1.0, 0.0, 0.0, 0.0, 0.0)
cr.set_source(glow)
cr.fill_preserve()

# Crisp glass rim
rim = cairo.LinearGradient(pad, pad, pad + w, pad + h)
rim.add_color_stop_rgba(0.0, 0.85, 0.72, 1.0, 0.75)
rim.add_color_stop_rgba(0.5, 0.93, 0.28, 0.60, 0.55)
rim.add_color_stop_rgba(1.0, 0.98, 0.80, 0.08, 0.65)
cr.set_source(rim)
cr.set_line_width(4.5)
cr.stroke()

# 2. Mini Vondi Avatar Silhouette Centered
# Antenna stem + golden orb
cr.set_source_rgb(0.87, 0.84, 1.0)
cr.set_line_width(7)
cr.set_line_cap(cairo.LINE_CAP_ROUND)
cr.move_to(128, 62)
cr.line_to(128, 44)
cr.stroke()

cr.set_source_rgb(0.98, 0.80, 0.08)
cr.arc(128, 40, 10, 0, math.tau)
cr.fill()
cr.set_source_rgb(1.0, 1.0, 1.0)
cr.set_line_width(2.5)
cr.arc(128, 40, 10, 0, math.tau)
cr.stroke()

# Headphones cups & band
cr.set_source_rgb(0.93, 0.28, 0.60)
cr.set_line_width(8)
cr.arc(128, 114, 68, math.pi * 1.06, math.pi * 1.94)
cr.stroke()

rounded_rect(51, 90, 18, 46, 9)
cr.set_source_rgb(0.93, 0.28, 0.60)
cr.fill()
rounded_rect(187, 90, 18, 46, 9)
cr.fill()

# Head shell
rounded_rect(64, 62, 128, 92, 34)
head_g = cairo.LinearGradient(64, 62, 192, 154)
head_g.add_color_stop_rgb(0.0, 0.65, 0.55, 0.98)
head_g.add_color_stop_rgb(0.5, 0.49, 0.23, 0.93)
head_g.add_color_stop_rgb(1.0, 0.30, 0.11, 0.58)
cr.set_source(head_g)
cr.fill_preserve()
cr.set_source_rgba(0.92, 0.88, 1.0, 0.85)
cr.set_line_width(3.5)
cr.stroke()

# Cyber visor
rounded_rect(76, 76, 104, 64, 22)
vis_g = cairo.LinearGradient(76, 76, 180, 140)
vis_g.add_color_stop_rgb(0.0, 0.13, 0.06, 0.28)
vis_g.add_color_stop_rgb(1.0, 0.03, 0.01, 0.08)
cr.set_source(vis_g)
cr.fill_preserve()

vis_rim = cairo.LinearGradient(76, 76, 180, 76)
vis_rim.add_color_stop_rgb(0.0, 0.93, 0.28, 0.60)
vis_rim.add_color_stop_rgb(1.0, 0.98, 0.80, 0.08)
cr.set_source(vis_rim)
cr.set_line_width(3.2)
cr.stroke()

# Cyan expressive happy eyes (^ ^)
cr.set_source_rgb(0.13, 0.83, 0.93)
cr.set_line_width(7)
cr.set_line_cap(cairo.LINE_CAP_ROUND)
for ex in (104, 152):
    cr.move_to(ex - 11, 105)
    cr.curve_to(ex - 5, 92, ex + 5, 92, ex + 11, 105)
    cr.stroke()

# Warm gold smile
cr.set_source_rgb(0.98, 0.80, 0.08)
cr.set_line_width(5.5)
cr.move_to(116, 120)
cr.curve_to(124, 129, 132, 129, 140, 120)
cr.stroke()

# Chest mini Vondera badge at bottom inside squircle
rounded_rect(86, 162, 84, 46, 16)
cr.set_source(head_g)
cr.fill_preserve()
cr.set_source_rgba(0.87, 0.84, 1.0, 0.7)
cr.set_line_width(3)
cr.stroke()

# Vondera triangle + pink/gold circles on chest
cr.move_to(104, 174)
cr.line_to(124, 174)
cr.line_to(114, 195)
cr.close_path()
cr.set_source_rgb(0.35, 0.0, 1.0)
cr.fill_preserve()
cr.set_source_rgb(1, 1, 1)
cr.set_line_width(1.6)
cr.stroke()

cr.set_source_rgb(0.98, 0.80, 0.08)
cr.arc(138, 184, 10.5, 0, math.tau)
cr.fill()
cr.set_source_rgb(0.93, 0.28, 0.60)
cr.arc(132, 184, 8, -0.4, math.pi + 0.4)
cr.fill()

surf.write_to_png(str(OUT))
print("WROTE ICON:", OUT, OUT.stat().st_size)
