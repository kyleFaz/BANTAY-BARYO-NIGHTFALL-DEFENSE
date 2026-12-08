import pygame
import math
import random
from .sprites import draw_tree, draw_hut, draw_topdown_tree, draw_topdown_hut
from .maps import make_road, point_on_road


def draw_scenery(surface, world, level, time, top_down=False, road=None):
    if top_down:
        draw_topdown_scenery(surface, world, level, time, road)
        return

    top, bottom = (10, 18, 40), world[1]
    for y in range(720):
        t = y / 719
        color = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        pygame.draw.line(surface, color, (0, y), (1280, y))

    rng = random.Random(level * 313)
    for _ in range(90):
        x = rng.randrange(1280)
        y = rng.randrange(430)
        twinkle = 150 + int(80 * math.sin(time * 2 + x))
        pygame.draw.circle(surface, (twinkle, twinkle, max(150, twinkle - 20)), (x, y), 1)

    moon_x = 150 + int(20 * math.sin(time * 0.08))
    halo = pygame.Surface((220, 220), pygame.SRCALPHA)
    pygame.draw.circle(halo, (255, 226, 150, 28), (110, 110), 108)
    pygame.draw.circle(halo, (255, 238, 176, 55), (110, 110), 76)
    surface.blit(halo, (moon_x - 110, 105 - 110))
    pygame.draw.circle(surface, (255, 238, 176), (moon_x, 105), 55)
    pygame.draw.circle(surface, (185, 187, 170), (moon_x - 18, 85), 8)
    pygame.draw.circle(surface, (202, 201, 178), (moon_x + 12, 120), 11)
    pygame.draw.circle(surface, (28, 32, 68), (moon_x + 18, 95), 46)

    pygame.draw.polygon(surface, (31, 42, 58), [(0, 420), (180, 255), (330, 420),
                                                (520, 210), (720, 420), (920, 260), (1120, 420), (1280, 300), (1280, 520), (0, 520)])
    pygame.draw.polygon(surface, (46, 58, 72), [(0, 440), (220, 330), (390, 440),
                                                (610, 300), (790, 440), (1040, 325), (1280, 430), (1280, 520), (0, 520)])
    pygame.draw.polygon(surface, (190, 205, 205), [(180, 255), (240, 320), (210, 300), (180, 330)])
    pygame.draw.polygon(surface, (190, 205, 205), [(520, 210), (590, 290), (552, 270), (520, 300)])

    for i in range(5):
        x = (int(time * (12 + i * 2)) + i * 310) % 1500 - 100
        y = 470 + i * 24
        fog = pygame.Surface((260, 50), pygame.SRCALPHA)
        pygame.draw.ellipse(fog, (180, 195, 195, 18), (0, 8, 260, 34))
        surface.blit(fog, (x, y))

    if world[0] == "Baryo sa Gabi":
        for x in (60, 300, 520, 760, 960):
            y = 620 if x % 2 else 590
            draw_hut(surface, x, y)
        for x in (100, 430, 820, 1120):
            draw_tree(surface, (x, 650), 0.8)
    elif world[0] == "Palayan":
        for y in range(440, 680, 48):
            pygame.draw.arc(surface, (90, 118, 74), (-80, y - 40, 1450, 120), 0.15, 3.0, 3)
    elif world[0] == "Kawayanan":
        rng = random.Random(12)
        for x in range(35, 1280, 85):
            h = rng.randint(100, 220)
            pygame.draw.line(surface, (75, 126, 76), (x, 720), (x, 720 - h), 8)
            pygame.draw.circle(surface, (92, 144, 76), (x, 720 - h), 10)
    elif world[0] == "Latian ng Multo":
        pygame.draw.ellipse(surface, (31, 59, 70), (0, 510, 1280, 210))
        rng = random.Random(9)
        for _ in range(14):
            x = rng.randrange(1280)
            y = rng.randrange(480, 690)
            pygame.draw.rect(surface, (160, 153, 145), (x, y, 5, 18))
    elif world[0] == "Bulkang Apoy":
        pygame.draw.polygon(surface, (72, 48, 43), [(0, 560), (220, 400), (420, 560), (700, 350), (1280, 570), (1280, 720), (0, 720)])
        rng = random.Random(level)
        for _ in range(16):
            x = rng.randrange(1280)
            y = (rng.randrange(300, 720) - int(time * 25)) % 720
            pygame.draw.circle(surface, (255, 118, 44), (x, y), rng.choice((2, 3, 4)))
    else:
        for x in (80, 330, 780, 1100):
            draw_tree(surface, (x, 600), 1.2, (71, 123, 97))

    for i in range(18):
        x = (i * 83 + int(time * (8 + i % 4))) % 1280
        y = 500 + int(35 * math.sin(time + i))
        pygame.draw.circle(surface, (112, 210, 148), (x, y), 2)


def draw_topdown_scenery(surface, world, level, time, road=None):
    name = world[0]
    ground_colors = {
        "Baryo sa Gabi": (36, 57, 43),
        "Palayan": (62, 78, 47),
        "Kawayanan": (30, 59, 48),
        "Latian ng Multo": (39, 61, 58),
        "Bulkang Apoy": (72, 49, 39),
        "Kaharian ng Balete": (31, 57, 52),
    }
    base = ground_colors.get(name, (36, 57, 43))
    for y in range(720):
        shade = 0.72 + 0.28 * (1 - abs(y - 350) / 520)
        row = tuple(max(0, min(255, int(channel * shade))) for channel in base)
        pygame.draw.line(surface, row, (0, y), (1280, y))

    route = road if road is not None else make_road(level)
    rng = random.Random(level * 149 + 37)
    fleck_colors = {
        "Bulkang Apoy": ((104, 67, 45), (88, 59, 43), (132, 76, 46)),
        "Latian ng Multo": ((54, 80, 68), (48, 71, 66), (75, 96, 76)),
        "Palayan": ((82, 98, 57), (75, 91, 52), (95, 106, 62)),
    }.get(name, ((48, 72, 49), (43, 67, 45), (57, 80, 54)))
    for _ in range(260):
        x, y = rng.randrange(1280), rng.randrange(70, 600)
        if point_on_road((x, y), route, 74):
            continue
        color = rng.choice(fleck_colors)
        pygame.draw.ellipse(surface, color, (x, y, rng.randint(2, 6), rng.randint(2, 5)))
    grass_colors = {
        "Bulkang Apoy": ((126, 74, 44), (104, 63, 43), (157, 85, 44)),
        "Latian ng Multo": ((66, 94, 78), (57, 84, 73), (80, 107, 81)),
        "Palayan": ((108, 128, 69), (92, 113, 62), (131, 143, 74)),
        "Kaharian ng Balete": ((63, 113, 78), (52, 97, 70), (82, 133, 86)),
    }.get(name, ((75, 111, 63), (63, 98, 58), (93, 124, 69)))
    for _ in range(85):
        x, y = rng.randrange(1280), rng.randrange(80, 590)
        if point_on_road((x, y), route, 78):
            continue
        color = rng.choice(grass_colors)
        for offset in (-4, 0, 4):
            pygame.draw.line(surface, color, (x + offset, y + 3), (x + offset - 2, y - 3), 1)

    if name == "Palayan":
        for y in range(110, 620, 88):
            pygame.draw.lines(surface, (87, 107, 59), False,
                              [(0, y + 34), (250, y + 18), (520, y + 42), (870, y + 14), (1280, y + 35)], 5)
            pygame.draw.lines(surface, (104, 127, 72), False,
                              [(0, y + 39), (250, y + 23), (520, y + 47), (870, y + 19), (1280, y + 40)], 2)
            pygame.draw.line(surface, (87, 122, 102), (0, y + 42), (1280, y + 42), 1)
    elif name == "Kawayanan":
        for x, y in ((110, 145), (330, 510), (590, 120), (850, 515), (1090, 150)):
            if not point_on_road((x, y), route, 80):
                pygame.draw.circle(surface, (25, 50, 39), (x, y), 48)
                pygame.draw.circle(surface, (48, 87, 55), (x, y), 39, 3)
                for angle in range(0, 360, 45):
                    direction = pygame.Vector2(1, 0).rotate(angle)
                    start = pygame.Vector2(x, y) + direction * 13
                    end = pygame.Vector2(x, y) + direction * 40
                    pygame.draw.line(surface, (83, 122, 66), start, end, 3)
    elif name == "Latian ng Multo":
        for x, y, rx, ry in ((190, 185, 90, 38), (480, 515, 120, 45), (790, 130, 110, 42), (1060, 490, 125, 48)):
            if not point_on_road((x, y), route, 110):
                pygame.draw.ellipse(surface, (28, 55, 55), (x - rx, y - ry, rx * 2, ry * 2))
                pygame.draw.ellipse(surface, (67, 103, 93), (x - rx + 7, y - ry + 5, rx * 2 - 14, ry * 2 - 13), 2)
                pygame.draw.ellipse(surface, (80, 126, 112), (x - 17, y - 5, 34, 10), 1)
    elif name == "Bulkang Apoy":
        for index in range(7):
            x = 70 + index * 190
            y = 125 + (index % 2) * 405
            pygame.draw.lines(surface, (106, 63, 42), False,
                              [(x, y), (x + 24, y + 28), (x + 12, y + 55), (x + 38, y + 83)], 5)
            pygame.draw.lines(surface, (232, 103, 39), False,
                              [(x, y), (x + 24, y + 28), (x + 12, y + 55), (x + 38, y + 83)], 2)
        for i in range(14):
            x = (i * 97 + int(time * (12 + i % 3))) % 1280
            y = (i * 59 + int(time * 17)) % 600 + 60
            pygame.draw.circle(surface, (255, 139, 55), (x, y), 2 + i % 2)
    elif name == "Kaharian ng Balete":
        for x, y in ((115, 150), (330, 520), (565, 120), (845, 510), (1090, 150)):
            if not point_on_road((x, y), route, 85):
                draw_topdown_tree(surface, (x, y), 38, (52, 112, 77))

    if name == "Baryo sa Gabi":
        huts = ((100, 145), (290, 520), (485, 130), (720, 535), (925, 120), (1055, 535))
        for x, y in huts:
            if not point_on_road((x, y), route, 92):
                draw_topdown_hut(surface, (x, y), 62)
        palms = ((190, 350), (420, 470), (690, 130), (930, 390), (1100, 255))
        for x, y in palms:
            if not point_on_road((x, y), route, 82):
                draw_topdown_tree(surface, (x, y), 26, (57, 112, 69))
    elif name == "Palayan":
        for x, y in ((145, 145), (460, 535), (875, 145), (1080, 535)):
            if not point_on_road((x, y), route, 88):
                draw_topdown_hut(surface, (x, y), 54)
    elif name == "Kawayanan":
        for x, y in ((130, 130), (1030, 535)):
            if not point_on_road((x, y), route, 88):
                draw_topdown_hut(surface, (x, y), 52)
    elif name == "Latian ng Multo":
        for x, y in ((100, 120), (335, 535), (650, 115), (940, 535), (1100, 125)):
            if not point_on_road((x, y), route, 86):
                pygame.draw.ellipse(surface, (24, 34, 34), (x - 17, y - 11, 34, 22))
                pygame.draw.ellipse(surface, (124, 132, 119), (x - 13, y - 9, 26, 17))
                pygame.draw.line(surface, (191, 188, 163), (x, y - 7), (x, y + 7), 3)
                pygame.draw.line(surface, (191, 188, 163), (x - 6, y - 2), (x + 6, y - 2), 3)
    elif name == "Bulkang Apoy":
        for x, y, radius in ((135, 120, 20), (335, 535, 26), (625, 115, 18), (880, 535, 24), (1090, 130, 20)):
            if not point_on_road((x, y), route, 80):
                pygame.draw.ellipse(surface, (37, 34, 33), (x - radius, y - radius // 2, radius * 2, radius))
                pygame.draw.ellipse(surface, (105, 78, 64), (x - radius + 5, y - radius // 2 + 3, radius * 2 - 10, radius - 7), 2)
    else:
        for x, y in ((130, 135), (320, 535), (590, 120), (850, 530), (1080, 140)):
            if not point_on_road((x, y), route, 85):
                draw_topdown_tree(surface, (x, y), 35, (55, 128, 87))

    for i in range(18):
        x = (i * 83 + int(time * (8 + i % 4))) % 1280
        y = 70 + ((i * 47 + int(15 * math.sin(time + i))) % 520)
        glow = 170 + int(70 * (0.5 + 0.5 * math.sin(time * 2 + i)))
        pygame.draw.circle(surface, (80, glow, 150), (x, y), 2)
