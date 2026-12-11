# Reusable sets for In This Town v2
import math, random
from kit2 import *

def street(L=140, seed=3, crowd=10, money=False):
    """Main street along +Y. Road x in [-6,6], sidewalks to +-10, buildings from |x|=10.5."""
    rnd = random.Random(seed)
    toy.ground((0.36, 0.72, 0.3), 600)
    box((0, 0, 0.05), (12, L, 0.1), mat_bricks("cobble", (0.62, 0.5, 0.42), (0.7, 0.58, 0.48), (0.42, 0.36, 0.32), 1.4, 0.9), 0)
    for sx in (-1, 1):
        box((sx * 8.2, 0, 0.18), (4.4, L, 0.36), mat_bricks("walk", (0.78, 0.72, 0.64), (0.84, 0.78, 0.7), (0.6, 0.55, 0.5), 2.0), 0)
        box((sx * 6.05, 0, 0.2), (0.3, L, 0.4), mat("curb", (0.95, 0.95, 0.92), 0.6), 0.03)
    palm_proto(); lamp_proto(); bench_proto()
    for sx in (-1, 1):
        y = -L / 2 + 4
        i = 0
        while y < L / 2 - 4:
            w = rnd.choice([7, 8, 9, 10]); fl = rnd.choice([2, 3, 3, 4])
            building((sx * (10.5 + 4), y + w / 2, 0), w=w - 0.2, floors=fl, d=8, rot_z=90 if sx < 0 else -90, seed=seed * 100 + i + (0 if sx < 0 else 50), shop=rnd.random() < 0.7)
            y += w; i += 1
        for y in range(-L // 2 + 6, L // 2 - 4, 12):
            inst("palm", (sx * 7.0, y, 0.35), rot_z=rnd.uniform(0, 360), scale=rnd.uniform(0.9, 1.15))
            inst("lamp", (sx * 7.0, y + 6, 0.35))
            if rnd.random() < 0.4: inst("bench", (sx * 9.2, y + 3, 0.35), rot_z=90 if sx < 0 else -90)
    for i in range(4):
        toy.car((rnd.choice([-4.2, 4.2]), rnd.uniform(-L / 2 + 10, L / 2 - 10), 0.05), col=rnd.choice([(0.9, 0.15, 0.15), (0.1, 0.4, 0.9), (1, 0.8, 0.1), (0.95, 0.95, 0.95)]), rot_z=rnd.choice([0, 180]))
    hills(L / 2 + 60)
    for i in range(6): cloud((rnd.uniform(-60, 60), L / 2 + rnd.uniform(20, 90), rnd.uniform(30, 45)), 2.0, seed + i)
    toy.sun((50, -20, 30), 3.6)
    peds = []
    TOPS = [(0.9, 0.2, 0.2), (0.2, 0.5, 0.95), (1, 0.8, 0.1), (0.3, 0.8, 0.4), (0.9, 0.4, 0.8), (1, 0.55, 0.1)]
    for i in range(crowd):
        sx = rnd.choice([-1, 1]); y0 = rnd.uniform(-L / 2 + 8, L / 2 - 20); dirn = rnd.choice([-1, 1])
        P = char((sx * 8.0, y0, 0.36), skin=rnd.choice(list(toy.SKINS)), top=rnd.choice(TOPS), pants=rnd.choice([(0.12, 0.2, 0.45), (0.2, 0.2, 0.22), (0.5, 0.4, 0.3)]),
                 hair=rnd.choice(["fade", "long", "bun", "blond", "braids"]), face=rnd.choice(["happy", "smile"]), hood=rnd.random() < 0.4, scale=0.55)
        walk(P, [(sx * (8.0 + rnd.uniform(-0.8, 0.8)), y0, 0.36), (sx * 8.0, y0 + dirn * 60, 0.36)], speed=rnd.uniform(1.4, 2.0), t0=-rnd.uniform(0, 3))
        peds.append(P)
    return peds
