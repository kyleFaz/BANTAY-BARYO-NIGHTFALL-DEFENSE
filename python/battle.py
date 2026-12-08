import pygame
import math
import random
from .settings import WIDTH, HEIGHT, COLORS, DEFENDERS, SHRINE_POS, WORLDS
from .maps import make_road, point_on_road
from .scenery import draw_scenery
from .entities import Enemy, Defender
from .bosses import BOSS_SKILLS, boss_title_for_level, final_boss_for_level
from .waves import generate_wave
from .fx import Effects
from .ui import Button, draw_panel, draw_text
from .sprites import draw_defender_icon, draw_topdown_shrine


SKIP_DAMAGE_IDLE_SECONDS = 3


def _draw_road(surface, road, level):
    points = [(int(x), int(y)) for x, y in road]
    if len(points) < 2:
        return
    for color, width in (
        ((74, 57, 46), 48),
        ((125, 92, 58), 44),
        ((155, 119, 79), 38),
        ((198, 163, 119), 2),
    ):
        pygame.draw.lines(surface, color, False, points, width)
        if width >= 30:
            radius = width // 2
            spacing = max(1, width // 4)
            for start, end in zip(points, points[1:]):
                dx, dy = end[0] - start[0], end[1] - start[1]
                distance = math.hypot(dx, dy)
                steps = max(1, math.ceil(distance / spacing))
                for step in range(steps + 1):
                    fraction = step / steps
                    center = (round(start[0] + dx * fraction),
                              round(start[1] + dy * fraction))
                    pygame.draw.circle(surface, color, center, radius)

    rng = random.Random(level * 73)
    for _ in range(150):
        point = points[rng.randrange(len(points))]
        px = max(0, min(WIDTH - 1, point[0] + rng.randint(-18, 18)))
        py = max(0, min(609, point[1] + rng.randint(-18, 18)))
        color = rng.choice(((112, 82, 55), (174, 138, 96), (132, 102, 70)))
        pygame.draw.circle(surface, color, (px, py), rng.choice((1, 1, 2)))


class Battle:
    def __init__(self, app, level):
        self.app = app
        self.level = level
        self.world = WORLDS[(level - 1) // 5]
        self.road = make_road(level)
        self.road_surface = pygame.Surface((WIDTH, 610), pygame.SRCALPHA)
        _draw_road(self.road_surface, self.road, level)
        self.enemies = []
        self.defenders = []
        self.effects = Effects()
        self.wave = 0
        self.wave_count = 10
        self.ginto = 170 + 6 * level
        self.ginto_earned = 0
        self.kills = 0
        self.barya_earned = 0
        self.health = 20
        self.selected_key = None
        self.selected_defender = None
        self.spawn_queue = []
        self.spawn_timer = 0
        self.wave_banner = 0
        self.wave_banner_text = ""
        self.status = "READY"
        self.auto_timer = 0
        self.wave_elapsed = 0
        self.paused = False
        self.speed = 1
        self.finished = None
        self.time = 0
        self.shake = pygame.Vector2()
        self.boss_hint_shown = False
        self.kapre_stomp_timer = {}
        self.font = app.font
        self.small = app.small
        self.start_rect = pygame.Rect(1115, 13, 145, 36)
        self.skip_rect = pygame.Rect(815, 13, 145, 36)
        self.speed_rect = pygame.Rect(975, 13, 65, 36)
        self.pause_rect = pygame.Rect(1045, 13, 60, 36)
        self.upgrade_rect = pygame.Rect(10, 578, 190, 28)
        self.sell_rect = pygame.Rect(210, 578, 120, 28)

    def start_wave(self):
        if self.wave >= self.wave_count or self.finished or self.paused:
            return
        if self.spawn_queue or self.enemies:
            return
        self.wave += 1
        self.status = f"WAVE {self.wave}/{self.wave_count}"
        self.spawn_queue = generate_wave(self.level, self.wave)
        self.spawn_timer = 0
        self.wave_elapsed = 0
        self.wave_banner = 2.4
        self.wave_banner_text = (
            "KAPRE WARLORD APPROACHES" if self.wave == 5
            else f"{boss_title_for_level(final_boss_for_level(self.level), self.level).upper()} APPROACHES"
            if self.wave == 10
            else f"WAVE {self.wave}"
        )
        self.auto_timer = 0

    def valid_placement(self, pos):
        x, y = pos
        if y < 55 or y > 610 or x < 20 or x > 1260:
            return False
        if point_on_road(pos, self.road, 56):
            return False
        if pygame.Vector2(pos).distance_to(SHRINE_POS) < 75:
            return False
        if any(d.pos.distance_to(pos) < 48 for d in self.defenders):
            return False
        return True

    def update_boss_skill(self, enemy, dt):
        if not enemy.boss or enemy.dead:
            return
        if enemy.special_warning > 0:
            enemy.special_warning = max(0, enemy.special_warning - dt)
            if enemy.special_warning == 0:
                target = enemy.special_target
                if target in self.defenders:
                    skill = BOSS_SKILLS[enemy.kind]
                    radius = skill["radius"]
                    affected = [defender for defender in self.defenders
                                if defender.pos.distance_to(target.pos) <= radius]
                    if skill["effect"] == "stun":
                        for defender in affected:
                            defender.stunned = max(defender.stunned, skill["duration"])
                            defender.stomp_warning = 0.8
                        color = skill["color"]
                        self.app.audio.tone(105, 0.22, 0.18)
                    else:
                        for defender in affected:
                            defender.jinxed = max(defender.jinxed, skill["duration"])
                        color = skill["color"]
                        self.app.audio.tone(205, 0.2, 0.16)
                    self.effects.ring(target.pos, color, radius, 0.65, "impact")
                    self.effects.burst(target.pos, color, 24)
                    self.effects.shake = 0.3
                enemy.special_target = None
                enemy.special_cooldown = 6.5 if enemy.kind == "kapre_chieftain" else 7.5
            return

        enemy.special_cooldown -= dt
        if enemy.special_cooldown > 0 or not self.defenders:
            return
        skill_range = 320 if enemy.kind == "kapre_chieftain" else 520
        targets = [defender for defender in self.defenders
                   if defender.pos.distance_to(enemy.pos) <= skill_range]
        if not targets:
            enemy.special_cooldown = 1.5
            return
        target = min(targets, key=lambda defender: defender.pos.distance_to(enemy.pos))
        enemy.special_target = target
        enemy.special_warning = 1.0 if enemy.kind == "kapre_chieftain" else 1.25
        color = BOSS_SKILLS[enemy.kind]["color"]
        self.effects.ring(target.pos, color, 55, enemy.special_warning, "pulse")

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self.paused = not self.paused
            elif event.key == pygame.K_F:
                self.speed = 2 if self.speed == 1 else 1
            elif event.key == pygame.K_n:
                self.start_wave()
            elif event.key == pygame.K_ESCAPE:
                self.selected_key = None
                self.selected_defender = None
            elif pygame.K_1 <= event.key <= pygame.K_6:
                index = event.key - pygame.K_1
                key = list(DEFENDERS)[index]
                if key in self.app.save.data["owned"]:
                    self.selected_key = key
                    self.selected_defender = None
            elif event.key == pygame.K_u and self.selected_defender:
                self.upgrade_selected()
            elif event.key == pygame.K_s and self.selected_defender:
                self.sell_selected()

        if event.type != pygame.MOUSEBUTTONDOWN:
            return
        pos = event.pos
        if self.paused:
            return
        if event.button == 3:
            self.selected_key = None
            self.selected_defender = None
            return
        if event.button != 1:
            return
        if self.start_rect.collidepoint(pos):
            self.start_wave()
            return
        if self.skip_rect.collidepoint(pos):
            if self.can_skip_wave():
                self.skip_wave()
            return
        if self.speed_rect.collidepoint(pos):
            self.speed = 2 if self.speed == 1 else 1
            return
        if self.pause_rect.collidepoint(pos):
            self.paused = True
            return
        if self.selected_defender and self.upgrade_rect.collidepoint(pos):
            self.upgrade_selected()
            return
        if self.selected_defender and self.sell_rect.collidepoint(pos):
            self.sell_selected()
            return
        if pygame.Rect(0, 610, WIDTH, 110).collidepoint(pos):
            for i, key in enumerate(list(DEFENDERS)):
                rect = pygame.Rect(20 + i * 206, 620, 196, 82)
                if rect.collidepoint(pos):
                    if key in self.app.save.data["owned"] and self.ginto >= DEFENDERS[key]["cost"]:
                        self.selected_key = key
                        self.selected_defender = None
            return

        clicked = next((d for d in self.defenders if d.pos.distance_to(pos) < 28), None)
        if clicked:
            self.selected_defender = clicked
            self.selected_key = None
            return
        if self.selected_key:
            cost = DEFENDERS[self.selected_key]["cost"]
            if cost <= self.ginto and self.valid_placement(pos):
                defender = Defender(self.selected_key, pos)
                self.defenders.append(defender)
                self.ginto -= cost
                self.effects.burst(pos, DEFENDERS[self.selected_key]["color"], 12)
                self.app.audio.tone(420, 0.08, 0.10)
                return
        self.selected_defender = None

    def upgrade_selected(self):
        defender = self.selected_defender
        if defender is None or defender.level >= 3:
            return False
        cost = defender.upgrade_cost()
        if self.ginto < cost:
            return False
        self.ginto -= cost
        defender.upgrade()
        defender.total_spent += cost
        self.effects.ring(defender.pos, DEFENDERS[defender.key]["color"], 54, 0.45, "impact")
        self.effects.burst(defender.pos, (255, 220, 110), 18)
        self.app.audio.tone(520, 0.08, 0.10)
        return True

    def sell_selected(self):
        defender = self.selected_defender
        if defender is None:
            return False
        refund = int(defender.total_spent * 0.6)
        self.ginto += refund
        self.effects.ring(defender.pos, (238, 194, 72), 40, 0.3, "impact")
        self.defenders.remove(defender)
        self.selected_defender = None
        return True

    def can_skip_wave(self):
        active = [enemy for enemy in self.enemies if not enemy.dead]
        if (self.wave == 0 or self.wave >= self.wave_count or self.finished
                or self.paused or (not active and not self.spawn_queue)):
            return False
        return bool(active) and all(
            enemy.damage_idle >= SKIP_DAMAGE_IDLE_SECONDS for enemy in active
        )

    def skip_wave(self, force=False):
        if not force and not self.can_skip_wave():
            return False
        if force and self.wave >= self.wave_count:
            self.status = "WAVE SKIPPED"
            self.wave_elapsed = 60
            return True

        # Skipping starts the next wave but leaves every enemy already on the
        # battlefield alive. Unreleased enemies in the old wave are discarded,
        # since they have not entered the battle yet.
        self.spawn_queue.clear()
        self.auto_timer = 0
        self.effects.shake = 0.25
        self.effects.ring(SHRINE_POS, COLORS["gold"], 85, 0.55, "impact")

        if self.wave < self.wave_count:
            self.wave += 1
            self.status = f"WAVE {self.wave}/{self.wave_count}"
            self.spawn_queue = generate_wave(self.level, self.wave)
            self.spawn_timer = 0
            self.wave_elapsed = 0
            self.wave_banner = 2.4
            self.wave_banner_text = (
                "KAPRE WARLORD APPROACHES" if self.wave == 5
                else f"{boss_title_for_level(final_boss_for_level(self.level), self.level).upper()} APPROACHES"
                if self.wave == 10
                else f"WAVE {self.wave}"
            )
        else:
            self.status = "WAVE SKIPPED"
            self.wave_elapsed = 60
        return True

    def update(self, dt):
        if self.paused or self.finished:
            return
        dt *= self.speed
        self.time += dt
        self.effects.update(dt)
        self.wave_banner = max(0, self.wave_banner - dt)

        if self.wave > 0 and (self.spawn_queue or self.enemies):
            self.wave_elapsed += dt
            if self.wave_elapsed >= 60:
                self.skip_wave(force=True)
                if self.finished:
                    return

        if self.spawn_queue:
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                kind = self.spawn_queue.pop(0)
                self.enemies.append(Enemy(kind, self.level, self.road, self.wave))
                self.spawn_timer = 0.42
        else:
            if self.wave > 0 and not self.enemies:
                if self.wave >= self.wave_count:
                    self.finish_victory()
                else:
                    self.status = "NEXT WAVE"
                    self.auto_timer += dt
                    if self.auto_timer >= 3:
                        self.start_wave()

        for enemy in self.enemies:
            enemy.update(dt, self.enemies)
            self.update_boss_skill(enemy, dt)
            if enemy.kind == "kapre" and not enemy.dead:
                key = id(enemy)
                self.kapre_stomp_timer[key] = self.kapre_stomp_timer.get(key, 0) - dt
                if self.kapre_stomp_timer[key] <= 0:
                    self.kapre_stomp_timer[key] = 5.0
                    nearby = [d for d in self.defenders if d.pos.distance_to(enemy.pos) < 150]
                    for defender in nearby:
                        defender.stomp_warning = 1.0
                        defender.jinxed = 2.0

            if enemy.kind == "duwende" and not enemy.dead:
                for defender in self.defenders:
                    if defender.pos.distance_to(enemy.pos) < 110:
                        defender.jinxed = max(defender.jinxed, 0.15)

            if enemy.dead:
                if enemy.hp <= 0:
                    self.ginto += enemy.reward
                    self.ginto_earned += enemy.reward
                    self.kills += 1
                    self.effects.burst(enemy.pos, enemy.color, 14)
                    self.app.audio.hit()
                else:
                    self.health -= enemy.leak
                    self.effects.shake = 0.25
                    if self.health <= 0:
                        self.health = 0
                        self.finished = "defeat"

        if any(e.boss and e.summoned for e in self.enemies):
            for e in self.enemies:
                if e.boss and e.summoned:
                    if not hasattr(e, "summon_done") or not e.summon_done:
                        e.summon_done = True
                        for _ in range(4):
                            self.enemies.append(Enemy("tiyanak", self.level, self.road, self.wave))

        self.enemies = [e for e in self.enemies if not e.dead]
        for defender in self.defenders:
            defender.update(dt, self.enemies, self.effects, self.app.audio)

    def finish_victory(self):
        if self.finished:
            return
        self.finished = "victory"
        ratio = self.health / 20
        stars = 3 if ratio >= 0.9 else 2 if ratio >= 0.5 else 1
        old = int(self.app.save.data["stars"].get(str(self.level), 0))
        bonus = 100
        self.app.save.data["barya"] += bonus
        self.barya_earned = bonus
        self.app.save.data["stars"][str(self.level)] = max(old, stars)
        self.app.save.data["unlocked"] = max(self.app.save.data["unlocked"], min(30, self.level + 1))
        self.app.save.save()

    def draw(self, surface):
        draw_scenery(surface, self.world, self.level, self.time, top_down=True, road=self.road)
        shake = (random.randint(-3, 3), random.randint(-3, 3)) if self.effects.shake > 0 else (0, 0)
        battle_surface = pygame.Surface((WIDTH, 610), pygame.SRCALPHA)
        battle_surface.blit(self.road_surface, (0, 0))

        draw_topdown_shrine(battle_surface, SHRINE_POS, self.time)

        for defender in self.defenders:
            defender.draw(battle_surface, defender is self.selected_defender)
        for enemy in self.enemies:
            enemy.draw(battle_surface, self.time)
        self.effects.draw(battle_surface)

        surface.blit(battle_surface, shake)
        self.draw_hud(surface)
        self.draw_defender_box(surface)

        mouse = pygame.mouse.get_pos()
        if self.selected_key and not pygame.Rect(0, 610, WIDTH, 110).collidepoint(mouse):
            valid = self.valid_placement(mouse)
            color = COLORS["green"] if valid else COLORS["red"]
            range_data = DEFENDERS[self.selected_key]
            pygame.draw.circle(surface, (*color, 50), mouse, int(range_data["range"] * (1 + 0.12 * 0)), 2)
            draw_defender_icon(surface, self.selected_key, mouse, 34, range_data["color"] if valid else COLORS["gray"])

        if self.selected_defender:
            d = self.selected_defender
            pygame.draw.circle(surface, (238, 194, 72), (int(d.pos.x), int(d.pos.y)), int(d.data["range"] * (1 + (d.level - 1) * 0.12)), 2)
            draw_panel(surface, pygame.Rect(5, 552, 330, 56), (32, 34, 48))
            draw_text(surface, f"{d.data['name']}  Lv {d.level}/3", (14, 555), self.small)
            if d.level < 3:
                upgrade_color = COLORS["gold"] if self.ginto >= d.upgrade_cost() else COLORS["gray"]
                pygame.draw.rect(surface, (57, 62, 70), self.upgrade_rect, border_radius=6)
                pygame.draw.rect(surface, upgrade_color, self.upgrade_rect, 1, border_radius=6)
                draw_text(surface, f"U  UPGRADE  {d.upgrade_cost()} G", self.upgrade_rect.center,
                          self.small, upgrade_color, True)
            else:
                draw_text(surface, "MAX LEVEL", self.upgrade_rect.center, self.small, COLORS["gold"], True)
            refund = int(d.total_spent * 0.6)
            pygame.draw.rect(surface, (48, 69, 59), self.sell_rect, border_radius=6)
            pygame.draw.rect(surface, COLORS["green"], self.sell_rect, 1, border_radius=6)
            draw_text(surface, f"S  SELL +{refund}", self.sell_rect.center, self.small, COLORS["green"], True)

        if self.wave_banner > 0:
            alpha = min(255, int(self.wave_banner * 255))
            text = self.small.render(self.wave_banner_text, True, (244, 228, 177))
            banner_width = max(420, text.get_width() + 36)
            banner = pygame.Surface((banner_width, 60), pygame.SRCALPHA)
            pygame.draw.rect(banner, (20, 22, 38, alpha), banner.get_rect(), border_radius=10)
            pygame.draw.rect(banner, (238, 194, 72, alpha), banner.get_rect(), 2, border_radius=10)
            banner.blit(text, text.get_rect(center=banner.get_rect().center))
            surface.blit(banner, ((WIDTH - banner_width) // 2, 120))

        if self.paused:
            self.draw_pause(surface)

    def draw_hud(self, surface):
        draw_panel(surface, pygame.Rect(10, 8, 1260, 46), (25, 27, 43))
        draw_text(surface, f"WAVE {self.wave}/{self.wave_count}", (25, 21), self.small)
        draw_text(surface, f"Ginto: {self.ginto}", (220, 21), self.small, COLORS["gold"])
        draw_text(surface, f"Shrine: {self.health}/20", (390, 21), self.small)
        pygame.draw.rect(surface, (70, 40, 42), (510, 22, 180, 12), border_radius=6)
        pygame.draw.rect(surface, (106, 194, 125), (510, 22, int(180 * self.health / 20), 12), border_radius=6)
        active_wave = self.wave > 0 and (self.spawn_queue or self.enemies)
        status = self.status
        if active_wave:
            seconds_left = max(0, 60 - int(self.wave_elapsed))
            status = f"{seconds_left:02d}s LEFT"
        elif self.wave > 0 and not self.spawn_queue and not self.enemies:
            status = f"NEXT WAVE {max(0, math.ceil(3 - self.auto_timer))}s"
        draw_text(surface, status, (700, 21), self.small)
        boss = next((enemy for enemy in self.enemies if enemy.boss and not enemy.dead), None)
        if boss:
            draw_text(surface, boss.boss_title.upper(), (640, 67), self.small, (255, 190, 130), True)
            pygame.draw.rect(surface, (35, 24, 30), (470, 82, 340, 11), border_radius=5)
            pygame.draw.rect(surface, (198, 69, 84), (470, 82, int(340 * max(0, boss.hp / boss.max_hp)), 11), border_radius=5)
        pygame.draw.rect(surface, (48, 51, 72), self.speed_rect, border_radius=8)
        draw_text(surface, f"{self.speed}x", self.speed_rect.center, self.small, (255,255,255), True)
        pygame.draw.rect(surface, (48, 51, 72), self.pause_rect, border_radius=8)
        draw_text(surface, "II", self.pause_rect.center, self.small, (255,255,255), True)
        if self.can_skip_wave():
            pygame.draw.rect(surface, (100, 79, 45), self.skip_rect, border_radius=8)
            pygame.draw.rect(surface, COLORS["gold"], self.skip_rect, 2, border_radius=8)
            draw_text(surface, "SKIP WAVE", self.skip_rect.center, self.small,
                      COLORS["cream"], True)
        pygame.draw.rect(surface, (50, 52, 68), self.start_rect, border_radius=8)
        pygame.draw.rect(surface, COLORS["gold"], self.start_rect, 2, border_radius=8)
        start_label = "START WAVE" if self.wave == 0 else "NEXT WAVE" if not active_wave else "WAVE ACTIVE"
        start_color = COLORS["cream"] if not active_wave else (150, 150, 155)
        draw_text(surface, start_label, self.start_rect.center, self.small, start_color, True)

    def draw_defender_box(self, surface):
        box = pygame.Rect(10, 610, 1260, 100)
        draw_panel(surface, box, (238, 232, 210), (238, 194, 72))
        keys = list(DEFENDERS)
        for i, key in enumerate(keys):
            rect = pygame.Rect(20 + i * 206, 620, 196, 82)
            owned = key in self.app.save.data["owned"]
            affordable = owned and self.ginto >= DEFENDERS[key]["cost"]
            color = (232, 232, 220) if affordable else (128, 130, 137) if owned else (58, 60, 72)
            pygame.draw.rect(surface, color, rect, border_radius=8)
            pygame.draw.rect(surface, (238, 194, 72) if owned and affordable else (90, 92, 100), rect, 2, border_radius=8)
            if owned:
                icon_color = DEFENDERS[key]["color"] if affordable else (155, 155, 155)
                draw_defender_icon(surface, key, (rect.x + 38, rect.y + 34), 42, icon_color)
                name_color = (32, 34, 44) if affordable else (105, 105, 105)
                draw_text(surface, DEFENDERS[key]["name"], (rect.x + 70, rect.y + 14), self.small, name_color)
                draw_text(surface, f"{DEFENDERS[key]['cost']} Ginto", (rect.x + 70, rect.y + 43), self.small, COLORS["gold"] if affordable else (105,105,105))
                draw_text(surface, str(i + 1), (rect.right - 16, rect.y + 8), self.small, name_color, True)
            else:
                pygame.draw.rect(surface, (28, 29, 38), (rect.x + 25, rect.y + 25, 26, 22), border_radius=4)
                pygame.draw.arc(surface, (170, 170, 170), (rect.x + 28, rect.y + 13, 20, 22), 0, 3.14, 3)
                draw_text(surface, "LOCKED", (rect.x + 74, rect.y + 18), self.small, (175,175,175))
                draw_text(surface, "Buy in Shop", (rect.x + 74, rect.y + 43), self.small, (175,175,175))

    def draw_pause(self, surface):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 11, 22, 180))
        surface.blit(overlay, (0, 0))
        draw_panel(surface, pygame.Rect(470, 180, 340, 360), (32, 34, 52))
        draw_text(surface, "PAUSED", (640, 220), self.font, COLORS["gold"], True)
        buttons = [
            Button((530, 280, 220, 50), "Resume"),
            Button((530, 345, 220, 50), "Restart"),
            Button((530, 410, 220, 50), "Level Select"),
            Button((530, 475, 220, 50), "Lobby"),
        ]
        for button in buttons:
            button.draw(surface, self.small)

