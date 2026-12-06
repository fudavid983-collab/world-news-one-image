from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
WINDOWS_FONTS = Path(r"C:\Windows\Fonts")
PAPER = "#f7f3e8"
INK = "#141414"
RED = "#b3231b"
LEFT, RIGHT = 36, 988


def font(filename, size):
    for candidate in dict.fromkeys((filename, "georgia.ttf", "timesbd.ttf", "arialbd.ttf")):
        try:
            return ImageFont.truetype(str(WINDOWS_FONTS / candidate), size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def wrap(draw, text, face, width):
    lines = []
    line = ""
    for word in text.split():
        candidate = f"{line} {word}" if line else word
        if line and draw.textlength(candidate, font=face) > width:
            lines.append(line)
            line = word
        else:
            line = candidate
    return lines + [line]


def copy(draw, text, x, y, width, filename, size, max_lines=1, centered=False, color=INK, leading=4):
    for point_size in range(size, 7, -1):
        face = font(filename, point_size)
        lines = wrap(draw, text, face, width)
        boxes = [draw.textbbox((0, 0), line, font=face) for line in lines]
        if len(lines) <= max_lines and all(
            draw.textlength(line, font=face) <= width and box[2] - box[0] <= width
            for line, box in zip(lines, boxes)
        ):
            break
    else:
        raise ValueError(f"Text does not fit: {text}")

    for line, (left, top, right, bottom) in zip(lines, boxes):
        shift = (width - (right - left)) // 2 if centered else 0
        if y < 0 or y + bottom - top > 1024:
            raise ValueError(f"Text falls outside canvas: {text}")
        draw.text((x + shift - left, y - top), line, font=face, fill=color)
        text_bottom = y + bottom - top
        y += point_size + leading
    return text_bottom


SECOND_LEADS = (
    ("U.S. MILITARY EXECUTES FORT HOOD GUNMAN",
     "Nidal Hasan dies by firing squad - the first U.S. military execution in more than six decades"),
    ("MINE SIEGE ENDS IN PAKISTAN",
     "Gunmen storm the Reko Diq copper-gold camp: 8 hostages and all 7 attackers dead, 1,000 staff evacuated"),
)

NEWS = (
    ("F-16 DOWN NEAR HORMUZ, PILOT SAFE",
     "Iran claims tankers hit as Gulf tensions flare; Doha Forum leaders plead for an exit strategy"),
    ("TUNNEL FIRE KILLS 26 IN CHINA",
     "Truck blaze in a Fujian expressway tunnel is the day's deadliest accident"),
    ("BLAST AT RUSSIAN NUCLEAR CENTRE",
     "Five killed at the Sarov weapons research site; officials say no radiation released"),
    ("GAMBIA VOTES - WITH MARBLES",
     "Voters drop marbles in drums to pick a president; first woman candidate makes history"),
    ("CHINA TOUCHES AN ASTEROID",
     "Tianwen-2 samples Kamo'oalewa, the smallest asteroid ever sampled; return due 2027"),
    ("$40 HIV SHOT REACHES ZAMBIA",
     "Twice-yearly lenacapavir, near-100% effective, already given to some 190,000 people"),
    ("WALL ST FALLS AS AI HUNGER BITES",
     "Nasdaq -2.4% on chip-supply crunch; Cognition raises $3B at a $78B valuation"),
    ("SEOUL COURT CUTS YOON TERM",
     "Ex-president's sentence reduced to 23 years on appeal"),
)


def render():
    poster = Image.new("RGB", (1024, 1024), PAPER)
    draw = ImageDraw.Draw(poster)
    width = RIGHT - LEFT
    column = 452
    columns = (LEFT, RIGHT - column)

    draw.line((LEFT, 31, RIGHT, 31), fill=INK, width=2)
    copy(draw, "THE WORLD IN ONE PAGE", LEFT, 48, width, "timesbd.ttf", 72, centered=True)
    copy(draw, "SATURDAY, DECEMBER 5, 2026 - THE DAY'S WORLD NEWS, SUMMED UP IN A SINGLE IMAGE",
         LEFT, 121, width, "arialbd.ttf", 16, centered=True)
    draw.line((LEFT, 153, RIGHT, 153), fill=RED, width=3)

    copy(draw, "RUSSIA POUNDS UKRAINE IN", LEFT, 173, width, "timesbd.ttf", 76, centered=True)
    copy(draw, "OVERNIGHT BARRAGE", LEFT, 237, width, "timesbd.ttf", 76, centered=True)
    copy(draw, "123 drones and 25 missiles strike Kyiv and a Dnipro dam; at least 12 killed as the war's toll mounts",
         LEFT, 313, width, "georgia.ttf", 24, max_lines=2, centered=True)
    draw.line((LEFT, 379, RIGHT, 379), fill=INK)

    for x, (headline, summary) in zip(columns, SECOND_LEADS):
        copy(draw, headline, x, 395, column, "timesbd.ttf", 36, max_lines=2)
        copy(draw, summary, x, 479, column, "georgia.ttf", 20, max_lines=2)
    draw.line((512, 395, 512, 520), fill=INK)

    draw.rectangle((LEFT, 538, RIGHT, 570), fill=RED)
    for index, region in enumerate(("EUROPE", "MIDDLE EAST", "ASIA", "AMERICAS", "AFRICA")):
        segment = width // 5
        x = LEFT + index * segment
        if index:
            draw.line((x, 546, x, 562), fill=PAPER)
        copy(draw, region, x, 548, segment, "arialbd.ttf", 16, centered=True, color=PAPER)

    draw.line((512, 583, 512, 925), fill=INK)
    for index, (headline, summary) in enumerate(NEWS):
        row, col = divmod(index, 2)
        x = columns[col]
        y = 584 + row * 88
        headline_bottom = copy(draw, headline, x, y, column, "timesbd.ttf", 28, max_lines=2, leading=-5)
        copy(draw, summary, x, max(y + 29, headline_bottom + 4), column, "georgia.ttf", 17, max_lines=2)
        if row < 3:
            draw.line((x, y + 84, x + column, y + 84), fill=INK)

    draw.line((LEFT, 936, RIGHT, 936), fill=RED, width=2)
    copy(draw, "Also today: MI6 chief warns of AI risks - Belgium calls coalition talks for Monday - Dachshunds parade in Zagreb",
         LEFT, 948, width, "arialbd.ttf", 17, centered=True)
    draw.line((LEFT, 974, RIGHT, 974), fill=INK)
    copy(draw, "Compiled from the day's reporting - December 5, 2026",
         LEFT, 983, width, "georgia.ttf", 15, centered=True)
    return poster


if __name__ == "__main__":
    image = render()
    output = ROOT / "entry.png"
    image.save(output, format="PNG", optimize=True)
    print(f"{output.name}: {output.stat().st_size} bytes, {image.width}x{image.height}")
