import pygame
import sys
import math
from .settings import WIDTH, HEIGHT, FPS
from .save import SaveData
from .audio import Audio
from .scenes import Lobby, LevelSelect, Shop, Settings, HowToPlay
from .battle import Battle
from .ui import Button, draw_panel, draw_text
from .settings import COLORS


def draw_star(surface, center, outer_radius, inner_radius, color):
    points = []
    for index in range(10):
        angle = -math.pi / 2 + index * math.pi / 5
        radius = outer_radius if index % 2 == 0 else inner_radius
        points.append((int(center[0] + math.cos(angle) * radius),
                       int(center[1] + math.sin(angle) * radius)))
    pygame.draw.polygon(surface, color, points)
    pygame.draw.polygon(surface, (255, 239, 177), points, 2)


class App:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Bantay-Baryo: Nightfall Defense")
        flags = pygame.SCALED | pygame.RESIZABLE
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT), flags)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 58)
        self.small = pygame.font.Font(None, 28)
        self.save = SaveData()
        self.audio = Audio(self.save)
        self.fullscreen = self.save.data["fullscreen"]
        self.scene = "lobby"
        self.battle = None
        self.lobby = Lobby(self)
        self.levels = LevelSelect(self)
        self.shop = Shop(self)
        self.settings = Settings(self)
        self.how = HowToPlay(self)

    def active_scene(self):
        return {
            "lobby": self.lobby,
            "levels": self.levels,
            "shop": self.shop,
            "settings": self.settings,
            "how": self.how,
        }.get(self.scene)

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        pygame.display.toggle_fullscreen()
        self.save.data["fullscreen"] = self.fullscreen
        self.save.save()

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
            self.toggle_fullscreen()
        if self.scene == "battle" and self.battle:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.battle.paused:
                action_rects = [
                    ("resume", pygame.Rect(530, 280, 220, 50)),
                    ("restart", pygame.Rect(530, 345, 220, 50)),
                    ("levels", pygame.Rect(530, 410, 220, 50)),
                    ("lobby", pygame.Rect(530, 475, 220, 50)),
                ]
                for action, rect in action_rects:
                    if rect.collidepoint(event.pos):
                        if action == "resume":
                            self.battle.paused = False
                        elif action == "restart":
                            level = self.battle.level
                            self.battle = Battle(self, level)
                        elif action == "levels":
                            self.scene = "levels"
                            self.battle.paused = False
                        elif action == "lobby":
                            self.scene = "lobby"
                            self.battle.paused = False
                return
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.battle.finished:
                self.handle_result_click(event.pos)
                return
            self.battle.handle_event(event)
        else:
            scene = self.active_scene()
            if scene:
                scene.handle_event(event)

    def handle_result_click(self, pos):
        if pygame.Rect(280, 535, 160, 48).collidepoint(pos):
            level = self.battle.level
            self.battle = Battle(self, level)
        elif pygame.Rect(460, 535, 160, 48).collidepoint(pos):
            level = self.battle.level
            if level < 30:
                self.battle = Battle(self, level + 1)
            else:
                self.scene = "levels"
        elif pygame.Rect(640, 535, 160, 48).collidepoint(pos):
            self.scene = "levels"
        elif pygame.Rect(820, 535, 160, 48).collidepoint(pos):
            self.scene = "lobby"

    def draw_result(self, surface):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((8, 10, 20, 200))
        surface.blit(overlay, (0, 0))
        victory = self.battle.finished == "victory"
        draw_panel(surface, pygame.Rect(260, 140, 760, 470), (32, 34, 52))
        draw_text(surface, "VICTORY" if victory else "DEFEAT", (640, 190), self.font, COLORS["gold"] if victory else (220,100,100), True)
        stars = int(self.save.data["stars"].get(str(self.battle.level), 0)) if victory else 0
        for i in range(3):
            center = (600 + i * 40, 245)
            color = COLORS["gold"] if i < stars else (70, 72, 82)
            draw_star(surface, center, 15, 7, color)
        draw_text(surface, f"Level {self.battle.level}", (640, 285), self.small, COLORS["cream"], True)
        draw_text(surface, f"Shrine Health: {self.battle.health}/20", (640, 325), self.small, COLORS["cream"], True)
        pygame.draw.line(surface, (82, 83, 101), (330, 355), (950, 355), 1)
        draw_text(surface, f"Enemies defeated: {self.battle.kills}", (640, 385), self.small, COLORS["cream"], True)
        draw_text(surface, f"Ginto earned: +{self.battle.ginto_earned}", (640, 420), self.small, COLORS["cream"], True)
        reward = f"Barya reward: +{self.battle.barya_earned}" if victory else "Barya reward: +0"
        draw_text(surface, reward, (640, 455), self.small, COLORS["gold"], True)

        buttons = [
            Button((280,535,160,48), "Retry"),
            Button((460,535,160,48), "Next Level" if victory and self.battle.level < 30 else "Levels"),
            Button((640,535,160,48), "Levels"),
            Button((820,535,160,48), "Lobby"),
        ]
        for button in buttons:
            button.draw(surface, self.small)

    def run(self):
        running = True
        while running:
            dt = min(0.05, self.clock.tick(FPS) / 1000.0)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                else:
                    self.handle_event(event)

            if self.scene == "battle" and self.battle:
                self.battle.update(dt)
            else:
                scene = self.active_scene()
                if scene:
                    scene.update(dt)

            if self.scene == "battle" and self.battle:
                self.battle.draw(self.screen)
                if self.battle.finished:
                    self.draw_result(self.screen)
            else:
                scene = self.active_scene()
                if scene:
                    scene.draw(self.screen)

            pygame.display.flip()
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    App().run()
