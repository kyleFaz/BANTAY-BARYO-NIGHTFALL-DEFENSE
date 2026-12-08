import random
from .bosses import final_boss_for_level


def generate_wave(level, wave):
    rng = random.Random(level * 100003 + wave * 3571)
    count = 6 + wave * 2 + level // 2 + max(0, wave - 4) * 2
    budget = 20 + level * 4 + wave * 8 + max(0, wave - 4) ** 2 * 4
    enemies = []
    while budget >= 3 and len(enemies) < count:
        choices = ["tiyanak"]
        if level >= 3 or wave >= 3:
            choices.append("tikbalang")
        if level >= 5 or wave >= 5:
            choices.append("kapre")
        if level >= 7 or wave >= 5:
            choices.append("duwende")
        if level >= 9 or wave >= 5:
            choices.append("manananggal")
        if level >= 12 or wave >= 5:
            choices.append("nuno")
        cost = {"tiyanak": 3, "tikbalang": 5, "kapre": 8, "duwende": 7, "manananggal": 9, "nuno": 10}
        available = [kind for kind in choices if cost[kind] <= budget]
        if not available:
            break
        kind = rng.choice(available)
        enemies.append(kind)
        budget -= cost[kind]
    if wave >= 5:
        if "kapre" not in enemies:
            enemies.insert(len(enemies) // 3, "kapre")
        if "tikbalang" not in enemies:
            enemies.insert(len(enemies) // 2, "tikbalang")
    if wave == 5:
        enemies.insert(len(enemies) // 2, "kapre_chieftain")
    elif wave == 10:
        enemies.append(final_boss_for_level(level))
    return enemies
