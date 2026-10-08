"""Generate the S-maze occupancy grid (PGM + YAML) to match s_maze.world.

World layout (meters, world frame):
    Outer box: x in [-6, +6], y in [-5, +5]
    Inner "strawberry rows" (horizontal walls), 0.15 m thick:
        y = +3 : x in [-6, +4]   (gap on the right,  from x=+4 to +6)
        y = +1 : x in [-4, +6]   (gap on the left,   from x=-6 to -4)
        y = -1 : x in [-6, +4]   (gap on the right)
        y = -3 : x in [-4, +6]   (gap on the left)

The PGM is rendered with a small margin around the outer wall so Nav2 has
some "unknown / free" border to play with.
"""

import os

RESOLUTION = 0.05  # meters per pixel
X_MIN, X_MAX = -6.5, 6.5
Y_MIN, Y_MAX = -5.5, 5.5
WALL_T = 0.15  # wall thickness in meters

WIDTH_PX = int(round((X_MAX - X_MIN) / RESOLUTION))
HEIGHT_PX = int(round((Y_MAX - Y_MIN) / RESOLUTION))

FREE = 254
OCC = 0

pixels = bytearray([FREE] * (WIDTH_PX * HEIGHT_PX))


def world_to_px(x, y):
    col = int(round((x - X_MIN) / RESOLUTION))
    row = int(round((Y_MAX - y) / RESOLUTION))  # flip y
    return col, row


def fill_rect(xa, ya, xb, yb, val=OCC):
    x1, x2 = min(xa, xb), max(xa, xb)
    y1, y2 = min(ya, yb), max(ya, yb)
    c1, r1 = world_to_px(x1, y2)  # top-left
    c2, r2 = world_to_px(x2, y1)  # bottom-right
    for r in range(max(0, r1), min(HEIGHT_PX, r2 + 1)):
        base = r * WIDTH_PX
        for c in range(max(0, c1), min(WIDTH_PX, c2 + 1)):
            pixels[base + c] = val


def hwall(x1, x2, y):
    fill_rect(x1, y - WALL_T / 2, x2, y + WALL_T / 2)


def vwall(x, y1, y2):
    fill_rect(x - WALL_T / 2, y1, x + WALL_T / 2, y2)


# Outer rectangle
hwall(-6, +6, +5)
hwall(-6, +6, -5)
vwall(-6, -5, +5)
vwall(+6, -5, +5)

# Inner strawberry rows -> S shape
hwall(-6, +4, +3)
hwall(-4, +6, +1)
hwall(-6, +4, -1)
hwall(-4, +6, -3)

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       'chapt8_ws', 'src', 'fishbot_navigation2', 'maps')
os.makedirs(OUT_DIR, exist_ok=True)

pgm_path = os.path.join(OUT_DIR, 's_maze.pgm')
with open(pgm_path, 'wb') as f:
    f.write(f'P5\n{WIDTH_PX} {HEIGHT_PX}\n255\n'.encode())
    f.write(bytes(pixels))

yaml_path = os.path.join(OUT_DIR, 's_maze.yaml')
with open(yaml_path, 'w', encoding='utf-8') as f:
    f.write(
        'image: s_maze.pgm\n'
        'mode: trinary\n'
        f'resolution: {RESOLUTION}\n'
        f'origin: [{X_MIN}, {Y_MIN}, 0]\n'
        'negate: 0\n'
        'occupied_thresh: 0.65\n'
        'free_thresh: 0.25\n'
    )

print(f'Wrote {pgm_path}  ({WIDTH_PX}x{HEIGHT_PX})')
print(f'Wrote {yaml_path}')
