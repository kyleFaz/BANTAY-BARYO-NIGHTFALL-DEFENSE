# Bantay-Baryo: Nightfall Defense

A code-drawn Pygame tower defense game with 30 seeded levels.

Each level has 10 waves. Enemy groups grow tougher and larger after wave 5;
wave 5 ends with a Kapre Warlord miniboss, while wave 10 rotates through
Aswang, Kapre, White Lady, Nuno sa Punso, Tikbalang, and Multo bosses with
playful titles. Each boss has a distinct warning skill; the Aswang stays
visible and uses a brief, smaller-radius shadow pulse.
A wave has a 60-second limit. Skip Wave appears once every live enemy has gone
3 seconds without taking damage. Skipping immediately starts the next wave
while enemies already on the battlefield remain to continue attacking the
shrine. Unreleased enemies from the skipped wave are not added to the battle.
Otherwise, cleared waves automatically continue after 3 seconds. Each victory
earns 100 Barya.

Click a defender in the bottom bar, then click the battlefield to place it.
Select a placed defender to upgrade it to level 3 or sell it. Upgrade prices
increase by level; selling refunds 60% of the defender's total Ginto spent.

Battle keys: `1`-`6` select defenders, `U` upgrades, `S` sells, `N` starts the
next wave, `F` toggles speed, `Space` pauses, and `Esc` cancels placement.

## Run

```powershell
python main.py
```

Requires Pygame:

```powershell
python -m pip install pygame
```

Progress saves to `.bantay_baryo_save.json` in the user's home folder.
