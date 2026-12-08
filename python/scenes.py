import pygame
import math
import random
from .settings import WIDTH, HEIGHT, COLORS, DEFENDERS, WORLDS
from .ui import Button, draw_panel, draw_text
from .scenery import draw_scenery
from .maps import make_road
from .sprites import draw_defender_icon, draw_parol
from .battle import Battle


def _make_level_road_preview(road, colors):
    preview = pygame.Surface((180, 95), pygame.SRCALPHA)
    points = []
    for x, y in road:
        point = (round(10 + (x + 40) * 160 / 1220),
                 round(31 + (y - 105) * 39 / 470))
        if not points or point != points[-1]:
            points.append(point)
    for color, width in ((colors[0], 8), (colors[1], 5), (colors[2], 1)):
        pygame.draw.lines(preview, color, False, points, width)
        if width > 1:
            for point in points:
                pygame.draw.circle(preview, color, point, width // 2)
    return preview


class Lobby:
    def __init__(self, app):
        self.app = app
        self.time = 0
        self.buttons = [
            Button((70, 350, 230, 52), "Play", "levels"),
            Button((70, 412, 230, 52), "Defender Shop", "shop"),
            Button((70, 474, 230, 52), "How to Play", "how"),
            Button((70, 536, 230, 52), "Settings", "settings"),
            Button((70, 598, 230, 52), "Quit", "quit"),
        ]

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for button in self.buttons:
                if button.hit(event.pos):
                    if button.action == "quit":
                        pygame.event.post(pygame.event.Event(pygame.QUIT))
                    else:
                        self.app.scene = button.action

    def update(self, dt):
        self.time += dt

    def draw(self, surface):
        draw_scenery(surface, WORLDS[0], 1, self.time)
        from sprites import draw_hut, draw_tree
        for x in (380, 560, 920, 1120):
            draw_hut(surface, x, 610, 1.2)
        for x in (330, 720, 1050):
            draw_tree(surface, (x, 650), 1.0)

        cable = []
        for step in range(31):
            t = step / 30
            x = int(345 + t * 880)
            y = int(174 + 31 * math.sin(math.pi * t))
            cable.append((x, y))
        pygame.draw.lines(surface, (53, 48, 47), False, cable, 4)
        pygame.draw.lines(surface, (129, 98, 68), False, cable, 1)
        parol_colors = ((255, 196, 75), (255, 116, 98), (127, 218, 198), (187, 145, 255))
        for i in range(8):
            t = (i + 0.5) / 8
            x = int(345 + t * 880)
            anchor_y = 174 + 31 * math.sin(math.pi * t)
            swing = int(4 * math.sin(self.time * 2.2 + i * 0.8))
            y = int(anchor_y + swing)
            pygame.draw.circle(surface, (231, 183, 92), (x, int(anchor_y)), 3)
            draw_parol(surface, (x, y + 12), 15, parol_colors[i % len(parol_colors)],
                       rotation=int(5 * math.sin(self.time * 1.8 + i)))

        title_y = 70 + int(5 * math.sin(self.time * 1.8))
        title = self.app.font.render("BANTAY-BARYO", True, COLORS["gold"])
        surface.blit(title, title.get_rect(center=(640, title_y)))
        subtitle = self.app.small.render("NIGHTFALL DEFENSE", True, COLORS["cream"])
        surface.blit(subtitle, subtitle.get_rect(center=(640, title_y + 45)))

        draw_panel(surface, pygame.Rect(70, 290, 230, 48), (38, 40, 58))
        draw_text(surface, f"Barya  {self.app.save.data['barya']}", (95, 305), self.app.small, COLORS["gold"])
        for button in self.buttons:
            button.draw(surface, self.app.small, button.rect.collidepoint(pygame.mouse.get_pos()))


class LevelSelect:
    def __init__(self, app):
        self.app = app
        self.time = 0
        self.back = Button((20, 665, 150, 42), "Lobby", "lobby")
        self.world_font = pygame.font.Font(None, 18)
        self.world_colors = (
            ((31, 51, 42), (108, 158, 95)),
            ((52, 59, 39), (185, 176, 88)),
            ((29, 52, 43), (91, 159, 111)),
            ((38, 55, 55), (103, 163, 162)),
            ((61, 43, 35), (202, 111, 63)),
            ((31, 53, 47), (104, 170, 115)),
        )
        self.road_previews = []
        for level in range(1, 31):
            road = make_road(level)
            self.road_previews.append((
                _make_level_road_preview(road, ((54, 43, 35), (157, 113, 73), (224, 177, 115))),
                _make_level_road_preview(road, ((30, 32, 38), (76, 75, 76), (105, 103, 104))),
            ))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back.hit(event.pos):
                self.app.scene = "lobby"
            for i in range(30):
                col = i % 6
                row = i // 6
                rect = pygame.Rect(75 + col * 195, 80 + row * 115, 180, 95)
                if rect.collidepoint(event.pos):
                    level = i + 1
                    if level <= self.app.save.data["unlocked"]:
                        self.app.battle = Battle(self.app, level)
                        self.app.scene = "battle"

    def update(self, dt):
        self.time += dt

    def draw(self, surface):
        surface.fill((18, 21, 36))
        draw_text(surface, "Level Select", (640, 32), self.app.font, COLORS["gold"], True)
        for i in range(30):
            col = i % 6
            row = i // 6
            level = i + 1
            rect = pygame.Rect(75 + col * 195, 80 + row * 115, 180, 95)
            world_index = (level - 1) // 5
            unlocked = level <= self.app.save.data["unlocked"]
            world_name = WORLDS[world_index][0]
            background, accent = self.world_colors[world_index]
            muted_accent = tuple(int(channel * 0.58) for channel in accent)
            card_color = background if unlocked else tuple(max(22, int(channel * 0.68)) for channel in background)
            stars = int(self.app.save.data["stars"].get(str(level), 0))
            frontier = unlocked and level == self.app.save.data["unlocked"] and stars == 0
            border = COLORS["gold"] if stars or frontier else accent if unlocked else muted_accent

            pygame.draw.rect(surface, (8, 10, 18), rect.move(0, 3), border_radius=10)
            pygame.draw.rect(surface, card_color, rect, border_radius=10)
            surface.blit(self.road_previews[level - 1][0 if unlocked else 1], rect.topleft)
            pygame.draw.rect(surface, border, rect, 2 if unlocked else 1, border_radius=10)
            pygame.draw.rect(surface, accent if unlocked else muted_accent,
                             pygame.Rect(rect.x + 3, rect.y + 3, rect.width - 6, 3),
                             border_radius=2)

            draw_text(surface, f"{level}", (rect.x + 15, rect.y + 7),
                      self.app.small, COLORS["cream"] if unlocked else (160, 161, 168))
            label_color = accent if unlocked else (139, 142, 151)
            world_label = self.world_font.render(f"W{world_index + 1} {world_name}", True, label_color)
            surface.blit(world_label, (rect.x + 10, rect.bottom - 20))
            if unlocked:
                for star in range(3):
                    color_star = COLORS["gold"] if star < stars else (81, 83, 91)
                    pygame.draw.circle(surface, color_star,
                                       (rect.right - 38 + star * 11, rect.y + 15), 4)
                if frontier:
                    badge = pygame.Rect(rect.right - 58, rect.y + 30, 48, 20)
                    pygame.draw.rect(surface, (23, 28, 35), badge, border_radius=7)
                    draw_text(surface, "NEXT", badge.center, self.world_font, COLORS["gold"], True)
                elif level in (10, 20, 30):
                    draw_text(surface, "BOSS", (rect.centerx, rect.y + 51),
                              self.world_font, (255, 142, 116), True)
            else:
                badge = pygame.Rect(rect.centerx - 37, rect.y + 39, 74, 20)
                pygame.draw.rect(surface, (20, 22, 30), badge, border_radius=7)
                draw_text(surface, "LOCKED", badge.center, self.world_font, (154, 156, 165), True)
        self.back.draw(surface, self.app.small)


class Shop:
    def __init__(self, app):
        self.app = app
        self.back = Button((20, 665, 150, 42), "Back", "lobby")
        self.buy_buttons = []
        self.time = 0
        self.name_font = pygame.font.Font(None, 27)
        self.role_font = pygame.font.Font(None, 18)
        self.stat_font = pygame.font.Font(None, 19)
        self.button_font = pygame.font.Font(None, 24)
        self.coin_font = pygame.font.Font(None, 25)
        self.overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.overlay.fill((8, 10, 23, 105))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back.hit(event.pos):
                self.app.scene = "lobby"
            for key, rect in getattr(self, "buy_buttons", []):
                if rect.collidepoint(event.pos):
                    data = DEFENDERS[key]
                    owned = key in self.app.save.data["owned"]
                    if not owned and self.app.save.data["barya"] >= data["shop"]:
                        self.app.save.data["barya"] -= data["shop"]
                        self.app.save.data["owned"].append(key)
                        self.app.save.save()
                        self.app.audio.tone(650, 0.12, 0.12)

    def update(self, dt):
        self.time += dt

    def draw(self, surface):
        draw_scenery(surface, WORLDS[0], 1, self.time)
        surface.blit(self.overlay, (0, 0))

        title_rect = pygame.Rect(322, 14, 636, 88)
        draw_panel(surface, title_rect, (69, 42, 27), COLORS["gold"])
        pygame.draw.line(surface, (126, 78, 43), (title_rect.x + 24, 83),
                         (title_rect.right - 24, 83), 2)
        pygame.draw.rect(surface, (75, 79, 83), (368, 39, 38, 48), border_radius=4)
        pygame.draw.rect(surface, (173, 174, 166), (368, 39, 38, 48), 2, border_radius=4)
        for crenel_x in (370, 381, 392):
            pygame.draw.rect(surface, (173, 174, 166), (crenel_x, 33, 8, 12))
        pygame.draw.rect(surface, (42, 43, 48), (381, 64, 12, 23), border_radius=5)
        draw_text(surface, "Defender Shop", (650, 59), self.app.font,
                  (32, 19, 13), True)
        draw_text(surface, "Defender Shop", (647, 55), self.app.font,
                  COLORS["cream"], True)

        barya_rect = pygame.Rect(1017, 27, 235, 56)
        draw_panel(surface, barya_rect, (25, 31, 51), COLORS["gold"])
        pygame.draw.circle(surface, (255, 190, 36), (1050, 55), 20)
        pygame.draw.circle(surface, (255, 226, 98), (1050, 55), 15, 2)
        pygame.draw.circle(surface, (255, 238, 164), (1046, 50), 4)
        draw_text(surface, f"Barya: {self.app.save.data['barya']}",
                  (1078, 41), self.coin_font, COLORS["cream"])

        keys = list(DEFENDERS)
        self.buy_buttons = []
        for i, key in enumerate(keys):
            col, row = i % 3, i // 3
            rect = pygame.Rect(48 + col * 400, 122 + row * 264, 384, 248)
            data = DEFENDERS[key]
            accent = data["color"]
            card_fill = tuple(max(17, int(channel * 0.19)) for channel in accent)
            card_fill = tuple(min(35, channel + 8) for channel in card_fill)
            pygame.draw.rect(surface, (7, 9, 17), rect.move(0, 6), border_radius=16)
            pygame.draw.rect(surface, card_fill, rect, border_radius=16)
            pygame.draw.rect(surface, accent, rect, 3, border_radius=16)
            pygame.draw.rect(surface, tuple(min(255, channel + 42) for channel in accent),
                             rect.inflate(-10, -10), 1, border_radius=12)

            title = pygame.Rect(rect.x + 122, rect.y + 16, 244, 42)
            title_fill = tuple(int(channel * 0.62) for channel in accent)
            pygame.draw.rect(surface, title_fill, title, border_radius=9)
            pygame.draw.rect(surface, accent, title, 2, border_radius=9)
            draw_text(surface, data["name"], title.center, self.name_font,
                      COLORS["cream"], True)
            role = self.role_font.render(data["role"], True, (225, 225, 229))
            surface.blit(role, role.get_rect(center=(rect.centerx, rect.y + 76)))

            icon_center = (rect.x + 72, rect.y + 147)
            draw_defender_icon(surface, key, icon_center, 110, accent)

            stats = (
                ("Damage", data["damage"], 70),
                ("Range", data["range"], 155),
                ("Speed", 100 / data["cooldown"], 140),
            )
            for j, (label, value, maximum) in enumerate(stats):
                y = rect.y + 111 + j * 29
                icon_x, icon_y = rect.x + 133, y + 9
                if j == 0:
                    pygame.draw.line(surface, COLORS["cream"], (icon_x - 5, icon_y + 5),
                                     (icon_x + 5, icon_y - 5), 3)
                    pygame.draw.line(surface, COLORS["cream"], (icon_x - 5, icon_y - 5),
                                     (icon_x + 5, icon_y + 5), 3)
                elif j == 1:
                    pygame.draw.circle(surface, COLORS["cream"], (icon_x, icon_y), 7, 2)
                    pygame.draw.circle(surface, COLORS["cream"], (icon_x, icon_y), 2)
                else:
                    pygame.draw.circle(surface, COLORS["cream"], (icon_x, icon_y), 7, 2)
                    pygame.draw.line(surface, COLORS["cream"], (icon_x, icon_y),
                                     (icon_x, icon_y - 4), 2)
                    pygame.draw.line(surface, COLORS["cream"], (icon_x, icon_y),
                                     (icon_x + 4, icon_y + 2), 2)

                draw_text(surface, label, (rect.x + 146, y), self.stat_font,
                          (238, 238, 240))
                bar = pygame.Rect(rect.x + 215, y + 4, 137, 11)
                pygame.draw.rect(surface, (52, 53, 65), bar, border_radius=6)
                fill_width = int(bar.width * min(1, value / maximum))
                if fill_width:
                    pygame.draw.rect(surface, accent,
                                     pygame.Rect(bar.x, bar.y, fill_width, bar.height),
                                     border_radius=6)

            owned = key in self.app.save.data["owned"]
            buy = pygame.Rect(rect.x + 208, rect.bottom - 43, 158, 34)
            if owned:
                pygame.draw.rect(surface, (64, 75, 96), buy, border_radius=10)
                pygame.draw.rect(surface, (132, 145, 170), buy, 2, border_radius=10)
                draw_text(surface, "OWNED", buy.center, self.button_font,
                          COLORS["cream"], True)
            else:
                affordable = self.app.save.data["barya"] >= data["shop"]
                button_color = (238, 171, 37) if affordable else (78, 80, 91)
                pygame.draw.rect(surface, button_color, buy, border_radius=10)
                pygame.draw.rect(surface, (255, 220, 111) if affordable else (117, 119, 128),
                                 buy, 2, border_radius=10)
                pygame.draw.circle(surface, (255, 215, 72), (buy.x + 22, buy.centery), 10)
                pygame.draw.circle(surface, (255, 239, 157), (buy.x + 22, buy.centery), 7, 1)
                draw_text(surface, f"Buy {data['shop']}", (buy.x + 91, buy.centery),
                          self.button_font, (37, 31, 22), True)
            self.buy_buttons.append((key, buy))
        self.back.draw(surface, self.app.small)


class Settings:
    def __init__(self, app):
        self.app = app
        self.back = Button((20, 665, 150, 42), "Lobby", "lobby")
        self.reset_confirm = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back.hit(event.pos):
                self.app.scene = "lobby"
            if pygame.Rect(440, 180, 400, 22).collidepoint(event.pos):
                self.app.save.data["volume"] = max(0, min(1, (event.pos[0] - 440) / 400))
            if pygame.Rect(440, 230, 400, 22).collidepoint(event.pos):
                self.app.save.data["effects"] = max(0, min(1, (event.pos[0] - 440) / 400))
            if pygame.Rect(440, 280, 150, 42).collidepoint(event.pos):
                self.app.save.data["mute"] = not self.app.save.data["mute"]
            if pygame.Rect(440, 340, 150, 42).collidepoint(event.pos):
                self.app.fullscreen = not self.app.fullscreen
                pygame.display.toggle_fullscreen()
            if pygame.Rect(440, 400, 240, 42).collidepoint(event.pos):
                self.reset_confirm = True
            if self.reset_confirm:
                if pygame.Rect(440, 455, 120, 42).collidepoint(event.pos):
                    self.app.save.reset()
                    self.reset_confirm = False
                if pygame.Rect(575, 455, 120, 42).collidepoint(event.pos):
                    self.reset_confirm = False

    def update(self, dt):
        pass

    def draw(self, surface):
        surface.fill((18, 20, 34))
        draw_text(surface, "Settings", (640, 40), self.app.font, COLORS["gold"], True)
        draw_text(surface, "Music Volume", (220, 180), self.app.small)
        pygame.draw.rect(surface, (70,72,84), (440,180,400,22), border_radius=8)
        pygame.draw.rect(surface, COLORS["gold"], (440,180,int(400*self.app.save.data["volume"]),22), border_radius=8)
        draw_text(surface, "Effects Volume", (220,230), self.app.small)
        pygame.draw.rect(surface, (70,72,84), (440,230,400,22), border_radius=8)
        pygame.draw.rect(surface, COLORS["gold"], (440,230,int(400*self.app.save.data["effects"]),22), border_radius=8)
        mute = Button((440,280,150,42), "Muted" if self.app.save.data["mute"] else "Mute")
        mute.draw(surface, self.app.small)
        full = Button((440,340,150,42), "Fullscreen")
        full.draw(surface, self.app.small)
        reset = Button((440,400,240,42), "Reset Progress")
        reset.draw(surface, self.app.small)
        if self.reset_confirm:
            draw_text(surface, "Reset all progress?", (440, 520), self.app.small, (255,180,180))
            Button((440,455,120,42), "Yes").draw(surface, self.app.small)
            Button((575,455,120,42), "Cancel").draw(surface, self.app.small)
        self.back.draw(surface, self.app.small)


class HowToPlay:
    def __init__(self, app):
        self.app = app
        self.back = Button((20,665,150,42), "Lobby", "lobby")

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.back.hit(event.pos):
            self.app.scene = "lobby"

    def update(self, dt):
        pass

    def draw(self, surface):
        surface.fill((18,20,34))
        draw_text(surface, "How to Play", (640,40), self.app.font, COLORS["gold"], True)
        lines = [
            "Protect the Balete shrine from 30 levels of Filipino folklore creatures.",
            "Choose a defender in the bottom box, then click valid ground to place it.",
            "Green range means valid; red means blocked by road, shrine or another defender.",
            "Click a placed defender to upgrade or sell it.",
            "START WAVE begins enemies. Wins award Barya; upgrades and placement use Ginto.",
            "Controls: 1-6 pick defender, Shift place several, Right Click/Esc cancel",
            "U upgrade, S sell, Space pause, N next wave, F speed 1x/2x",
        ]
        for i, line in enumerate(lines):
            draw_text(surface, line, (100, 130 + i * 62), self.app.small, COLORS["cream"])
        self.back.draw(surface, self.app.small)
