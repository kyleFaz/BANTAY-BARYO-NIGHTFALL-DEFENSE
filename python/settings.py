import pygame

WIDTH = 1280
HEIGHT = 720
FPS = 60
ROAD_WIDTH = 44
SHRINE_POS = pygame.Vector2(1180, 360)

COLORS = {
    "gold": (238, 194, 72),
    "cream": (244, 228, 177),
    "panel": (24, 25, 38),
    "panel2": (38, 40, 58),
    "green": (92, 190, 116),
    "red": (220, 82, 82),
    "gray": (105, 108, 118),
    "locked": (48, 50, 62),
    "white": (245, 245, 238),
}

DEFENDERS = {
    "archer": {"name": "Bantay Archer", "shop": 0, "cost": 50, "role": "Reliable single-target arrows", "range": 150, "damage": 18, "cooldown": 0.72, "color": (84, 178, 216)},
    "garlic": {"name": "Bawang Totem", "shop": 120, "cost": 75, "role": "Garlic pulse slows nearby enemies", "range": 105, "damage": 7, "cooldown": 1.15, "color": (176, 210, 104)},
    "parol": {"name": "Parol Guardian", "shop": 260, "cost": 110, "role": "Glowing orb with area damage", "range": 135, "damage": 24, "cooldown": 1.30, "color": (255, 180, 74)},
    "bell": {"name": "Kampana Tower", "shop": 380, "cost": 100, "role": "Bell wave stuns ground enemies", "range": 125, "damage": 12, "cooldown": 1.65, "color": (194, 177, 103)},
    "cracker": {"name": "Firecracker Stand", "shop": 520, "cost": 150, "role": "Delayed explosion for ground enemies", "range": 145, "damage": 70, "cooldown": 2.50, "color": (230, 85, 58)},
    "shaman": {"name": "Anting-Anting Shaman", "shop": 700, "cost": 170, "role": "Chain lightning across enemies", "range": 155, "damage": 30, "cooldown": 1.45, "color": (152, 120, 220)},
}

WORLDS = [
    ("Baryo sa Gabi", (22, 34, 58), "Night village"),
    ("Palayan", (34, 48, 57), "Rice terraces"),
    ("Kawayanan", (20, 43, 42), "Bamboo grove"),
    ("Latian ng Multo", (31, 35, 50), "Haunted marsh"),
    ("Bulkang Apoy", (57, 34, 29), "Ember mountain"),
    ("Kaharian ng Balete", (23, 39, 45), "Enchanted forest"),
]

