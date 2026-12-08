import pygame
import random


class Particle:
    def __init__(self, pos, color):
        self.pos = pygame.Vector2(pos)
        self.previous = self.pos.copy()
        angle = random.uniform(0, 6.283)
        speed = random.uniform(25, 90)
        self.vel = pygame.Vector2(speed, 0).rotate_rad(angle)
        self.life = random.uniform(0.25, 0.7)
        self.max_life = self.life
        self.color = color

    def update(self, dt):
        self.previous = self.pos.copy()
        self.life -= dt
        self.pos += self.vel * dt
        self.vel.y += 45 * dt
        self.vel *= 0.96

    def draw(self, surface):
        if self.life > 0:
            fade = max(0.35, self.life / self.max_life)
            color = tuple(int(channel * fade) for channel in self.color)
            start = (int(self.previous.x), int(self.previous.y))
            end = (int(self.pos.x), int(self.pos.y))
            pygame.draw.line(surface, color, start, end, 2)
            pygame.draw.circle(surface, color, end, max(1, int(3 * fade)))


class Effects:
    def __init__(self):
        self.particles = []
        self.trails = []
        self.rings = []
        self.shake = 0

    def burst(self, pos, color, count=12):
        for _ in range(count):
            self.particles.append(Particle(pos, color))

    def beam(self, start, end, color, duration=0.2, style="arrow"):
        self.trails.append({
            "start": pygame.Vector2(start),
            "end": pygame.Vector2(end),
            "color": color,
            "duration": duration,
            "life": duration,
            "style": style,
        })

    def ring(self, pos, color, radius, duration=0.38, style="pulse"):
        self.rings.append({
            "pos": pygame.Vector2(pos),
            "color": color,
            "radius": radius,
            "duration": duration,
            "life": duration,
            "style": style,
        })

    def update(self, dt):
        for particle in self.particles:
            particle.update(dt)
        self.particles = [p for p in self.particles if p.life > 0]
        for effect in self.trails + self.rings:
            effect["life"] -= dt
        self.trails = [effect for effect in self.trails if effect["life"] > 0]
        self.rings = [effect for effect in self.rings if effect["life"] > 0]
        self.shake = max(0, self.shake - dt)

    def draw(self, surface):
        for particle in self.particles:
            particle.draw(surface)
        for effect in self.rings:
            progress = 1 - effect["life"] / effect["duration"]
            radius = max(2, int(effect["radius"] * progress))
            fade = max(0.35, 1 - progress * 0.65)
            color = tuple(int(channel * fade) for channel in effect["color"])
            center = (int(effect["pos"].x), int(effect["pos"].y))
            width = max(2, int(7 * (1 - progress)))
            pygame.draw.circle(surface, color, center, radius, width)
            if effect["style"] == "impact":
                inner = tuple(int(channel * fade * 0.55) for channel in effect["color"])
                pygame.draw.circle(surface, inner, center, max(2, radius // 3))
                for angle in range(0, 360, 45):
                    direction = pygame.Vector2(1, 0).rotate(angle)
                    start = pygame.Vector2(center) + direction * radius * 0.55
                    end = pygame.Vector2(center) + direction * radius * 1.15
                    pygame.draw.line(surface, color, start, end, 3)
        for effect in self.trails:
            progress = effect["life"] / effect["duration"]
            fade = max(0.35, progress)
            start = effect["start"]
            end = effect["end"]
            color = tuple(int(channel * fade) for channel in effect["color"])
            if effect["style"] == "lightning":
                delta = end - start
                normal = pygame.Vector2(-delta.y, delta.x)
                if normal.length_squared():
                    normal = normal.normalize()
                points = [start]
                for i in range(1, 5):
                    point = start.lerp(end, i / 5)
                    point += normal * (5 if i % 2 else -5)
                    points.append(point)
                points.append(end)
                pygame.draw.lines(surface, tuple(int(channel * 0.65) for channel in color), False, points, 8)
                pygame.draw.lines(surface, (255, 255, 235), False, points, 3)
            elif effect["style"] in ("orb", "shell"):
                travel = 1 - progress
                point = start.lerp(end, travel)
                pygame.draw.line(surface, tuple(int(channel * 0.45) for channel in color), start, point, 4)
                radius = 9 if effect["style"] == "orb" else 7
                pygame.draw.circle(surface, color, (int(point.x), int(point.y)), radius)
                pygame.draw.circle(surface, (255, 248, 219), (int(point.x), int(point.y)), max(2, radius // 2))
                if effect["style"] == "shell":
                    pygame.draw.circle(surface, (255, 104, 45), (int(point.x), int(point.y)), radius + 3, 2)
            else:
                pygame.draw.line(surface, tuple(int(channel * 0.65) for channel in color), start, end, 8)
                pygame.draw.line(surface, (255, 244, 208), start, end, 3)
                direction = end - start
                if direction.length_squared():
                    direction = direction.normalize()
                    base = end - direction * 11
                    side = pygame.Vector2(-direction.y, direction.x) * 5
                    pygame.draw.polygon(surface, (255, 235, 174), (end, base + side, base - side))
