import pygame
import math
import random
from .settings import DEFENDERS
from .sprites import draw_defender_icon
from .bosses import BOSS_SKILLS, boss_title_for_level


ENEMY_STATS = {
    "tiyanak": {"hp": 42, "speed": 62, "reward": 10, "leak": 1, "color": (205, 84, 82)},
    "tikbalang": {"hp": 58, "speed": 92, "reward": 14, "leak": 1, "color": (137, 91, 58)},
    "kapre": {"hp": 230, "speed": 30, "reward": 28, "leak": 3, "color": (82, 50, 42)},
    "duwende": {"hp": 75, "speed": 48, "reward": 18, "leak": 1, "color": (112, 182, 122)},
    "manananggal": {"hp": 115, "speed": 78, "reward": 24, "leak": 2, "color": (134, 74, 126)},
    "nuno": {"hp": 160, "speed": 38, "reward": 26, "leak": 2, "color": (92, 139, 87)},
    "kapre_chieftain": {"hp": 1650, "speed": 26, "reward": 190, "leak": 8, "color": (105, 61, 43)},
    "aswang": {"hp": 2500, "speed": 38, "reward": 350, "leak": 10, "color": (67, 38, 84)},
    "kapre_boss": {"hp": 2500, "speed": 29, "reward": 360, "leak": 10, "color": (91, 52, 39)},
    "white_lady": {"hp": 2200, "speed": 34, "reward": 350, "leak": 9, "color": (178, 192, 202)},
    "nuno_sa_punso": {"hp": 2300, "speed": 30, "reward": 350, "leak": 9, "color": (103, 133, 77)},
    "tikbalang_boss": {"hp": 2300, "speed": 65, "reward": 350, "leak": 10, "color": (132, 83, 55)},
    "multo": {"hp": 2200, "speed": 36, "reward": 350, "leak": 9, "color": (115, 126, 171)},
}


class Enemy:
    def __init__(self, kind, level, road, wave=1):
        self.kind = kind
        stats = ENEMY_STATS[kind].copy()
        scale = (1 + (level - 1) * 0.035
                 + max(0, wave - 1) * 0.065
                 + max(0, wave - 5) * 0.11)
        stats["hp"] *= scale
        stats["speed"] *= (1 + min(level, 30) * 0.008 + max(0, wave - 4) * 0.025)
        self.hp = self.max_hp = stats["hp"]
        self.speed = stats["speed"]
        self.reward = stats["reward"]
        self.leak = stats["leak"]
        self.color = stats["color"]
        self.road = road
        self.pos = pygame.Vector2(road[0])
        self.segment = 0
        self.slow = 0
        self.stun = 0
        self.dead = False
        self.hit_flash = 0
        self.damage_idle = 0
        self.age = random.uniform(0, 10)
        self.boss = kind in BOSS_SKILLS
        self.final_boss = kind == "aswang"
        self.boss_title = boss_title_for_level(kind, level) if self.boss else ""
        self.summoned = False
        self.enraged = False
        self.special_target = None
        self.special_warning = 0
        self.special_cooldown = 4.0 if kind == "kapre_chieftain" else 5.5

    def update(self, dt, enemies):
        if self.dead:
            return
        self.age += dt
        self.hit_flash = max(0, self.hit_flash - dt)
        self.damage_idle += dt
        self.slow = max(0, self.slow - dt)
        self.stun = max(0, self.stun - dt)
        if self.boss:
            if self.final_boss and self.hp < self.max_hp * 0.5 and not self.summoned:
                self.summoned = True
            if self.final_boss and self.hp < self.max_hp * 0.25 and not self.enraged:
                self.enraged = True
                self.speed *= 1.35
        if self.stun > 0:
            return
        mult = 0.55 if self.slow > 0 else 1
        if self.enraged:
            mult *= 1.25
        if self.kind == "manananggal":
            target = pygame.Vector2(self.road[-1])
            direction = target - self.pos
            if direction.length() > 3:
                self.pos += direction.normalize() * self.speed * mult * dt
            else:
                self.dead = True
            return
        if self.kind == "nuno":
            for other in enemies:
                if other is not self and other.pos.distance_to(self.pos) < 100:
                    other.speed = min(other.speed * 1.001, ENEMY_STATS[other.kind]["speed"] * 1.5)
        distance_left = self.speed * mult * dt
        while distance_left > 0 and self.segment < len(self.road) - 1:
            target = pygame.Vector2(self.road[self.segment + 1])
            direction = target - self.pos
            segment_length = direction.length()
            if segment_length <= distance_left or segment_length < 0.001:
                self.pos = target
                distance_left -= segment_length
                self.segment += 1
            else:
                self.pos += direction * (distance_left / segment_length)
                distance_left = 0
        if self.segment >= len(self.road) - 1:
            self.dead = True

    def damage(self, amount):
        self.hp -= amount
        self.hit_flash = 0.09
        self.damage_idle = 0
        if self.hp <= 0:
            self.dead = True
        return True

    def draw(self, surface, time):
        x, y = int(self.pos.x), int(self.pos.y)
        if self.special_target is not None and self.special_warning > 0:
            target = self.special_target.pos
            warning_color = BOSS_SKILLS[self.kind]["color"]
            endpoint = (int(target.x), int(target.y))
            pygame.draw.line(surface, (63, 34, 54), (x, y), endpoint, 7)
            pygame.draw.line(surface, warning_color, (x, y), endpoint, 2)
            radius = 36 + int(5 * math.sin(time * 16))
            pygame.draw.circle(surface, warning_color, endpoint, radius, 2)
        bob = int(math.sin(time * 5 + self.age) * 2)
        y += bob
        stride = int(math.sin(self.age * 11) * 3)
        shadow_width = 42 if self.boss else 28
        pygame.draw.ellipse(surface, (10, 12, 20), (x - shadow_width // 2, y + 9, shadow_width, 11))
        if self.kind == "tiyanak":
            pygame.draw.line(surface, (91, 38, 48), (x - 5, y + 4), (x - 9 - stride, y + 12), 3)
            pygame.draw.line(surface, (91, 38, 48), (x + 4, y + 4), (x + 8 + stride, y + 12), 3)
            pygame.draw.polygon(surface, (104, 42, 52), [(x - 9, y - 1), (x - 7, y - 13), (x, y - 16), (x + 8, y - 10), (x + 9, y + 4), (x, y + 9)])
            pygame.draw.polygon(surface, (177, 75, 74), [(x - 6, y - 3), (x - 3, y - 12), (x + 5, y - 9), (x + 5, y + 2)])
            pygame.draw.circle(surface, (242, 165, 94), (x - 4, y - 9), 3)
            pygame.draw.circle(surface, (242, 165, 94), (x + 4, y - 9), 3)
            pygame.draw.circle(surface, (28, 17, 22), (x - 4, y - 9), 1)
            pygame.draw.circle(surface, (28, 17, 22), (x + 4, y - 9), 1)
            pygame.draw.polygon(surface, (248, 224, 184), [(x - 5, y - 2), (x - 1, y + 3), (x + 3, y - 2)])
        elif self.kind == "tikbalang":
            pygame.draw.ellipse(surface, (66, 42, 31), (x - 14, y - 2, 28, 15))
            pygame.draw.line(surface, (60, 39, 31), (x - 9, y + 6), (x - 11 - stride, y + 15), 3)
            pygame.draw.line(surface, (60, 39, 31), (x + 8, y + 6), (x + 10 + stride, y + 15), 3)
            pygame.draw.polygon(surface, (86, 56, 38), [(x + 3, y - 5), (x + 7, y - 17), (x + 13, y - 20), (x + 15, y - 8), (x + 10, y + 1)])
            pygame.draw.ellipse(surface, (157, 107, 67), (x + 2, y - 13, 14, 11))
            pygame.draw.polygon(surface, (58, 42, 34), [(x + 6, y - 16), (x + 3, y - 27), (x + 10, y - 19)])
            pygame.draw.polygon(surface, (58, 42, 34), [(x + 12, y - 15), (x + 20, y - 24), (x + 17, y - 11)])
            pygame.draw.line(surface, (238, 199, 144), (x + 9, y - 12), (x + 17, y - 10), 3)
            pygame.draw.circle(surface, (255, 184, 76), (x + 10, y - 14), 2)
            pygame.draw.line(surface, (185, 140, 91), (x - 6, y - 1), (x - 11, y + 3), 2)
        elif self.kind == "kapre":
            pygame.draw.line(surface, (45, 32, 29), (x - 12, y - 7), (x - 21, y + 4), 7)
            pygame.draw.line(surface, (45, 32, 29), (x + 12, y - 7), (x + 21, y + 3), 7)
            pygame.draw.polygon(surface, (55, 38, 32), [(x - 17, y + 15), (x - 18, y - 12), (x - 11, y - 24), (x + 11, y - 24), (x + 18, y - 12), (x + 16, y + 15)])
            pygame.draw.polygon(surface, (91, 59, 43), [(x - 10, y + 9), (x - 11, y - 11), (x, y - 19), (x + 12, y - 10), (x + 10, y + 9)])
            pygame.draw.ellipse(surface, (133, 87, 57), (x - 11, y - 25, 22, 16))
            pygame.draw.line(surface, (56, 39, 32), (x - 11, y - 14), (x + 11, y - 14), 4)
            pygame.draw.circle(surface, (255, 135, 42), (x - 4, y - 17), 2)
            pygame.draw.circle(surface, (255, 135, 42), (x + 4, y - 17), 2)
            pygame.draw.line(surface, (240, 106, 40), (x + 10, y - 20), (x + 19, y - 25), 3)
            pygame.draw.circle(surface, (255, 202, 82), (x + 20, y - 26), 3)
        elif self.kind in ("kapre_chieftain", "kapre_boss"):
            pygame.draw.line(surface, (45, 28, 25), (x - 19, y - 9), (x - 34, y + 9), 10)
            pygame.draw.line(surface, (45, 28, 25), (x + 19, y - 9), (x + 34, y + 9), 10)
            pygame.draw.polygon(surface, (48, 32, 29), [(x - 23, y + 22), (x - 27, y - 17), (x - 16, y - 32),
                                                        (x + 16, y - 32), (x + 27, y - 17), (x + 23, y + 22)])
            pygame.draw.polygon(surface, (117, 68, 45), [(x - 17, y + 16), (x - 17, y - 14), (x, y - 27),
                                                         (x + 19, y - 12), (x + 16, y + 16)])
            pygame.draw.ellipse(surface, (154, 96, 59), (x - 14, y - 34, 28, 23))
            pygame.draw.polygon(surface, (58, 38, 31), [(x - 21, y - 26), (x - 30, y - 47), (x - 9, y - 35),
                                                        (x, y - 49), (x + 9, y - 35), (x + 30, y - 47), (x + 20, y - 24)])
            pygame.draw.circle(surface, (255, 132, 45), (x - 6, y - 23), 3)
            pygame.draw.circle(surface, (255, 132, 45), (x + 6, y - 23), 3)
            pygame.draw.line(surface, (220, 136, 68), (x + 29, y - 4), (x + 42, y - 37), 6)
            pygame.draw.circle(surface, (255, 111, 58), (x + 42, y - 39), 7)
            if self.kind == "kapre_boss":
                pygame.draw.polygon(surface, (238, 194, 72), [(x - 17, y - 32), (x - 11, y - 44),
                                                               (x - 4, y - 33), (x + 3, y - 45),
                                                               (x + 12, y - 31)])
        elif self.kind == "white_lady":
            pygame.draw.polygon(surface, (46, 49, 61), [(x - 11, y - 14), (x - 29, y + 20),
                                                        (x - 20, y + 27), (x + 22, y + 27),
                                                        (x + 29, y + 20), (x + 10, y - 14)])
            pygame.draw.polygon(surface, (223, 226, 225), [(x - 8, y - 10), (x - 22, y + 19),
                                                           (x - 15, y + 23), (x + 16, y + 23),
                                                           (x + 23, y + 19), (x + 8, y - 10)])
            pygame.draw.ellipse(surface, (231, 218, 210), (x - 12, y - 34, 24, 28))
            pygame.draw.polygon(surface, (39, 36, 47), [(x - 12, y - 25), (x - 17, y - 41),
                                                        (x + 13, y - 39), (x + 12, y - 23),
                                                        (x + 7, y - 29), (x - 4, y - 30)])
            pygame.draw.circle(surface, (132, 61, 79), (x - 5, y - 21), 2)
            pygame.draw.circle(surface, (132, 61, 79), (x + 5, y - 21), 2)
            pygame.draw.line(surface, (190, 197, 197), (x - 7, y + 3), (x - 12, y + 17), 2)
            pygame.draw.line(surface, (190, 197, 197), (x + 7, y + 3), (x + 12, y + 17), 2)
        elif self.kind == "nuno_sa_punso":
            pygame.draw.polygon(surface, (53, 76, 48), [(x - 29, y + 20), (x - 27, y + 2),
                                                        (x - 17, y - 11), (x - 9, y - 27),
                                                        (x + 9, y - 27), (x + 18, y - 11),
                                                        (x + 28, y + 3), (x + 27, y + 20)])
            pygame.draw.polygon(surface, (115, 142, 83), [(x - 21, y + 15), (x - 16, y - 3),
                                                          (x - 7, y - 20), (x + 7, y - 20),
                                                          (x + 18, y - 2), (x + 20, y + 15)])
            pygame.draw.ellipse(surface, (156, 130, 89), (x - 14, y - 36, 28, 22))
            pygame.draw.polygon(surface, (78, 60, 42), [(x - 19, y - 30), (x - 24, y - 42),
                                                        (x - 8, y - 36), (x, y - 47),
                                                        (x + 9, y - 36), (x + 24, y - 42),
                                                        (x + 18, y - 28)])
            pygame.draw.circle(surface, (255, 221, 130), (x - 6, y - 26), 3)
            pygame.draw.circle(surface, (255, 221, 130), (x + 6, y - 26), 3)
            pygame.draw.line(surface, (77, 51, 35), (x - 28, y + 7), (x - 38, y + 22), 4)
            pygame.draw.line(surface, (77, 51, 35), (x + 28, y + 7), (x + 38, y + 22), 4)
        elif self.kind == "tikbalang_boss":
            pygame.draw.ellipse(surface, (48, 34, 31), (x - 28, y - 4, 56, 27))
            pygame.draw.line(surface, (47, 32, 29), (x - 17, y + 12), (x - 23 - stride, y + 27), 6)
            pygame.draw.line(surface, (47, 32, 29), (x + 16, y + 12), (x + 22 + stride, y + 27), 6)
            pygame.draw.polygon(surface, (70, 43, 34), [(x + 5, y - 8), (x + 11, y - 29),
                                                        (x + 24, y - 37), (x + 34, y - 25),
                                                        (x + 27, y - 8), (x + 17, y + 1)])
            pygame.draw.ellipse(surface, (150, 97, 60), (x + 15, y - 35, 25, 18))
            pygame.draw.polygon(surface, (40, 30, 29), [(x + 18, y - 31), (x + 12, y - 49),
                                                        (x + 27, y - 38), (x + 38, y - 51),
                                                        (x + 34, y - 30)])
            pygame.draw.polygon(surface, (39, 31, 29), [(x + 17, y - 22), (x - 6, y - 35),
                                                        (x + 14, y - 30), (x - 4, y - 17)])
            pygame.draw.circle(surface, (255, 194, 75), (x + 31, y - 27), 3)
            pygame.draw.line(surface, (200, 150, 101), (x - 19, y + 7), (x - 32, y + 15), 4)
        elif self.kind == "multo":
            pygame.draw.polygon(surface, (45, 50, 76), [(x - 21, y + 24), (x - 25, y + 2),
                                                        (x - 18, y - 20), (x, y - 35),
                                                        (x + 18, y - 20), (x + 25, y + 2),
                                                        (x + 20, y + 24), (x + 9, y + 18),
                                                        (x, y + 26), (x - 10, y + 18)])
            pygame.draw.polygon(surface, (110, 125, 162), [(x - 14, y + 17), (x - 16, y - 13),
                                                           (x, y - 28), (x + 15, y - 12),
                                                           (x + 14, y + 17), (x, y + 21)])
            pygame.draw.ellipse(surface, (208, 213, 221), (x - 11, y - 26, 22, 23))
            pygame.draw.circle(surface, (57, 55, 85), (x - 5, y - 17), 3)
            pygame.draw.circle(surface, (57, 55, 85), (x + 5, y - 17), 3)
            pygame.draw.ellipse(surface, (47, 45, 71), (x - 5, y - 9, 10, 7))
        elif self.kind == "duwende":
            pygame.draw.polygon(surface, (65, 106, 75), [(x - 9, y + 10), (x - 7, y - 2), (x, y - 8), (x + 8, y - 2), (x + 10, y + 10)])
            pygame.draw.ellipse(surface, (153, 183, 118), (x - 7, y - 15, 14, 14))
            pygame.draw.polygon(surface, (89, 61, 43), [(x - 15, y - 11), (x, y - 30), (x + 14, y - 11)])
            pygame.draw.polygon(surface, (143, 102, 59), [(x - 10, y - 13), (x, y - 26), (x + 9, y - 13)])
            pygame.draw.line(surface, (245, 211, 102), (x - 15, y - 11), (x + 15, y - 11), 3)
            pygame.draw.circle(surface, (42, 30, 25), (x - 3, y - 9), 2)
            pygame.draw.circle(surface, (42, 30, 25), (x + 3, y - 9), 2)
            pygame.draw.polygon(surface, (223, 219, 180), [(x - 4, y - 2), (x, y + 6), (x + 4, y - 2)])
        elif self.kind == "manananggal":
            wing = int(math.sin(self.age * 14) * 6)
            pygame.draw.polygon(surface, (64, 42, 87), [(x - 6, y - 3), (x - 34, y - 20 - wing), (x - 27, y + 10), (x - 11, y + 7)])
            pygame.draw.polygon(surface, (102, 58, 127), [(x + 6, y - 3), (x + 34, y - 20 + wing), (x + 27, y + 10), (x + 11, y + 7)])
            pygame.draw.line(surface, (170, 114, 177), (x - 7, y - 2), (x - 30, y - 16 - wing), 2)
            pygame.draw.line(surface, (170, 114, 177), (x + 7, y - 2), (x + 30, y - 16 + wing), 2)
            pygame.draw.line(surface, (170, 114, 177), (x - 8, y + 1), (x - 25, y + 5), 2)
            pygame.draw.line(surface, (170, 114, 177), (x + 8, y + 1), (x + 25, y + 5), 2)
            pygame.draw.ellipse(surface, (178, 92, 160), (x - 8, y - 12, 16, 26))
            pygame.draw.polygon(surface, (210, 135, 187), [(x - 6, y + 6), (x, y + 15), (x + 6, y + 6)])
            pygame.draw.circle(surface, (255, 221, 204), (x - 3, y - 6), 2)
            pygame.draw.circle(surface, (255, 221, 204), (x + 3, y - 6), 2)
        elif self.kind == "nuno":
            pygame.draw.polygon(surface, (68, 96, 59), [(x - 12, y + 12), (x - 11, y - 1), (x, y - 12), (x + 11, y - 1), (x + 12, y + 12)])
            pygame.draw.ellipse(surface, (151, 129, 91), (x - 9, y - 17, 18, 14))
            pygame.draw.polygon(surface, (65, 48, 34), [(x - 18, y - 15), (x, y - 29), (x + 18, y - 15)])
            pygame.draw.polygon(surface, (125, 93, 52), [(x - 11, y - 16), (x, y - 25), (x + 11, y - 16)])
            pygame.draw.line(surface, (49, 40, 31), (x - 18, y - 14), (x + 18, y - 14), 3)
            pygame.draw.circle(surface, (239, 218, 164), (x - 4, y - 11), 2)
            pygame.draw.circle(surface, (239, 218, 164), (x + 4, y - 11), 2)
            pygame.draw.line(surface, (197, 194, 153), (x - 3, y - 4), (x + 5, y - 4), 2)
        else:
            pygame.draw.polygon(surface, (42, 31, 62), [(x - 22, y + 15), (x - 27, y - 5), (x - 16, y - 21), (x, y - 28), (x + 16, y - 21), (x + 27, y - 5), (x + 22, y + 15)])
            pygame.draw.polygon(surface, (92, 59, 101), [(x - 16, y + 8), (x - 13, y - 14), (x, y - 22), (x + 14, y - 13), (x + 16, y + 8)])
            pygame.draw.polygon(surface, (30, 24, 42), [(x - 10, y - 16), (x, y - 26), (x + 10, y - 16), (x + 7, y - 7), (x - 7, y - 7)])
            pygame.draw.circle(surface, (255, 70, 95), (x - 6, y - 12), 3)
            pygame.draw.circle(surface, (255, 70, 95), (x + 6, y - 12), 3)
            pygame.draw.polygon(surface, (241, 218, 188), [(x - 4, y - 2), (x, y + 5), (x + 4, y - 2)])
            pygame.draw.line(surface, (163, 109, 142), (x - 18, y + 1), (x - 28, y + 13), 4)
            pygame.draw.line(surface, (163, 109, 142), (x + 18, y + 1), (x + 28, y + 13), 4)
        if self.hit_flash > 0:
            pygame.draw.circle(surface, (255, 255, 255), (x, y), 14, 2)

        if self.slow > 0:
            pygame.draw.circle(surface, (130, 190, 255), (x, y), 16, 2)
        if self.stun > 0:
            pygame.draw.circle(surface, (255, 230, 120), (x, y), 18, 2)
        if self.hp < self.max_hp or self.boss:
            bar_width = 68 if self.boss else 28
            pygame.draw.rect(surface, (35, 24, 30), (x - bar_width // 2, y - 28, bar_width, 5), border_radius=3)
            ratio = max(0, min(1, self.hp / self.max_hp))
            pygame.draw.rect(surface, (190, 72, 75), (x - bar_width // 2, y - 28, int(bar_width * ratio), 5), border_radius=3)


class Defender:
    def __init__(self, key, pos):
        self.key = key
        self.pos = pygame.Vector2(pos)
        self.level = 1
        self.cooldown = 0
        self.total_spent = DEFENDERS[key]["cost"]
        self.attack_flash = 0
        self.jinxed = 0
        self.stunned = 0
        self.stomp_warning = 0

    @property
    def data(self):
        return DEFENDERS[self.key]

    def upgrade_cost(self):
        return self.data["cost"] * self.level

    def upgrade(self):
        if self.level >= 3:
            return False
        self.level += 1
        return True

    def update(self, dt, enemies, effects, audio):
        self.cooldown -= dt
        self.attack_flash = max(0, self.attack_flash - dt)
        self.jinxed = max(0, self.jinxed - dt)
        self.stunned = max(0, self.stunned - dt)
        self.stomp_warning = max(0, self.stomp_warning - dt)
        if self.stunned > 0 or self.cooldown > 0:
            return
        targets = [e for e in enemies if not e.dead and e.pos.distance_to(self.pos) <= self.data["range"] * (1 + (self.level - 1) * 0.12)]
        if not targets:
            return
        target = min(targets, key=lambda e: e.pos.distance_to(self.pos))
        damage = self.data["damage"] * (1 + (self.level - 1) * 0.55)
        self.attack_flash = 0.12
        effects.ring(self.pos, self.data["color"], 28, 0.2, "pulse")
        effects.burst(self.pos, self.data["color"], 4)

        if self.key == "archer":
            if target.damage(damage):
                effects.beam(self.pos + pygame.Vector2(0, -10), target.pos, (255, 202, 93), 0.2, "arrow")
                effects.burst(target.pos, (255, 236, 170), 5)
            audio.defender_attack(self.key)
        elif self.key == "garlic":
            hit = False
            for enemy in targets:
                enemy.damage(damage * 0.45)
                enemy.slow = 2.0
                hit = True
            if hit:
                effects.ring(self.pos, (190, 245, 110), self.data["range"], 0.42, "pulse")
                effects.burst(self.pos, (205, 235, 123), 18)
                audio.defender_attack(self.key)
        elif self.key == "parol":
            for enemy in targets:
                if enemy.pos.distance_to(target.pos) < 75:
                    enemy.damage(damage)
            effects.beam(self.pos, target.pos, (255, 208, 91), 0.22, "orb")
            effects.ring(target.pos, (255, 186, 72), 70, 0.42, "impact")
            effects.burst(target.pos, (255, 222, 130), 18)
            audio.defender_attack(self.key)
        elif self.key == "bell":
            for enemy in targets:
                if enemy.kind != "manananggal":
                    enemy.damage(damage * 0.5)
                    enemy.stun = 1.1
            effects.ring(self.pos, (255, 226, 131), self.data["range"], 0.48, "pulse")
            effects.burst(self.pos, (255, 231, 154), 15)
            audio.defender_attack(self.key)
        elif self.key == "cracker":
            for enemy in targets:
                if enemy.kind != "manananggal" and enemy.pos.distance_to(target.pos) < 55:
                    enemy.damage(damage)
            effects.beam(self.pos, target.pos, (255, 118, 55), 0.24, "shell")
            effects.ring(target.pos, (255, 105, 50), 62, 0.46, "impact")
            effects.burst(target.pos, (255, 150, 58), 26)
            self.cooldown += 0.8
            audio.defender_attack(self.key)
        elif self.key == "shaman":
            target.damage(damage)
            current = target
            chain = sorted((e for e in targets if e is not target and not e.dead),
                           key=lambda e: e.pos.distance_to(current.pos))
            for index, enemy in enumerate(chain[:2 + self.level]):
                effects.beam(current.pos, enemy.pos, (139, 211, 255), 0.24, "lightning")
                enemy.damage(damage * (0.75 ** (index + 1)))
                current = enemy
            effects.burst(target.pos, (185, 143, 255), 18)
            audio.defender_attack(self.key)

        mult = 2 if self.jinxed > 0 else 1
        self.cooldown = self.data["cooldown"] * mult / (1 + (self.level - 1) * 0.12)

    def draw(self, surface, selected=False):
        x, y = int(self.pos.x), int(self.pos.y)
        pygame.draw.ellipse(surface, (10, 13, 20), (x - 24, y + 10, 48, 13))
        pygame.draw.polygon(surface, (71, 70, 78), [(x - 28, y + 10), (x - 20, y - 7), (x, y - 14), (x + 21, y - 6), (x + 28, y + 10), (x, y + 17)])
        pygame.draw.polygon(surface, (114, 116, 124), [(x - 20, y + 6), (x - 13, y - 9), (x, y - 14), (x + 14, y - 8), (x + 20, y + 7), (x, y + 12)])
        if selected:
            pygame.draw.circle(surface, (238, 194, 72), (x, y), 34, 3)
            pygame.draw.circle(surface, (255, 236, 150), (x, y), 38, 1)
        if self.attack_flash:
            pygame.draw.circle(surface, (255, 255, 220), (x, y), 20)
        else:
            pygame.draw.circle(surface, (35, 37, 48), (x, y), 18)
        draw_defender_icon(surface, self.key, (x, y - 7), 38, self.data["color"])
        if self.stomp_warning > 0:
            pulse = 33 + int(4 * math.sin(self.stomp_warning * 18))
            pygame.draw.ellipse(surface, (255, 132, 65), (x - pulse, y - 13, pulse * 2, 25), 2)
            pygame.draw.line(surface, (255, 180, 93), (x - 8, y - 37), (x + 8, y - 37), 3)
        if self.jinxed > 0:
            pygame.draw.circle(surface, (194, 126, 255), (x, y - 31), 8, 2)
            pygame.draw.line(surface, (218, 177, 255), (x - 5, y - 31), (x + 5, y - 31), 2)
        if self.stunned > 0:
            pygame.draw.circle(surface, (255, 225, 125), (x, y - 35), 10, 2)
            pygame.draw.line(surface, (255, 240, 178), (x - 5, y - 35), (x + 5, y - 35), 2)
        if self.level > 1:
            pygame.draw.circle(surface, (238, 194, 72), (int(self.pos.x + 14), int(self.pos.y - 14)), 6)
