import math
import random
import sys
import time
from bisect import bisect_right
from functools import lru_cache
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:
    Image = None

lyrics = [
    (0.00, 3.79, "She is a girl who's made of sugar more than spice"),
    (4.32, 8.66, "And by some lovely accident, she's everything nice"),
    (9.35, 13.42, "Wise beyond her years it's in her soul, it's in her name"),
    (13.79, 18.28, "But she's clumsy and childlike all the same"),
]
SONG_START = 112.58
END = 21.08
FADE_DURATION = 3.0
FINISH = END + FADE_DURATION
BREAKS = (8, 5, 4, 5)
STARTS = tuple(line[0] for line in lyrics)


def letter_times(start, stop, line):
    weights = [3.7 if c == "," else 0.56 if c == " " else 1 for c in line[:-1]]
    step = (stop - start) / (sum(weights) or 1)
    times = [start]
    for weight in weights:
        times.append(times[-1] + step * weight)
    times[-1] = stop
    return times


CUES = [letter_times(*entry) for entry in lyrics]


def terminal():
    start = time.perf_counter()
    for (_, _, line), cues in zip(lyrics, CUES):
        for char, cue in zip(line, cues):
            time.sleep(max(0, start + cue - time.perf_counter()))
            print(char, end="", flush=True)
        print()


def load_music():
    path = Path(__file__).with_name("troubadour.mp3")
    if path.is_file():
        try:
            from pygame import mixer
            mixer.init()
            mixer.music.load(str(path))
            return mixer.music
        except (ImportError, OSError, RuntimeError) as error:
            print("Playing without audio.", error)
            print("For MP3 support run: python -m pip install pygame")
    return None


INK = "#392338"
MILK = "#fff9e9"
TRANSPARENT = "#010204"
CARD_W = CARD_H = 196
FRAME_RATE = 30
PIXELS = Image.Resampling.NEAREST if Image else None

FONT = {
    "A": (14, 17, 17, 17, 31, 17, 17, 17),
    "B": (15, 17, 17, 15, 17, 17, 17, 15),
    "C": (14, 17, 1, 1, 1, 1, 17, 14),
    "D": (7, 9, 17, 17, 17, 17, 9, 7),
    "E": (31, 1, 1, 15, 1, 1, 1, 31),
    "F": (31, 1, 1, 15, 1, 1, 1, 1),
    "G": (14, 17, 1, 1, 29, 17, 17, 14),
    "H": (17, 17, 17, 31, 17, 17, 17, 17),
    "I": (7, 2, 2, 2, 2, 2, 2, 7),
    "J": (28, 8, 8, 8, 8, 8, 9, 6),
    "K": (17, 9, 5, 3, 5, 9, 17, 17),
    "L": (1, 1, 1, 1, 1, 1, 1, 31),
    "M": (17, 27, 21, 21, 17, 17, 17, 17),
    "N": (17, 17, 19, 21, 25, 17, 17, 17),
    "O": (14, 17, 17, 17, 17, 17, 17, 14),
    "P": (15, 17, 17, 17, 15, 1, 1, 1),
    "Q": (14, 17, 17, 17, 17, 21, 9, 22),
    "R": (15, 17, 17, 17, 15, 5, 9, 17),
    "S": (30, 1, 1, 14, 16, 16, 16, 15),
    "T": (31, 4, 4, 4, 4, 4, 4, 4),
    "U": (17, 17, 17, 17, 17, 17, 17, 14),
    "V": (17, 17, 17, 17, 17, 10, 10, 4),
    "W": (17, 17, 17, 17, 21, 21, 27, 17),
    "X": (17, 17, 10, 4, 4, 10, 17, 17),
    "Y": (17, 17, 17, 10, 4, 4, 4, 4),
    "Z": (31, 16, 8, 4, 2, 1, 1, 31),
    "a": (0, 0, 14, 16, 30, 17, 17, 30),
    "b": (1, 1, 15, 17, 17, 17, 17, 15),
    "c": (0, 0, 14, 17, 1, 1, 17, 14),
    "d": (16, 16, 30, 17, 17, 17, 17, 30),
    "e": (0, 0, 14, 17, 31, 1, 1, 30),
    "f": (12, 2, 2, 7, 2, 2, 2, 2),
    "g": (0, 0, 30, 17, 17, 17, 17, 30, 16, 14),
    "h": (1, 1, 15, 17, 17, 17, 17, 17),
    "i": (1, 0, 1, 1, 1, 1, 1, 1),
    "j": (4, 0, 4, 4, 4, 4, 4, 4, 4, 3),
    "k": (1, 1, 9, 5, 3, 5, 9, 9),
    "l": (1, 1, 1, 1, 1, 1, 1, 2),
    "m": (0, 0, 27, 21, 21, 21, 21, 21),
    "n": (0, 0, 15, 17, 17, 17, 17, 17),
    "o": (0, 0, 14, 17, 17, 17, 17, 14),
    "p": (0, 0, 15, 17, 17, 17, 17, 15, 1, 1),
    "q": (0, 0, 30, 17, 17, 17, 17, 30, 16, 16),
    "r": (0, 0, 13, 3, 1, 1, 1, 1),
    "s": (0, 0, 30, 1, 14, 16, 16, 15),
    "t": (2, 2, 7, 2, 2, 2, 2, 12),
    "u": (0, 0, 17, 17, 17, 17, 17, 30),
    "v": (0, 0, 17, 17, 17, 10, 10, 4),
    "w": (0, 0, 17, 17, 21, 21, 21, 10),
    "x": (0, 0, 17, 10, 4, 4, 10, 17),
    "y": (0, 0, 17, 17, 17, 17, 17, 30, 16, 14),
    "z": (0, 0, 31, 16, 8, 4, 2, 31),
    "'": (2, 2, 1),
    ",": (0, 0, 0, 0, 0, 0, 2, 2, 1),
    " ": (),
}
WIDTH = {c: max(bits, default=7).bit_length() for c, bits in FONT.items()}


def span(text, spacing=1):
    return sum(WIDTH[c] + spacing for c in text) - spacing


def lettering(draw, x, y, text, color, spacing=1):
    for c in text:
        for row, bits in enumerate(FONT[c]):
            for dx in range(WIDTH[c]):
                if bits & (1 << dx):
                    draw.point((x + dx, y + row), color)
        x += WIDTH[c] + spacing


def rows(index):
    words = lyrics[index][2].split()
    cut = BREAKS[index]
    return " ".join(words[:cut]), " ".join(words[cut:])


def letters(draw, index, count):
    for line, y in zip(rows(index), (138, 155)):
        x = (CARD_W - span(line)) // 2
        for word in line.split():
            if count <= 0:
                return
            shown = word[:count]
            lettering(draw, x, y, shown, INK)
            count -= len(word) + 1
            x += span(word) + WIDTH[" "] + 2


@lru_cache(maxsize=1)
def portraits():
    colors = (
        "211621 33212c 49323b 5e454b 775c60 997878 be9391 "
        "f79990 ff8c89 fbb5a1 ffd3b8 ffe1ca fff0dc "
        "a67e8c c19da9 dabfc8 f3dede fffaf0"
    )
    palette = Image.new("P", (1, 1))
    palette.putpalette(bytes.fromhex(colors))
    with Image.open(Path(__file__).with_name("poses.png")) as sheet:
        w, h = sheet.width // 2, sheet.height // 2
        result = []
        for x, y in ((0, 0), (w, 0), (0, h), (w, h)):
            pose = sheet.crop((x, y, x+w, y+h))
            mask = pose.getchannel("A").point(lambda a: 255 if a >= 128 else 0)
            pose = pose.crop(mask.getbbox())
            pose = pose.resize((round(pose.width * 94 / pose.height), 94), Image.Resampling.HAMMING)
            alpha = pose.getchannel("A").point(lambda a: 255 if a >= 128 else 0)
            pose = pose.convert("RGB").quantize(palette=palette, dither=Image.Dither.NONE).convert("RGBA")
            pose.putalpha(alpha)
            result.append(pose)
        return result


def heart(draw, x, y, color):
    for dy, half in enumerate((2, 3, 3, 2, 1, 0)):
        if dy:
            draw.line((x-half, y+dy, x+half, y+dy), color)
        else:
            draw.line((x-2, y, x-1, y), color)
            draw.line((x+1, y, x+2, y), color)


def glint(draw, x, y, r, color):
    draw.line((x, y-r, x, y+r), color)
    draw.line((x-r+1, y, x+r-1, y), color)
    if r > 3:
        draw.rectangle((x-1, y-1, x+1, y+1), color)
        draw.point((x, y), MILK)


def wave(image, age):
    wrist = (62, 24)
    mask = Image.new("L", image.size)
    ImageDraw.Draw(mask).polygon(
        [(57, 0), (77, 0), (77, 24), (57, 24), (52, 14), (52, 10), (57, 10)], 255
    )
    hand = Image.new("RGBA", image.size)
    hand.paste(image, mask=mask)
    draw = ImageDraw.Draw(image)
    draw.rectangle((57, 0, 77, 23), (0, 0, 0, 0))
    draw.polygon([(52, 10), (56, 10), (56, 23), (52, 14)], "#33212c")
    draw.ellipse((57, 20, 67, 27), "#211621")
    draw.ellipse((58, 21, 65, 27), "#ffd3b8")
    angle = round(21 * math.sin(age*8) + 5 * math.sin(age*4))
    padded = Image.new("RGBA", (96, 104))
    padded.alpha_composite(hand, (0, 6))
    return padded.rotate(angle, PIXELS, center=(wrist[0], wrist[1]+6))


def laugh(draw, x, y, age):
    phase = math.cos(age*5)
    if phase > .2:
        return
    draw.rectangle((x-5, y, x+5, y+9), "#ffd3b8")
    if phase < -.55:
        draw.line([(x-4, y+2), (x-2, y+4), (x+2, y+4), (x+4, y+2)], INK, 2)
    else:
        draw.polygon([(x-4, y+1), (x+4, y+1), (x+3, y+5), (x, y+6), (x-3, y+5)], INK)
        draw.line((x-2, y+5, x+2, y+5), INK)
        draw.rectangle((x-2, y+3, x+2, y+4), "#ff8c89")


def nod(image, age):
    laugh(ImageDraw.Draw(image), 32, 48, age)
    head = image.crop((0, 0, 64, 61))
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 63, 60), (0, 0, 0, 0))
    draw.rectangle((4, 55, 59, 60), "#33212c")
    for left in (5, 49):
        draw.line((left, 55, left, 61), "#49323b", 3)
        draw.line((left+6, 55, left+6, 61), "#49323b", 3)
    draw.rectangle((29, 55, 36, 61), "#fbb5a1")
    angle = round(5 * math.sin(3*age))
    layer = Image.new("RGBA", (84, 74))
    layer.alpha_composite(head, (10, 6))
    return layer.rotate(angle, PIXELS, center=(42, 65))


def ponder(image, age):
    draw = ImageDraw.Draw(image)
    blink = (age + .7) % 1.85
    if blink < .19:
        draw.polygon([(30, 39), (33, 36), (36, 36), (36, 46), (30, 46)], "#ffd3b8")
        draw.polygon([(45, 32), (48, 30), (50, 31), (50, 40), (45, 41)], "#ffd3b8")
        draw.line([(30, 42), (33, 43), (36, 41)], INK, 2)
        draw.line([(45, 37), (47, 38), (50, 36)], INK, 2)
    draw.rectangle((55, 38, 64, 49), (0, 0, 0, 0))
    x = 60 + round(3*math.sin(age*4.7))
    y = 37 + round(1.5*math.sin(age*9.4))
    draw.line((57, 49, x, y), "#211621", 5)
    draw.line((57, 49, x, y), "#e59c57", 2)
    draw.rectangle((x-2, y-1, x+2, y+2), "#211621")
    draw.rectangle((x-1, y, x+1, y+1), "#ff9e91")
    draw.line((55, 49, 60, 49), INK)


def hug(image, age):
    draw = ImageDraw.Draw(image)
    laugh(draw, 28, 44, age)
    mask = Image.new("L", image.size)
    ImageDraw.Draw(mask).polygon([
        (11, 74), (14, 72), (20, 73), (21, 70), (29, 66), (32, 66),
        (36, 70), (38, 73), (43, 72), (47, 75), (47, 81), (43, 88),
        (35, 88), (28, 83), (19, 88), (13, 88), (11, 84)
    ], 255)
    arms = Image.new("RGBA", image.size)
    arms.paste(image, mask=mask)
    image.paste("#fff0dc", (0, 0, *image.size), mask)
    draw.polygon([(11, 77), (47, 77), (47, 82), (44, 88), (12, 88), (11, 84)], "#211621")
    draw.polygon([(16, 77), (40, 77), (42, 89), (14, 89)], "#c19da9")
    draw.polygon([(18, 79), (36, 79), (38, 89), (17, 89)], "#fff0dc")
    lift = round(3 * (.5 - .5 * math.cos(4.6*age)))
    image.alpha_composite(arms, (0, -lift))


def character(image, index, age):
    body = portraits()[index].copy()
    beat = (4.0, 3.0, 2.35, 4.6)[index]
    x = (CARD_W - body.width)//2 + round(2*math.sin(age*beat/2))
    y = 24 + round(2*math.cos(age*beat) - 4*math.sin(min(age*7, math.pi)))
    if index == 0:
        hand = wave(body, age)
    elif index == 1:
        head = nod(body, age)
    elif index == 2:
        ponder(body, age)
    else:
        hug(body, age)
    image.alpha_composite(body, (x, y))
    if index == 0:
        image.alpha_composite(hand, (x, y-6))
    elif index == 1:
        image.alpha_composite(head, (x-10, y-6+round(2*math.sin(beat*age))))


def outlined(sprite, thickness=1):
    mask = sprite.getchannel("A").filter(ImageFilter.MaxFilter(2*thickness+1))
    result = Image.new("RGBA", sprite.size, INK)
    result.putalpha(mask)
    result.alpha_composite(sprite)
    return result.crop(result.getbbox())


@lru_cache(maxsize=48)
def note(kind, color, size):
    image = Image.new("RGBA", (24, 24))
    draw = ImageDraw.Draw(image)
    if kind == 2:
        draw.polygon([(8, 6), (18, 3), (18, 6), (8, 9)], color)
        draw.line((9, 6, 17, 4), MILK)
    if kind == 1:
        draw.polygon([(8, 5), (10, 5), (14, 9), (14, 13), (12, 10), (8, 9)], color)
    for x, y in ([(8, 7), (17, 4)] if kind == 2 else [(8, 5)]):
        draw.rectangle((x, y, x+1, y+11), color)
        draw.ellipse((x-5, y+9, x+1, y+13), color)
        draw.line((x-3, y+10, x-1, y+10), MILK)
        draw.line((x-4, y+13, x-1, y+13), "#c37988")
    image = outlined(image)
    return image.resize((round(image.width * size / image.height), size), PIXELS)


@lru_cache(maxsize=1)
def guitar_body():
    image = Image.new("RGBA", (34, 70))
    draw = ImageDraw.Draw(image)
    widths = [4, 7, 8, 9, 10, 10, 10, 10, 9, 9, 8, 8, 8, 9, 10, 11,
              12, 12, 13, 13, 13, 13, 13, 12, 12, 11, 10, 8, 6]
    for y, half in enumerate(widths, 36):
        draw.line((16-half, y, 16+half, y), "#91435a")
    for y, half in enumerate(widths, 33):
        draw.line((16-half, y, 16+half, y), "#ce6052")
        draw.line((17-half, y, 15+half, y), "#f89455")
        if 34 < y < 60:
            draw.line((18-half, y, 13+half, y), "#ffc66d")
        if y in (36, 37, 38, 39, 51, 52, 53, 54):
            draw.line((18-half, y, 19-half, y), "#fff1ab")
    draw.ellipse((9, 37, 23, 51), "#fff3b6")
    draw.ellipse((10, 38, 22, 50), "#c45c48")
    draw.ellipse((11, 39, 21, 49), INK)
    draw.rectangle((13, 8, 19, 39), "#622f40")
    draw.rectangle((14, 11, 17, 38), "#a8604f")
    for y in (12, 17, 21, 25, 28, 31, 34, 37):
        draw.line((13, y, 19, y), "#e29a65")
    draw.rectangle((12, 53, 20, 55), "#70303b")
    draw.line((13, 53, 19, 53), "#fff5bc")
    for x in (15, 17):
        draw.line((x, 7, x, 52), "#ffe6ac")
    draw.rectangle((12, 3, 20, 10), "#a65443")
    draw.rectangle((12, 3, 18, 8), "#e9844b")
    draw.line((13, 3, 19, 3), "#ffd77b")
    for y in (4, 7, 10):
        for x in (10, 20):
            draw.line((x, y, x+2, y), "#ffe7aa")
            draw.point((x+1, y+1), "#704153")
    return image


@lru_cache(maxsize=24)
def guitar(angle):
    tilted = guitar_body().rotate(angle, resample=PIXELS, expand=True)
    return outlined(tilted, 2)


def rhythm(t, cycles, offset=0):
    return math.sin(math.tau * cycles * (t % END) / END + offset)


def floating_music(image, t):
    w, h = image.size
    rng = random.Random(74)
    colors = ("#ff829c", "#ffcc70", "#fff3ce", "#acdaff")
    for i in range(16):
        size = rng.choice((14, 16, 18, 21))
        symbol = note(i % 3, colors[i % 4], size)
        speed = (h+50) * round(rng.uniform(1.45, 2.85)) / END
        y = (rng.random() * (h+50) - speed*t) % (h+50) - 25
        sway = rhythm(t, round(rng.uniform(2, 6)), i) * rng.uniform(7, 15)
        side = -1 if i < 8 else 1
        gap = CARD_W/2 + 18
        lane = (i % 8 + .5) / 8
        x = w/2 + side * (gap + lane * (w/2 - gap - 14) + sway)
        image.alpha_composite(symbol, (round(x-symbol.width/2), round(y)))
    gutter = (w-CARD_W) / 2
    for i in range(2):
        wave = rhythm(t, 5, i*3)
        x = gutter/2 + min(13, gutter*.11)*rhythm(t, 3, i)
        if i:
            x = w - x
        y = h * (1.14 - ((t/END + .465 + .5*i) % 1) * 1.28) + 4*wave
        angle = (1 if i else -1) * round(35 + 5*wave)
        sprite = guitar(angle)
        image.alpha_composite(sprite, (round(x - sprite.width/2), round(y - sprite.height/2)))


@lru_cache(maxsize=1)
def illumination():
    mask = Image.new("L", (CARD_W, CARD_H))
    ImageDraw.Draw(mask).ellipse((45, 32, 151, 108), 255)
    return mask.filter(ImageFilter.GaussianBlur(16))


def card(index, elapsed):
    age = elapsed - lyrics[index][0]
    pulse = .5 + .5 * rhythm(elapsed, 10)
    image = Image.new("RGBA", (CARD_W, CARD_H), "#fff6ee")
    mask = illumination().point(lambda v: round(v * (.56 + .40*pulse)))
    image.paste("#ffab78", (0, 0, CARD_W, CARD_H), mask)
    character(image, index, age)
    draw = ImageDraw.Draw(image)
    mid = CARD_W//2
    for side in (-1, 1):
        twinkle = rhythm(elapsed, 10, side)
        glint(draw, mid + side*58, 65 + side*16, round(4 + twinkle), "#f2a34b")
        heart(draw, mid + side*52, 63 - side*26 + round(2*twinkle), "#f38c92")
    letters(draw, index, bisect_right(CUES[index], elapsed))
    return image


def gradient(draw, w, top, bottom, shades):
    colors = [bytes.fromhex(color) for color in shades]
    for y in range(top, bottom):
        value = (len(colors)-1) * (y-top) / (bottom-top)
        i = int(value)
        rgb = tuple(round(a + (b-a)*(value-i)) for a, b in zip(colors[i], colors[i+1]))
        draw.line((0, y, w, y), rgb)


@lru_cache(maxsize=2)
def twilight(w, h):
    image = Image.new("RGBA", (w, h))
    draw = ImageDraw.Draw(image)
    rng = random.Random(44)
    horizon = int(h * .77)
    gradient(draw, w, 0, horizon+1, ["151432", "32285c", "704584", "d27091", "ffba89"])
    for _ in range(w*h//890):
        x, y = rng.randrange(w), rng.randint(1, int(h*.56))
        draw.point((x, y), rng.choice(("#f6bfb7", "#ad87b1", "#fff0c5", "#886dab")))
    cx, cy = w//2, int(h*.16)
    r = min(21, round(h * .047))
    moon = Image.new("RGBA", (2*r+1, 2*r+1))
    pen = ImageDraw.Draw(moon)
    pen.ellipse((0, 0, 2*r, 2*r), "#ffc58e")
    pen.ellipse((1, 0, 2*r, 2*r-2), "#fff1bd")
    pen.ellipse((r//2, -r//2, 2*r+r//2, 2*r-r//2), (0, 0, 0, 0))
    image.alpha_composite(moon, (cx-r, cy-r))
    glint(draw, cx+r//2, cy-r//3, 4, "#ffb78a")
    for side in (-1, 1):
        for layer, palette in enumerate((
            ("#ac659a", "#934f8b", "#78427d"),
            ("#ffae98", "#db7e9a", "#b75e91"),
            ("#ffbc9b", "#e88492", "#d46b8e"),
        )):
            length = round(w * (.32 + .055*layer))
            base = int(h*(.50 + .115 * layer)) + rng.randint(-10, 10)
            clouds = []
            for j in range(26):
                u = rng.random()
                x = int(u * length)
                size = round(h * (.04 + rng.uniform(0, .14)) * (1-u)**.65)
                clouds.append((x, size))
            for i, color in enumerate(palette):
                for x, size in clouds:
                    x = x if side == -1 else w-x
                    top = base - size + i * (1+size//10)
                    if top < base:
                        draw.pieslice((x-size, top, x+size, 2*base-top), 180, 360, color)
                draw.rectangle((0 if side == -1 else w-length, base, length if side == -1 else w, base+3), color)
            for _ in range(14):
                x = rng.randint(2, length+60)
                x = x if side == -1 else w-x
                y = base + rng.randint(-7, 12)
                draw.line((x-14, y, x+14, y), rng.choice(palette))
    for layer, shade in enumerate(("#94507c", "#563b6e", "#2d2753")):
        for side in (-1, 1):
            length = round(w * (.46 - .10*layer) * rng.uniform(.88, 1.05))
            ridge = rng.random() * 5
            for i in range(length):
                x = i if side == -1 else w-i-1
                depth = (1-i/length)**.7
                ridge += rng.uniform(-1, 1) - ridge*.08
                y = horizon - int(depth * (h*.069 + ridge + 9*math.sin(i*.06+layer)))
                draw.line((x, y, x, horizon), shade)
                if layer == 2 and rng.random() < .1:
                    draw.point((x, rng.randint(y, horizon)), "#ffb98a")
    gradient(draw, w, horizon+1, h, ["a25984", "513c76", "242353", "121630"])
    for _ in range(w * 2):
        x, y = rng.randrange(w), rng.randrange(horizon+1, h)
        light = rng.choice((12, 24, -17))
        rgb = tuple(max(0, min(255, c+light)) for c in image.getpixel((x, y))[:3])
        draw.line((x, y, x+rng.randint(1, 11), y), rgb)
    return image


def sea(image, t):
    w, h = image.size
    draw = ImageDraw.Draw(image)
    rng = random.Random(19)
    for i in range(24):
        x, y = rng.randrange(w), rng.randrange(5, int(.54*h))
        r = round(1.5 + 1.4*rhythm(t, 7, i*4))
        if r >= 2:
            glint(draw, x, y, r, "#ffe1af" if i%2 else "#f8aeca")
    for i in range(90):
        d = rng.random()
        x = w//2 + round(rng.gauss(0, 6+28*d) + 5*rhythm(t, 3, i))
        y = int(h*(.775+.14*d))
        width = round((1+rhythm(t, 7, i*1.4+math.pi/2))*(5-d*3))
        if width:
            draw.line((x-width, y, x+width, y), rng.choice(("#ffa886", "#f68693", "#fbc693")))
    x, y = w//2 + round(7*rhythm(t, 2)), int(h*.855) + round(1.4*rhythm(t, 6))
    tilt = .075*rhythm(t, 5)
    for color, shape in (
        ("#d46c79", [(-16, -4), (0, -8), (16, -4), (0, 3)]),
        ("#fff5cb", [(-10, 0), (1, -14), (8, 0)]),
        ("#ffac8a", [(1, -14), (8, 0), (0, 0)]),
        ("#ffac8a", [(-19, -6), (11, 3), (-11, 3)]),
        ("#fff3d2", [(-11, 3), (19, -6), (11, 3)]),
    ):
        draw.polygon([(x+a, y+b+round(a*tilt)) for a, b in shape], color)
    draw.line((x-12, y+4, x+12, y+4), "#653269")


def credit(image):
    draw = ImageDraw.Draw(image)
    title, artist = "TROUBADOUR", "THE RIDLEYS"
    mid, y = image.width//2, int(image.height*.94)
    for line, x in ((title, mid - 13 - span(title, 2)), (artist, mid+13)):
        lettering(draw, x, y+1, line, INK, 2)
        lettering(draw, x, y, line, "#ffe2ca", 2)
    heart(draw, mid, y+1, "#ff8294")


@lru_cache(maxsize=1)
def backlight():
    mask = Image.new("L", (181, 181))
    mask.putdata([
        round(255 * max(0, 1 - (x*x + y*y)/8100)**2)
        for y in range(-90, 91) for x in range(-90, 91)
    ])
    return mask


def opacity(t):
    progress = min(1.0, max(0.0, (t - END) / FADE_DURATION))
    return .5 + .5 * math.cos(math.pi * progress)


def frame(w, h, t, desktop=True):
    index = max(0, bisect_right(STARTS, t) - 1)
    x, y = (w-CARD_W)//2, (h-CARD_H)//2
    if desktop:
        image = Image.new("RGBA", (w, h), TRANSPARENT)
    else:
        image = twilight(w, h).copy()
        sea(image, t)
        light = backlight().point(lambda v: round(v * (.71 + .17*rhythm(t, 10))))
        left, top = w//2 - light.width//2, h//2 - 28 - light.height//2
        image.paste("#ffbd7d", (left, top, left+light.width, top+light.height), light)
    floating_music(image, t)
    image.alpha_composite(card(index, t), (x, y))
    if not desktop:
        credit(image)
    return image


def work_area(root):
    if root.tk.call("tk", "windowingsystem") == "win32":
        import ctypes
        from ctypes.wintypes import RECT

        area = RECT()
        if ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(area), 0):
            return area.left, area.top, area.right-area.left, area.bottom-area.top
    return 0, 0, root.winfo_screenwidth(), root.winfo_screenheight()


def pixel_grid(width, height):
    scale = min(width/640, height/360)
    step = round(scale)
    if step < scale*.78 or step > min(width/604, height/333):
        step = scale
    return round(width/step), round(height/step)


class Player:
    def __init__(self, root, desktop):
        import tkinter as tk

        self.root = root
        self.desktop = desktop
        self.music = load_music()
        self.started = 0
        self.paused = None
        self.photo = None
        self.timer = None
        self.audio_playing = False
        left, top, w, h = work_area(root)
        root.title("Troubadour  |  The Ridleys     -     Space  Pause     R  Replay     Esc  Exit")
        if desktop:
            root.overrideredirect(True)
            root.geometry(f"{w}x{h}{left:+d}{top:+d}")
            root.attributes("-topmost", True)
            root.attributes("-transparentcolor", TRANSPARENT)
        else:
            scale = max(1, min(3, (w-40)//680, (h-70)//360))
            width, height = 680*scale, 360*scale
            x, y = left + (w-width)//2, top + (h-height)//2
            w, h = width, height
            root.geometry(f"{w}x{h}{x:+d}{y:+d}")
            root.minsize(600, 340)
        background = TRANSPARENT if desktop else "#151432"
        root.configure(bg=background)
        self.canvas = tk.Canvas(root, bg=background, highlightthickness=0, borderwidth=0)
        self.canvas.pack(fill="both", expand=True)
        self.picture = self.canvas.create_image(0, 0, anchor="nw")
        root.bind("<Escape>", self.escape)
        if not desktop:
            root.bind("<F11>", self.fullscreen)
        root.bind("<Button-3>", self.close)
        root.bind("<space>", self.toggle)
        root.bind("<r>", self.replay)
        root.bind("<R>", self.replay)
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.update_idletasks()
        self.canvas.bind("<Configure>", self.resized)
        self.paint(0, (w, h))
        self.replay()
        root.after_idle(root.focus_set)

    def paint(self, t, size=None):
        from PIL import ImageTk

        if size is None:
            size = self.canvas.winfo_width(), self.canvas.winfo_height()
        if min(size) < 2:
            return
        grid = pixel_grid(*size)
        image = frame(*grid, t, self.desktop)
        if size != grid:
            image = image.resize(size, PIXELS)
        if not self.photo or (self.photo.width(), self.photo.height()) != size:
            self.photo = ImageTk.PhotoImage(image)
            self.canvas.itemconfigure(self.picture, image=self.photo)
        else:
            self.photo.paste(image)

    def resized(self, event):
        if self.paused is not None:
            self.paint(self.paused)

    def cancel_tick(self):
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None

    def tick(self):
        self.timer = None
        now = time.perf_counter()
        t = now - self.started
        if t >= FINISH:
            self.close()
            return
        if t >= END:
            if self.audio_playing:
                self.music.stop()
                self.audio_playing = False
            self.root.attributes("-alpha", opacity(t))
        self.paint(t)
        delay = 1/FRAME_RATE - (time.perf_counter() - now)
        self.timer = self.root.after(max(1, round(delay*1000)), self.tick)

    def replay(self, event=None):
        self.cancel_tick()
        self.root.attributes("-alpha", 1.0)
        if self.music:
            try:
                self.music.play(start=SONG_START)
                self.audio_playing = True
            except RuntimeError as error:
                print("Playing without audio.", error)
                self.music = None
                self.audio_playing = False
        self.started, self.paused = time.perf_counter(), None
        self.tick()

    def toggle(self, event=None):
        if self.paused is None:
            self.cancel_tick()
            self.paused = time.perf_counter() - self.started
            if self.audio_playing:
                self.music.pause()
        else:
            self.started, self.paused = time.perf_counter() - self.paused, None
            if self.audio_playing:
                self.music.unpause()
            self.tick()

    def fullscreen(self, event=None):
        self.root.attributes("-fullscreen", not self.root.attributes("-fullscreen"))

    def escape(self, event=None):
        if self.root.attributes("-fullscreen"):
            self.fullscreen()
        else:
            self.close()

    def close(self, event=None):
        self.cancel_tick()
        if self.music:
            self.music.stop()
        self.root.destroy()


def main():
    if "--terminal" in sys.argv:
        return terminal()
    if Image is None:
        print("For pixel art, run python -m pip install Pillow")
        return terminal()
    try:
        import tkinter as tk
    except ImportError:
        return terminal()
    try:
        root = tk.Tk()
    except tk.TclError:
        return terminal()
    desktop = root.tk.call("tk", "windowingsystem") == "win32" and "--window" not in sys.argv
    Player(root, desktop)
    root.mainloop()


if __name__ == "__main__":
    main()

