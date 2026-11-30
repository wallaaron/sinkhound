import random

AVATAR_COLORS = ["#2563eb", "#16a34a", "#db2777", "#ea580c", "#7c3aed", "#0891b2"]


def avatar_color():
    return random.choice(AVATAR_COLORS)


def cents(value):
    return int(round(float(value) * 100))
