import pygame


class Button:
    def __init__(self, rect, text, action=None, color=(47, 51, 76), text_color=(244, 228, 177)):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.action = action
        self.color = color
        self.text_color = text_color

    def draw(self, surface, font, hover=False):
        rect = self.rect.inflate(0, 4 if hover else 0)
        shadow = rect.move(0, 7)
        pygame.draw.rect(surface, (8, 9, 18), shadow, border_radius=12)
        top = tuple(min(255, c + (24 if hover else 8)) for c in self.color)
        bottom = tuple(max(0, c - 14) for c in top)
        for i in range(rect.h):
            t = i / max(1, rect.h - 1)
            color = tuple(int(top[j] * (1 - t) + bottom[j] * t) for j in range(3))
            pygame.draw.line(surface, color, (rect.x + 12, rect.y + i), (rect.right - 12, rect.y + i))
        pygame.draw.rect(surface, tuple(min(255, c + 30) for c in top), rect, 2, border_radius=12)
        pygame.draw.line(surface, (255, 255, 255), (rect.x + 16, rect.y + 5), (rect.right - 16, rect.y + 5), 1)
        label = font.render(self.text, True, self.text_color)
        surface.blit(label, label.get_rect(center=rect.center))

    def hit(self, pos):
        return self.rect.collidepoint(pos)


def draw_text(surface, text, pos, font, color=(245, 245, 238), center=False):
    label = font.render(text, True, color)
    rect = label.get_rect(center=pos) if center else label.get_rect(topleft=pos)
    surface.blit(label, rect)
    return rect


def draw_panel(surface, rect, color=(24, 25, 38), border=(218, 174, 72)):
    pygame.draw.rect(surface, (7, 9, 17), rect.move(0, 7), border_radius=14)
    pygame.draw.rect(surface, tuple(max(0, c - 10) for c in color), rect, border_radius=14)
    for i in range(max(1, rect.h // 2)):
        t = i / max(1, rect.h // 2)
        highlight = tuple(min(255, int(color[j] + (14 * (1 - t)))) for j in range(3))
        pygame.draw.line(surface, highlight, (rect.x + 12, rect.y + i), (rect.right - 12, rect.y + i))
    pygame.draw.rect(surface, border, rect, 2, border_radius=14)
    pygame.draw.line(surface, tuple(min(255, c + 45) for c in border),
                     (rect.x + 14, rect.y + 2), (rect.right - 14, rect.y + 2), 1)

