import math
import random
from .settings import WIDTH, HEIGHT


def chaikin(points, iterations=2):
    points = [p for p in points]
    for _ in range(iterations):
        if len(points) < 2:
            break
        output = []
        output.append(points[0])
        for i in range(len(points) - 1):
            a = points[i]
            b = points[i + 1]
            q = (a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25)
            r = (a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75)
            output.extend((q, r))
        output.append(points[-1])
        points = output
    return points


def make_road(level):
    rng = random.Random(level * 7919 + 104729)
    style = (level - 1) % 6
    flip_y = rng.random() < 0.5
    jitter = rng.randint(-12, 12)
    if style == 0:
        points = []
        for x in range(-40, 1181, 55):
            phase = (x + 40) / 1220 * math.pi * 2
            sign = -1 if flip_y else 1
            y = 360 + sign * (112 * math.sin(phase))
            points.append((x, y))
    elif style == 1:
        points = [(-40, 190), (150, 190), (150, 520), (355, 520),
                  (355, 175), (585, 175), (585, 535), (815, 535),
                  (815, 200), (1010, 200), (1010, 360), (1180, 360)]
    elif style == 2:
        points = [(-40, 360), (80, 360)]
        ys = [165, 555, 165, 555, 165, 555, 165]
        for i, y in enumerate(ys):
            points.append((170 + i * 145, y + rng.randint(-15, 15)))
        points.extend([(1160, 360), (1180, 360)])
    elif style == 3:
        points = [(-40, 555), (110, 555), (110, 465), (310, 465),
                  (310, 365), (515, 365), (515, 265), (720, 265),
                  (720, 165), (930, 165), (930, 255), (1070, 255),
                  (1070, 360), (1180, 360)]
    elif style == 4:
        # A non-crossing inward coil with a clear exit to the shrine.
        points = [(-40, 360), (100, 360), (100, 170), (300, 170),
                  (300, 550), (520, 550), (520, 250), (720, 250),
                  (720, 470), (910, 470), (910, 360), (1180, 360)]
    else:
        points = [(-40, 255), (145, 255), (145, 500), (365, 500),
                  (365, 200), (590, 200), (590, 515), (815, 515),
                  (815, 245), (1010, 245), (1010, 360), (1180, 360)]

    if flip_y and style in (1, 3, 4, 5):
        points = [(x, 720 - y) for x, y in points]
    # Keep entry and shrine endpoints fixed while adding deterministic variation
    # to intermediate bends, so neighboring levels remain distinct.
    adjusted = [points[0]]
    for x, y in points[1:-1]:
        adjusted.append((x + rng.randint(-8, 8), y + jitter + rng.randint(-5, 5)))
    adjusted.append(points[-1])

    smoothed = chaikin(adjusted, 2)
    smoothed = [(max(-40, min(1180, x)), max(105, min(575, y))) for x, y in smoothed]
    smoothed[0] = (-40, adjusted[0][1])
    smoothed[-1] = (1180, 360)
    return smoothed


def point_on_road(point, road, width=44):
    px, py = point
    for i in range(len(road) - 1):
        ax, ay = road[i]
        bx, by = road[i + 1]
        vx, vy = bx - ax, by - ay
        wx, wy = px - ax, py - ay
        length_sq = vx * vx + vy * vy
        if length_sq == 0:
            continue
        t = max(0.0, min(1.0, (wx * vx + wy * vy) / length_sq))
        cx, cy = ax + t * vx, ay + t * vy
        if math.hypot(px - cx, py - cy) < width:
            return True
    return False

