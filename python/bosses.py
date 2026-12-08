BOSS_ROSTER = (
    ("aswang", "Aswang sa Last Order"),
    ("kapre_boss", "Kapre Warlord ng Overtime"),
    ("white_lady", "White Lady ng Wi-Fi"),
    ("nuno_sa_punso", "Nuno sa Pun-so Close"),
    ("tikbalang_boss", "Tikbalang Tsinelas Taker"),
    ("multo", "Multo ng Seen Zone"),
)

BOSS_TIER_SUFFIXES = ("", "Returns", "Double Shift", "Deluxe", "Final Form")

BOSS_SKILLS = {
    "kapre_chieftain": {
        "effect": "stun", "duration": 2.0, "radius": 145, "color": (255, 131, 73),
    },
    "aswang": {
        "effect": "jinx", "duration": 3.0, "radius": 155, "color": (195, 91, 255),
    },
    "kapre_boss": {
        "effect": "stun", "duration": 1.6, "radius": 170, "color": (255, 151, 84),
    },
    "white_lady": {
        "effect": "jinx", "duration": 2.2, "radius": 125, "color": (171, 220, 255),
    },
    "nuno_sa_punso": {
        "effect": "stun", "duration": 1.0, "radius": 105, "color": (170, 211, 119),
    },
    "tikbalang_boss": {
        "effect": "jinx", "duration": 1.8, "radius": 135, "color": (244, 176, 91),
    },
    "multo": {
        "effect": "stun", "duration": 1.2, "radius": 150, "color": (167, 187, 255),
    },
}

BOSS_NAMES = {kind: name for kind, name in BOSS_ROSTER}
BOSS_NAMES["kapre_chieftain"] = "Kapre Warlord"


def final_boss_for_level(level):
    return BOSS_ROSTER[(level - 1) % len(BOSS_ROSTER)][0]


def boss_title_for_level(kind, level):
    title = BOSS_NAMES[kind]
    if kind == "kapre_chieftain":
        return title
    tier = min((level - 1) // len(BOSS_ROSTER), len(BOSS_TIER_SUFFIXES) - 1)
    suffix = BOSS_TIER_SUFFIXES[tier]
    return f"{title} {suffix}".strip()
