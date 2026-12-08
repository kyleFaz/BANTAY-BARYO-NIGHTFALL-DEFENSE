import pygame
import math


def shade(color, amount):
    return tuple(max(0, min(255, int(c * amount))) for c in color)


def ellipse_shadow(surface, pos, width, height, alpha=90):
    shadow = pygame.Surface((width * 2 + 8, height * 2 + 8), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (8, 10, 18, alpha), shadow.get_rect())
    surface.blit(shadow, (int(pos[0] - width - 4), int(pos[1] - height + 2)))


def draw_tree(surface, pos, scale=1.0, accent=(70, 120, 83)):
    x, y = pos
    ellipse_shadow(surface, (x, y + 2), int(28 * scale), int(7 * scale), 55)
    pygame.draw.polygon(surface, (58, 42, 31),
        [(int(x - 9 * scale), int(y)), (int(x - 5 * scale), int(y - 54 * scale)),
         (int(x + 5 * scale), int(y - 54 * scale)), (int(x + 10 * scale), int(y))])
    pygame.draw.line(surface, (126, 87, 49), (int(x - 3 * scale), int(y - 50 * scale)),
                     (int(x - 7 * scale), int(y - 8 * scale)), max(2, int(3 * scale)))
    canopy = [(-18, -48, 20), (16, -51, 22), (0, -68, 25), (-30, -66, 14), (28, -68, 16)]
    for dx, dy, r in canopy:
        cx, cy, cr = int((x + dx * scale)), int((y + dy * scale)), int(r * scale)
        pygame.draw.circle(surface, shade(accent, 0.55), (cx + 3, cy + 4), cr)
        pygame.draw.circle(surface, accent, (cx, cy), cr)
        pygame.draw.circle(surface, shade(accent, 1.35), (cx - cr // 3, cy - cr // 3), max(3, cr // 3))


def draw_hut(surface, x, y, scale=1.0):
    ellipse_shadow(surface, (x, y + 26), int(44 * scale), int(10 * scale), 75)
    wall = pygame.Rect(int(x - 30 * scale), int(y - 8 * scale), int(60 * scale), int(34 * scale))
    pygame.draw.rect(surface, (92, 61, 38), wall)
    pygame.draw.rect(surface, (126, 84, 48), (wall.x + 5, wall.y + 5, wall.w - 10, wall.h - 5))
    for lx in range(wall.x + 8, wall.right - 4, max(6, int(10 * scale))):
        pygame.draw.line(surface, (82, 52, 34), (lx, wall.y + 4), (lx, wall.bottom), 2)
    roof = [(int(x - 43 * scale), int(y - 7 * scale)), (int(x), int(y - 42 * scale)),
            (int(x + 43 * scale), int(y - 7 * scale))]
    pygame.draw.polygon(surface, (48, 35, 31), [(px + 4, py + 5) for px, py in roof])
    pygame.draw.polygon(surface, (112, 73, 43), roof)
    pygame.draw.line(surface, (174, 125, 70), (roof[0][0], roof[0][1]), (roof[1][0], roof[1][1]), 3)
    for i in range(-25, 26, 10):
        pygame.draw.line(surface, (71, 48, 35), (int(x + i * scale), int(y - 32 + abs(i) * 0.45)),
                         (int(x + i * scale), int(y - 9 * scale)), max(1, int(2 * scale)))
    door = pygame.Rect(int(x - 8 * scale), int(y + 5 * scale), int(16 * scale), int(21 * scale))
    pygame.draw.rect(surface, (47, 34, 29), door, border_radius=3)
    pygame.draw.rect(surface, (255, 184, 62), door, border_radius=3)
    glow = pygame.Surface((40, 50), pygame.SRCALPHA)
    pygame.draw.ellipse(glow, (255, 190, 70, 35), glow.get_rect())
    surface.blit(glow, (int(x - 20), int(y - 12)))


def draw_topdown_tree(surface, pos, radius=28, accent=(65, 123, 80)):
    x, y = map(int, pos)
    pygame.draw.ellipse(surface, (12, 19, 18), (x - radius - 5, y - radius // 2, radius * 2 + 10, radius + 12))
    pygame.draw.circle(surface, shade(accent, 0.42), (x + 3, y + 4), radius)
    lobes = ((-0.42, -0.08), (-0.25, -0.38), (0.12, -0.43), (0.42, -0.22),
             (0.42, 0.18), (0.16, 0.42), (-0.24, 0.36), (-0.44, 0.2), (0, 0))
    for index, (dx, dy) in enumerate(lobes):
        cx = int(x + dx * radius)
        cy = int(y + dy * radius)
        leaf_radius = int(radius * (0.45 if index < 8 else 0.53))
        leaf_color = shade(accent, (0.94, 1.08, 1.18)[index % 3])
        pygame.draw.circle(surface, shade(leaf_color, 0.58), (cx + 2, cy + 3), leaf_radius)
        pygame.draw.circle(surface, leaf_color, (cx, cy), leaf_radius)
    for dx, dy in ((-0.28, -0.2), (0.18, -0.27), (0.28, 0.16), (-0.16, 0.24)):
        pygame.draw.circle(surface, shade(accent, 1.38),
                           (int(x + dx * radius), int(y + dy * radius)), max(2, radius // 8))
    pygame.draw.circle(surface, (89, 61, 38), (x, y), max(3, radius // 7))


def draw_topdown_hut(surface, pos, size=58):
    x, y = map(int, pos)
    width = size
    height = int(size * 0.72)
    rect = pygame.Rect(x - width // 2, y - height // 2, width, height)
    pygame.draw.ellipse(surface, (10, 17, 17), (rect.x - 8, rect.y + height // 2, width + 16, height // 2))
    pygame.draw.rect(surface, (59, 39, 28), rect.inflate(6, 6), border_radius=8)
    pygame.draw.rect(surface, (113, 73, 43), rect, border_radius=7)
    pygame.draw.rect(surface, (148, 101, 57), rect.inflate(-8, -8), border_radius=5)
    for offset in range(-width // 2 + 9, width // 2 - 5, 8):
        pygame.draw.line(surface, (106, 69, 43), (x + offset, rect.y + 5), (x + offset + 4, rect.bottom - 5), 2)
    pygame.draw.line(surface, (192, 139, 77), (rect.x + 5, rect.y + 5), (rect.right - 5, rect.y + 5), 2)
    door = pygame.Rect(x - 7, rect.bottom - 13, 14, 11)
    pygame.draw.rect(surface, (38, 29, 24), door, border_radius=3)
    pygame.draw.rect(surface, (255, 190, 75), (x - 3, rect.y + 8, 6, 5), border_radius=2)


def draw_parol(surface, pos, size=22, color=(255, 196, 75), rotation=0):
    x, y = map(int, pos)
    halo = pygame.Surface((size * 4, size * 4), pygame.SRCALPHA)
    pygame.draw.circle(halo, (*color, 24), (size * 2, size * 2), size * 2)
    pygame.draw.circle(halo, (*color, 48), (size * 2, size * 2), size)
    surface.blit(halo, (x - size * 2, y - size * 2))

    points = []
    for index in range(10):
        angle = math.radians(rotation + index * 36 - 90)
        radius = size if index % 2 == 0 else size * 0.48
        points.append((int(x + math.cos(angle) * radius), int(y + math.sin(angle) * radius)))
    pygame.draw.polygon(surface, shade(color, 0.55), [(px + 2, py + 3) for px, py in points])
    pygame.draw.polygon(surface, color, points)
    pygame.draw.polygon(surface, (255, 238, 180), points, 2)
    pygame.draw.circle(surface, (255, 246, 202), (x, y), max(3, size // 4))


def draw_topdown_shrine(surface, pos, time=0):
    x, y = map(int, pos)
    pulse = int(3 * math.sin(time * 2.5))
    pygame.draw.ellipse(surface, (11, 18, 19), (x - 76, y - 28, 152, 74))
    pygame.draw.circle(surface, (40, 61, 43), (x, y), 68)
    pygame.draw.circle(surface, (108, 91, 56), (x, y), 57, 3)
    for angle in range(0, 360, 45):
        direction = pygame.Vector2(1, 0).rotate(angle)
        leaf = pygame.Vector2(x, y) + direction * 45
        leaf_pos = (int(leaf.x), int(leaf.y))
        inner_pos = (int(leaf.x - direction.x * 4), int(leaf.y - direction.y * 4))
        pygame.draw.circle(surface, (39, 93, 59), leaf_pos, 19)
        pygame.draw.circle(surface, (67, 133, 77), inner_pos, 12)
    pygame.draw.circle(surface, (72, 81, 57), (x, y), 35)
    pygame.draw.circle(surface, (195, 154, 76), (x, y), 32, 3)
    pygame.draw.rect(surface, (58, 42, 31), (x - 19, y - 17, 38, 35), border_radius=4)
    roof = [(x - 24, y), (x, y - 26), (x + 24, y), (x, y + 22)]
    pygame.draw.polygon(surface, (91, 51, 36), [(px + 3, py + 4) for px, py in roof])
    pygame.draw.polygon(surface, (163, 94, 49), roof)
    pygame.draw.polygon(surface, (224, 159, 73), [(x - 14, y), (x, y - 16), (x, y + 13)], 2)
    pygame.draw.polygon(surface, (104, 57, 39), [(x, y - 16), (x + 14, y), (x, y + 13)], 1)
    pygame.draw.circle(surface, (255, 220, 111), (x, y + pulse), 5)
    pygame.draw.circle(surface, (255, 202, 90), (x, y + pulse), 11 + abs(pulse), 2)


def draw_defender_icon(surface, key, pos, size, color):
    x, y = map(int, pos)
    r = max(8, size // 2)
    outline = (35, 25, 30)
    wood = (112, 72, 45)
    wood_light = (171, 120, 68)
    gem = tuple(min(255, channel + 65) for channel in color)
    spike_length = max(2, int(r * 0.2))

    pygame.draw.circle(surface, (9, 10, 17), (x + 2, y + 3), r)
    if r >= 24:
        glow_size = r * 2 + 10
        glow = pygame.Surface((glow_size, glow_size), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*color, 35), (glow_size // 2, glow_size // 2),
                           int(r * 0.92))
        surface.blit(glow, (x - glow_size // 2, y - glow_size // 2))

    pygame.draw.circle(surface, outline, (x, y), r)
    pygame.draw.circle(surface, shade(color, 0.75), (x, y), max(1, r - 2))

    for angle in range(0, 360, 45):
        direction = pygame.Vector2(1, 0).rotate(angle)
        tangent = pygame.Vector2(-direction.y, direction.x)
        center = pygame.Vector2(x, y) + direction * (r * 0.78)
        tip = center + direction * spike_length
        points = [
            (round(tip.x), round(tip.y)),
            (round((center + tangent * spike_length * 0.72).x),
             round((center + tangent * spike_length * 0.72).y)),
            (round((center - direction * spike_length * 0.38).x),
             round((center - direction * spike_length * 0.38).y)),
            (round((center - tangent * spike_length * 0.72).x),
             round((center - tangent * spike_length * 0.72).y)),
        ]
        pygame.draw.polygon(surface, outline, [(px + 1, py + 2) for px, py in points])
        pygame.draw.polygon(surface, gem, points)
        pygame.draw.polygon(surface, shade(color, 0.58), points, 1)

    outer_ring = int(r * 0.72)
    wood_ring = int(r * 0.64)
    center_ring = int(r * 0.49)
    inner_radius = int(r * 0.4)
    pygame.draw.circle(surface, outline, (x, y), outer_ring)
    pygame.draw.circle(surface, wood_light, (x, y), wood_ring)
    pygame.draw.circle(surface, wood, (x, y), int(r * 0.57))
    pygame.draw.circle(surface, (73, 47, 39), (x, y), center_ring)
    pygame.draw.circle(surface, (26, 27, 38), (x, y), inner_radius)

    for angle in range(0, 360, 45):
        direction = pygame.Vector2(1, 0).rotate(angle)
        start = pygame.Vector2(x, y) + direction * (r * 0.51)
        end = pygame.Vector2(x, y) + direction * (r * 0.66)
        pygame.draw.line(surface, outline, (round(start.x), round(start.y)),
                         (round(end.x), round(end.y)), max(1, r // 11))
        rivet = pygame.Vector2(x, y) + direction * (r * 0.59)
        rivet_pos = (round(rivet.x), round(rivet.y))
        pygame.draw.circle(surface, (48, 34, 33), rivet_pos, max(1, r // 13))
        pygame.draw.circle(surface, (226, 184, 112), rivet_pos, max(1, r // 20))

    symbol = max(3, int(r * 0.35))
    light = tuple(min(255, channel + 92) for channel in color)
    dark = shade(color, 0.48)
    line_width = max(1, r // 10)

    def point(px, py):
        return round(px), round(py)

    if key == "archer":
        pygame.draw.arc(surface, light,
                        (x - symbol, y - symbol, symbol * 2, symbol * 2),
                        math.radians(65), math.radians(295), line_width)
        pygame.draw.line(surface, (255, 238, 205),
                         (x - symbol // 2, y + symbol // 2),
                         (x + symbol, y - symbol // 2), line_width)
        pygame.draw.polygon(surface, light, [
            (x + symbol, y - symbol // 2),
            (x + symbol // 2, y - symbol // 2 - line_width),
            (x + symbol // 2 + line_width, y + line_width),
        ])
    elif key == "garlic":
        pygame.draw.ellipse(surface, light,
                            (x - symbol, y - symbol // 2, symbol, symbol * 2))
        pygame.draw.ellipse(surface, color,
                            (x, y - symbol // 2, symbol, symbol * 2))
        pygame.draw.line(surface, (224, 255, 161), (x, y + symbol),
                         (x, y - symbol), line_width)
        pygame.draw.line(surface, (224, 255, 161), (x, y - symbol),
                         (x + symbol // 2, y - symbol - line_width), line_width)
    elif key == "parol":
        points = []
        for index in range(10):
            angle = -math.pi / 2 + index * math.pi / 5
            radius = symbol if index % 2 == 0 else symbol * 0.44
            points.append((round(x + math.cos(angle) * radius),
                           round(y + math.sin(angle) * radius)))
        pygame.draw.polygon(surface, dark, [(px + 1, py + 2) for px, py in points])
        pygame.draw.polygon(surface, light, points)
        pygame.draw.polygon(surface, (255, 241, 183), points, max(1, line_width // 2))
    elif key == "bell":
        pygame.draw.polygon(surface, light, [
            point(x - symbol * 0.62, y + symbol * 0.42),
            point(x - symbol * 0.48, y - symbol * 0.38),
            point(x - symbol * 0.25, y - symbol * 0.65),
            point(x + symbol * 0.25, y - symbol * 0.65),
            point(x + symbol * 0.48, y - symbol * 0.38),
            point(x + symbol * 0.62, y + symbol * 0.42),
        ])
        pygame.draw.line(surface, wood_light, (x - symbol, y + symbol // 2),
                         (x + symbol, y + symbol // 2), line_width)
        pygame.draw.circle(surface, (255, 229, 143),
                           (x, y + symbol // 2), max(1, line_width))
    elif key == "cracker":
        pygame.draw.polygon(surface, dark, [
            point(x - symbol * 0.48, y + symbol * 0.58),
            point(x - symbol * 0.68, y + symbol * 0.28),
            point(x + symbol * 0.25, y - symbol * 0.72),
            point(x + symbol * 0.57, y - symbol * 0.46),
        ])
        pygame.draw.line(surface, light,
                         point(x - symbol * 0.32, y + symbol * 0.36),
                         point(x + symbol * 0.4, y - symbol * 0.45), line_width)
        pygame.draw.line(surface, (255, 223, 125),
                         point(x + symbol * 0.35, y - symbol * 0.54),
                         point(x + symbol * 0.75, y - symbol), line_width)
        pygame.draw.circle(surface, (255, 244, 154),
                           (round(x + symbol * 0.75), round(y - symbol)), max(1, line_width))
    elif key == "shaman":
        pygame.draw.circle(surface, light, (x, y), symbol, max(1, line_width))
        pygame.draw.arc(surface, (255, 244, 221),
                        (x - symbol // 2, y - symbol // 2,
                         symbol, symbol), math.pi * 0.15,
                        math.pi * 1.75, line_width)
        pygame.draw.circle(surface, gem, (x, y), max(1, line_width))
