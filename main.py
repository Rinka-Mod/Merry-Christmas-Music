import colorsys
import json
import math
import os
import random
from time import monotonic
import pygame
from rich.align import Align
from rich.console import Console, Group
from rich.live import Live
from rich.panel import Panel
from rich.text import Text

BGM_CANDIDATES = [
    "audio [music].wav",
    "nhac_nen.wav",
    "nhac_nen.mp3",
    "audio [instrumental].wav",
    "audio [no_vocals].wav",
    "beat.wav",
    "beat.mp3",
    "hoa_nhip_giang_sinh.mp3",
    "hoa_nhip_giang_sinh.wav",
]

VOCAL_CANDIDATES = [
    "audio [vocals].wav",
    "vocals.wav",
    "hoa_nhip_giang_sinh_vocals.wav",
]

BGM_VOLUME = 0.85
VOCAL_VOLUME = 1.0

LYRICS_FILE = "HoaNhipGiangSinh.txt"
SYNCED_JSON = "lyrics_synced.json"
LYRIC_EFFECT = "karaoke"

TRAIN_CAR_COUNT = 4
TRAIN_SPEED = 14.0
TRAIN_INTERVAL = 0.07
SIGN_TEXT = "Rinka-Mod"

FINALE_MESSAGE = "Giáng Sinh Vui Vẻ Nhé"
FINALE_DURATION = 7.0
TEST_FINALE = False

BLINK_INTERVAL = 0.40
SNOW_CHARS = ["*", "·", ".", "°", "❄"]
SNOW_STYLES = ["white", "bright_white", "dim white", "#81D4FA"]
SNOW_INTERVAL = 0.16
SNOW_SPAWN_RANGE = (1, 3)

FIREWORK_INTERVAL = 0.09
FIREWORK_COLORS = [
    "bright_red",
    "bright_yellow",
    "bright_magenta",
    "bright_cyan",
    "bright_green",
    "bright_white",
]
FIREWORK_SPARKS = ["*", "✦", "+", "°", "x"]
CHORUS_KEYWORDS = (
    "giáng sinh",
    "lung linh",
    "merry",
    "christmas",
    "thật là vui",
    "tuyệt vời",
    "hòa nhịp",
)

console = Console()


def hsv_to_hex(h: float, s: float, v: float) -> str:
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, max(0.0, min(1.0, s)), max(0.0, min(1.0, v)))
    return f"#{int(r * 255):02X}{int(g * 255):02X}{int(b * 255):02X}"


def find_audio_files() -> tuple[str | None, str | None]:
    bgm_path = next((p for p in BGM_CANDIDATES if os.path.exists(p)), None)
    vocal_path = next((p for p in VOCAL_CANDIDATES if os.path.exists(p)), None)

    if not bgm_path and not vocal_path:
        raise FileNotFoundError(
            "Không tìm thấy file nhạc nào. Hãy đặt file nhạc nền (vd: audio [music].wav) "
            "hoặc file vocal (audio [vocals].wav) vào cùng thư mục."
        )
    return bgm_path, vocal_path


def load_or_align_lyrics(audio_path: str) -> list[dict]:
    if os.path.exists(SYNCED_JSON):
        console.print(f"[green]Đã tìm thấy {SYNCED_JSON}, bỏ qua bước căn chỉnh![/green]")
        with open(SYNCED_JSON, "r", encoding="utf-8") as f:
            return json.load(f)

    if not os.path.exists(LYRICS_FILE):
        raise FileNotFoundError(f"Không tìm thấy file lời bài hát: {LYRICS_FILE}")

    console.print(
        f"[yellow]Chưa có file JSON. Đang tải mô hình stable-ts để căn chỉnh từ {audio_path}...[/yellow]"
    )
    import stable_whisper

    with open(LYRICS_FILE, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]
    lyrics_text = "\n".join(lines)

    model = stable_whisper.load_model("small")
    result = model.align(audio_path, lyrics_text, language="vi", original_split=True)

    synced_data = []
    last_valid_start = 0.0
    for seg in result.segments:
        text = seg.text.strip()
        if not text:
            continue
        start_val = float(seg.start) if seg.start is not None else last_valid_start
        start_val = max(start_val, last_valid_start)
        last_valid_start = start_val
        synced_data.append({
            "start": round(start_val, 3),
            "text": text,
        })

    with open(SYNCED_JSON, "w", encoding="utf-8") as f:
        json.dump(synced_data, f, ensure_ascii=False, indent=2)

    console.print(f"[green]Căn chỉnh hoàn tất! Đã lưu mốc thời gian vào {SYNCED_JSON}.[/green]")
    return synced_data


def get_scene_dimensions(sign_text: str = SIGN_TEXT) -> tuple[int, int]:
    sign_w = len(sign_text.strip() or "Noel") + 4
    needed_w = 76 + sign_w + 4
    scene_width = max(89, needed_w)
    if scene_width % 2 == 0:
        scene_width += 1
    scene_height = 21
    return scene_width, scene_height


def init_sky_stars(width: int, sky_height: int = 11, count: int = 26) -> list[dict]:
    stars = []
    for i in range(count):
        stars.append({
            "x": random.randint(2, width - 3),
            "y": random.randint(0, sky_height - 1),
            "phase": i * 3 + random.randint(0, 7),
            "char": random.choice(["·", "✦", "✧", "."]),
        })
    return stars


def init_snowflakes(width: int, height: int, count: int = 32) -> list[dict]:
    return [
        {
            "x": random.randint(0, width - 1),
            "y": random.randint(0, height - 3),
            "char": random.choice(SNOW_CHARS),
            "style": random.choice(SNOW_STYLES),
        }
        for _ in range(count)
    ]


def update_snowflakes(snowflakes: list[dict], width: int, height: int) -> list[dict]:
    updated = []
    for flake in snowflakes:
        new_y = flake["y"] + 1
        if new_y < height - 2:
            drift = random.choice([-1, 0, 0, 0, 1])
            new_x = max(0, min(width - 1, flake["x"] + drift))
            updated.append({
                "x": new_x,
                "y": new_y,
                "char": flake["char"],
                "style": flake["style"],
            })

    for _ in range(random.randint(*SNOW_SPAWN_RANGE)):
        updated.append({
            "x": random.randint(0, width - 1),
            "y": 0,
            "char": random.choice(SNOW_CHARS),
            "style": random.choice(SNOW_STYLES),
        })
    return updated


def is_chorus_line(lyrics: list[dict], current_idx: int) -> bool:
    if not (0 <= current_idx < len(lyrics)):
        return False
    text = lyrics[current_idx]["text"].lower()
    return any(keyword in text for keyword in CHORUS_KEYWORDS)


def create_firework(width: int, height: int) -> dict:
    launch_x = random.randint(8, max(9, width - 9))
    return {
        "phase": "launch",
        "x": float(launch_x),
        "y": float(height - 5),
        "target_y": random.randint(2, 9),
        "color": random.choice(FIREWORK_COLORS),
        "age": 0,
        "max_age": 7,
        "particles": [],
    }


def create_finale_burst(center_x: int, burst_y: int) -> dict:
    particles = []
    rings = [(18, 1.55, 2.05), (12, 0.85, 1.2)]
    for count, min_spd, max_spd in rings:
        for i in range(count):
            angle = (2 * math.pi * i) / count + random.uniform(-0.1, 0.1)
            speed = random.uniform(min_spd, max_spd)
            particles.append({
                "x": float(center_x),
                "y": float(burst_y),
                "vx": math.cos(angle) * speed * 1.9,
                "vy": math.sin(angle) * speed * 0.8,
                "char": random.choice(FIREWORK_SPARKS),
                "color": random.choice(FIREWORK_COLORS),
            })
    return {
        "phase": "burst",
        "x": float(center_x),
        "y": float(burst_y),
        "color": "bright_yellow",
        "age": 0,
        "max_age": 12,
        "particles": particles,
    }


def update_fireworks(
    fireworks: list[dict],
    width: int,
    height: int,
    intense: bool = False,
    auto_spawn: bool = True,
) -> list[dict]:
    active = []
    for fw in fireworks:
        if fw["phase"] == "launch":
            fw["y"] -= 1.6
            if fw["y"] <= fw["target_y"]:
                fw["phase"] = "burst"
                fw["y"] = float(fw["target_y"])
                fw["age"] = 0
                particles = []
                num_sparks = 12
                for i in range(num_sparks):
                    angle = (2 * math.pi * i) / num_sparks + random.uniform(-0.15, 0.15)
                    speed = random.uniform(0.75, 1.2)
                    particles.append({
                        "x": fw["x"],
                        "y": fw["y"],
                        "vx": math.cos(angle) * speed * 1.8,
                        "vy": math.sin(angle) * speed * 0.85,
                        "char": random.choice(FIREWORK_SPARKS),
                    })
                fw["particles"] = particles
            active.append(fw)
        else:
            fw["age"] += 1
            if fw["age"] <= fw["max_age"]:
                for p in fw["particles"]:
                    p["x"] += p["vx"]
                    p["y"] += p["vy"]
                    p["vx"] *= 0.84
                    p["vy"] = p["vy"] * 0.84 + 0.14
                active.append(fw)

    if auto_spawn:
        max_active = 4 if intense else 2
        spawn_chance = 0.28 if intense else 0.09
        if len(active) < max_active and random.random() < spawn_chance:
            active.append(create_firework(width, height))

    return active


def _draw_cells(
    grid: list[list[tuple[str, str]]],
    row: int,
    start_col: int,
    items: list[tuple[str, str]],
    max_row: int | None = None,
) -> None:
    height = len(grid) if max_row is None else min(len(grid), max_row)
    width = len(grid[0])
    if not (0 <= row < height):
        return
    for offset, (ch, style) in enumerate(items):
        if ch == "":
            continue
        col = start_col + offset
        if 0 <= col < width:
            grid[row][col] = (ch, style)


def _grid_to_rich_text(grid: list[list[tuple[str, str]]]) -> Text:
    height = len(grid)
    scene_text = Text()
    for r_idx, row in enumerate(grid):
        run_chars = []
        run_style = row[0][1]
        for ch, style in row:
            if style == run_style:
                run_chars.append(ch)
            else:
                scene_text.append("".join(run_chars), style=run_style or None)
                run_chars = [ch]
                run_style = style
        if run_chars:
            scene_text.append("".join(run_chars), style=run_style or None)
        if r_idx < height - 1:
            scene_text.append("\n")
    return scene_text


def _draw_starry_sky(
    grid: list[list[tuple[str, str]]],
    stars: list[dict],
    train_step: int,
    intense: bool = False,
) -> None:
    width = len(grid[0])

    for st in stars:
        x, y = st["x"], st["y"]
        pulse = (train_step // 3 + st["phase"]) % 6
        if pulse == 0:
            style = "bold #FFF59D"
        elif pulse in (1, 2):
            style = "#BAE6FD"
        elif pulse == 3:
            style = "dim white"
        else:
            continue
        grid[y][x] = (st["char"], style)

    moon_col = "bold #FFF59D"
    moon_glow = "#FDE047"
    _draw_cells(grid, 0, 4, [("_", moon_col), (".", moon_col), ("-", moon_glow)])
    _draw_cells(grid, 1, 3, [("(", moon_col), ("", ""), ("", ""), ("·", "dim #FFF59D")])
    _draw_cells(grid, 2, 4, [("'", moon_col), ("-", moon_glow)])

    if intense:
        streak_rows = (0, 1, 2, 8, 9)
        for idx, ry in enumerate(streak_rows):
            speed = 4 + (idx % 3) * 2
            sx = width - 1 - ((train_step * speed + idx * 19) % (width + 12))
            hue = (idx * 0.16 + train_step * 0.04) % 1.0
            c_head = f"bold {hsv_to_hex(hue, 0.75, 1.0)}"
            c_tail = hsv_to_hex(hue, 0.55, 0.85)
            _draw_cells(grid, ry, sx, [
                ("✦", "bold #FFFFFF"), ("─", c_head), ("─", c_tail), ("·", "dim #7DD3FC"),
            ])


def _draw_fireworks(grid: list[list[tuple[str, str]]], fireworks: list[dict]) -> None:
    height = len(grid)
    width = len(grid[0])

    for fw in fireworks:
        default_color = fw["color"]
        if fw["phase"] == "launch":
            rx = int(round(fw["x"]))
            ry = int(round(fw["y"]))
            if 0 <= ry < height - 2 and 0 <= rx < width:
                grid[ry][rx] = ("^", f"bold {default_color}")
            if 0 <= ry + 1 < height - 2 and 0 <= rx < width:
                grid[ry + 1][rx] = ("|", "bold yellow")
            if 0 <= ry + 2 < height - 2 and 0 <= rx < width:
                grid[ry + 2][rx] = ("·", "dim white")
        else:
            age = fw["age"]
            max_age = fw["max_age"]

            if age <= 1:
                cx, cy = int(round(fw["x"])), int(round(fw["y"]))
                if 0 <= cy < height - 2 and 0 <= cx < width:
                    grid[cy][cx] = ("✦", "bold bright_white")

            for p in fw["particles"]:
                p_color = p.get("color", default_color)
                if age <= max_age // 3:
                    spark_style = f"bold {p_color}"
                elif age <= (max_age * 2) // 3:
                    spark_style = p_color
                else:
                    spark_style = f"dim {p_color}"

                px = int(round(p["x"]))
                py = int(round(p["y"]))
                if 0 <= py < height - 2 and 0 <= px < width:
                    ch = p["char"] if age <= (max_age * 2) // 3 else ("·" if age < max_age else ".")
                    grid[py][px] = (ch, spark_style)


def _draw_astral_express_horizontal(
    grid: list[list[tuple[str, str]]],
    current_time: float,
    train_step: int,
    intense: bool = False,
) -> None:
    width = len(grid[0])
    train_y = 3
    rail_y = train_y + 4

    car_count = max(2, TRAIN_CAR_COUNT)
    car_w = 14
    loco_w = 20
    train_w = car_count * car_w + loco_w

    min_wrap_gap = 10
    period = max(width, train_w + min_wrap_gap)
    gap = period - train_w

    initial_offset = max(0, (width - train_w) // 2)
    x0 = int(round(current_time * TRAIN_SPEED + initial_offset)) % period

    def plot_wrapped(row: int, rel_x: int, ch: str, style: str) -> None:
        if ch == "" or not (0 <= row < len(grid)):
            return
        gx = (x0 + rel_x) % period
        if 0 <= gx < width:
            grid[row][gx] = (ch, style)

    ivory = "bold #F8FAFC"
    crimson = "bold #DC2626"
    gold = "bold #FFD700"
    cyan_glow = "bold #38BDF8"
    cyan_bright = "bold #00E5FF"
    beam_core = "bold #FFF59D" if train_step % 2 == 0 else "bold #FFFFFF"
    beam_soft = "#FFD54F"

    wheel_frames = ["◎", "O", "◉", "O"]
    wheel_ch = wheel_frames[train_step % len(wheel_frames)]
    star_emblem_style = "bold #FFFFFF" if (train_step % 3 == 0) else gold
    cab_win_style = "bold #FFFFFF" if (train_step % 4 == 0) else "bold #FFF59D"

    def win_cell(idx: int) -> tuple[str, str]:
        shimmer = (train_step // 2 + idx) % 4
        if shimmer == 0:
            return ("▪", "bold #FFFFFF")
        if shimmer in (1, 2):
            return ("▪", "bold #FFF59D")
        return ("▪", "bold #FDE047")

    beam_len = min(6, max(2, gap // 2))
    nebula_len = min(20, max(0, gap - beam_len))

    for dx in range(train_w):
        pulse = (dx + train_step * 2) % 7
        if intense:
            hue = (dx * 0.025 - train_step * 0.06) % 1.0
            r_style = f"bold {hsv_to_hex(hue, 0.85, 1.0)}"
            ch = "✦" if pulse == 0 else "═"
        else:
            if pulse == 0:
                ch, r_style = "✦", gold
            elif pulse in (1, 2, 3):
                ch, r_style = "═", cyan_bright
            else:
                ch, r_style = "═", cyan_glow
        plot_wrapped(rail_y, dx, ch, r_style)

    for k in range(1, beam_len + 1):
        if k <= 3:
            ch = "✦" if (k - train_step) % 3 == 0 else "═"
            style = gold if ch == "✦" else cyan_bright
        else:
            ch = "─" if (k + train_step) % 2 == 0 else "·"
            style = cyan_glow
        plot_wrapped(rail_y, train_w - 1 + k, ch, style)

    for k in range(1, nebula_len + 1):
        if k <= 4:
            ch = "─" if (k + train_step) % 3 != 0 else "✦"
            style = cyan_glow if ch == "─" else gold
        else:
            ch = "·" if (k + train_step) % 2 == 0 else "─"
            style = "dim #7DD3FC"
        plot_wrapped(rail_y, -k, ch, style)

    nebula_chars = ["✦", "*", "~", "·", "°", "✧"]
    for k in range(1, nebula_len + 1):
        if intense:
            hue = (k * 0.065 - train_step * 0.08) % 1.0
            c_main = f"bold {hsv_to_hex(hue, 0.85, 1.0)}" if k <= 8 else hsv_to_hex(hue, 0.7, 0.85)
            c_sub = hsv_to_hex((hue + 0.15) % 1.0, 0.75, 0.9)
        elif k <= 3:
            c_main, c_sub = gold, cyan_bright
        elif k <= 7:
            c_main, c_sub = cyan_glow, "#FFE082"
        else:
            c_main, c_sub = "dim #7DD3FC", "dim #BAE6FD"

        if (k + train_step) % 2 == 0 or k <= 3:
            plot_wrapped(train_y + 2, -k, nebula_chars[(k + train_step) % len(nebula_chars)], c_main)
        if (k + train_step) % 3 == 0 and k <= max(1, nebula_len - 1):
            plot_wrapped(train_y + 1, -k, "°" if k <= 5 else "·", c_sub)
        if (k + train_step + 1) % 3 == 0:
            plot_wrapped(train_y + 3, -k, "~" if k <= 4 else "·", c_sub)

    beam_mid = [
        ("─", beam_core),
        ("─", cyan_bright if intense else beam_core),
        ("✦", "bold #FFFFFF"),
        ("─", beam_soft),
        ("─", "dim #FFD54F"),
        ("·", "dim #FFF59D"),
    ]
    for k, (ch, style) in enumerate(beam_mid[:beam_len]):
        plot_wrapped(train_y + 2, train_w + k, ch, style)

    beam_top = [
        ("", ""),
        ("·", beam_soft),
        ("", ""),
        ("✧" if train_step % 2 == 0 or intense else "·", beam_core),
        ("", ""),
        ("·", "dim #FFF59D"),
    ]
    for k, (ch, style) in enumerate(beam_top[:beam_len]):
        plot_wrapped(train_y + 1, train_w + k, ch, style)

    beam_bot = [
        ("·", beam_soft),
        ("", ""),
        ("·", "dim #FFE082"),
    ]
    for k, (ch, style) in enumerate(beam_bot[:beam_len]):
        plot_wrapped(train_y + 3, train_w + k, ch, style)

    chimney_rel_x = car_count * car_w + 14
    plume_chars = ["✦", "°", "✧", "o", "·", "·"]
    plume_styles = [gold, cyan_bright, "bold bright_white", "#BAE6FD", "dim #7DD3FC", "dim white"]
    for idx in range(6):
        rel_px = chimney_rel_x - idx * 2 - (train_step % 2)
        py = train_y - 1 - (1 if idx >= 2 else 0) - (1 if idx >= 5 else 0)
        if 0 <= py < train_y:
            ch = plume_chars[(idx + train_step // 2) % len(plume_chars)]
            plot_wrapped(py, rel_px, ch, plume_styles[idx])

    row0: list[tuple[str, str]] = []
    row1: list[tuple[str, str]] = []
    row2: list[tuple[str, str]] = []
    row3: list[tuple[str, str]] = []

    win_idx = 1
    for c in range(car_count):
        if c == 0:
            w_a, w_b = win_cell(win_idx), win_cell(win_idx + 1)
            win_idx += 2
            row0.extend(
                [("", ""), ("", ""), ("╭", gold)] + [("═", ivory)] * 9 + [("╮", gold), ("", "")]
            )
            row1.extend([
                ("", ""), ("╭", gold), ("╣", gold), (" ", ""),
                ("[", gold), w_a, ("]", gold), (" ", ""),
                ("[", gold), w_b, ("]", gold), (" ", ""),
                ("╠", gold), ("═", gold),
            ])
            row2.extend([
                ("╭", gold), ("╩", gold), ("═", crimson), ("═", crimson), ("━", gold),
                ("═", crimson), ("═", crimson), ("★", star_emblem_style), ("═", crimson), ("═", crimson),
                ("━", gold), ("═", crimson), ("╬", gold), ("═", gold),
            ])
            row3.extend([
                ("╰", gold), ("═", crimson), (wheel_ch, gold),
                ("═", crimson), ("═", crimson), ("═", crimson), ("─", cyan_glow),
                ("═", crimson), ("═", crimson), ("═", crimson), (wheel_ch, gold),
                ("═", crimson), ("╩", gold), ("═", gold),
            ])
        else:
            row0.extend([("╭", gold)] + [("═", ivory)] * 11 + [("╮", gold), ("", "")])
            if c % 2 == 1:
                w_a, w_b = win_cell(win_idx), win_cell(win_idx + 1)
                win_idx += 2
                row1.extend([
                    ("╣", gold), (" ", ""),
                    ("[", gold), w_a, ("]", gold), (" ", ""),
                    ("★", star_emblem_style), (" ", ""),
                    ("[", gold), w_b, ("]", gold), (" ", ""),
                    ("╠", gold), ("═", gold),
                ])
            else:
                w_a, w_b, w_c = win_cell(win_idx), win_cell(win_idx + 1), win_cell(win_idx + 2)
                win_idx += 3
                row1.extend([
                    ("╣", gold),
                    ("[", gold), w_a, ("]", gold), (" ", ""),
                    ("[", gold), w_b, ("]", gold), (" ", ""),
                    ("[", gold), w_c, ("]", gold),
                    ("╠", gold), ("═", gold),
                ])
            row2.extend([
                ("╬", gold), ("═", crimson), ("═", crimson), ("━", gold),
                ("═", crimson), ("═", crimson), ("★", star_emblem_style), ("═", crimson), ("═", crimson),
                ("━", gold), ("═", crimson), ("═", crimson), ("╬", gold), ("═", gold),
            ])
            row3.extend([
                ("╩", gold), ("═", crimson), (wheel_ch, gold),
                ("═", crimson), ("═", crimson), ("═", crimson), ("─", cyan_glow),
                ("═", crimson), ("═", crimson), ("═", crimson), (wheel_ch, gold),
                ("═", crimson), ("╩", gold), ("═", gold),
            ])

    row0.extend(
        [("╔", gold)] + [("═", ivory)] * 7 + [("╗", gold)]
        + [("", "")] * 4
        + [("_", gold), ("▄", crimson), ("_", gold)]
        + [("", "")] * 4
    )
    row1.extend([
        ("╣", gold), (" ", ""), (" ", ""),
        ("[", gold), ("■", cab_win_style), ("]", gold), (" ", ""), (" ", ""),
        ("╠", gold),
        ("═", ivory), ("═", ivory), ("═", ivory), ("═", ivory),
        ("╩", gold), ("═", gold), ("╩", gold), ("═", ivory), ("╗", gold),
        ("", ""), ("", ""),
    ])
    row2.extend([
        ("╬", gold), ("═", crimson), (" ", ""), ("★", star_emblem_style), (" ", ""),
        ("═", crimson), ("═", crimson), ("═", crimson), ("╩", gold),
        ("═", crimson), ("╬", gold), ("═", crimson), ("═", crimson), ("═", crimson),
        ("╬", gold), ("═", crimson), ("═", crimson), ("╩", gold), ("═", gold), ("►", beam_core),
    ])
    row3.extend([
        ("╩", gold), ("═", crimson), ("═", crimson), (wheel_ch, gold),
        ("═", crimson), ("═", crimson), ("═", crimson), (wheel_ch, gold),
        ("═", crimson), ("═", crimson), ("═", crimson), (wheel_ch, gold),
        ("═", crimson), ("═", crimson), ("═", crimson), (wheel_ch, gold),
        ("═", crimson), ("═", crimson), ("═", crimson), ("\\", gold),
    ])

    for r_offset, row_cells in enumerate((row0, row1, row2, row3)):
        for dx, (ch, style) in enumerate(row_cells):
            plot_wrapped(train_y + r_offset, dx, ch, style)


def _draw_christmas_cabin(
    grid: list[list[tuple[str, str]]],
    base_y: int,
    start_x: int,
    blink_step: int,
) -> None:
    snow_roof = "bold #F8FAFC"
    roof_edge = "bold #CBD5E1"
    wall = "#D97706"
    wall_border = "bold #B45309"
    chimney = "bold #DC2626"
    door = "bold #92400E"
    win_glow = "bold #FDE047" if blink_step % 2 == 0 else "bold #FBBF24"
    light_colors = ["bold #FF3B5C", "bold #FFD700", "bold #2ECC71", "bold #00E5FF"]

    drift = blink_step % 2
    _draw_cells(grid, base_y - 8, start_x + 7 + drift, [("·", "dim white")])
    _draw_cells(grid, base_y - 7, start_x + 6 + drift, [("°", "white"), ("", ""), ("·", "dim white")])

    _draw_cells(grid, base_y - 6, start_x + 8, [
        ("_", snow_roof), ("|", chimney), ("|", chimney), ("_", snow_roof),
    ])

    _draw_cells(grid, base_y - 5, start_x + 2, [
        (".", roof_edge), ("─", snow_roof), ("─", snow_roof), ("─", snow_roof), ("─", snow_roof),
        ("─", snow_roof), ("─", snow_roof), ("─", snow_roof), ("─", snow_roof), (".", roof_edge),
    ])
    _draw_cells(grid, base_y - 4, start_x + 1, [
        ("/", roof_edge)] + [("~", snow_roof)] * 10 + [("\\", roof_edge),
    ])

    eaves: list[tuple[str, str]] = [("/", "bold #2ECC71")]
    for i in range(12):
        if i % 2 == 0:
            col = light_colors[(i // 2 + blink_step) % len(light_colors)]
            eaves.append(("*", col))
        else:
            eaves.append(("·", "bold #2ECC71"))
    eaves.append(("\\", "bold #2ECC71"))
    _draw_cells(grid, base_y - 3, start_x, eaves)

    _draw_cells(grid, base_y - 2, start_x + 1, [
        ("│", wall_border), (" ", ""),
        ("[", "bold #FEF08A"), ("▪", win_glow), ("▪", win_glow), ("]", "bold #FEF08A"),
        (" ", ""),
        ("┌", door), ("─", door), ("┐", door),
        (" ", ""), ("│", wall_border),
    ])
    _draw_cells(grid, base_y - 1, start_x + 1, [
        ("│", wall_border), (" ", ""), (" ", ""), (" ", ""), (" ", ""), (" ", ""), (" ", ""),
        ("│", door), ("o", "bold #2ECC71"), ("│", door),
        (" ", ""), ("│", wall_border),
    ])
    _draw_cells(grid, base_y, start_x + 1, [
        ("└", wall_border), ("─", wall), ("─", wall), ("─", wall), ("─", wall), ("─", wall), ("─", wall),
        ("┴", door), ("─", door), ("┴", door), ("─", wall), ("┘", wall_border),
    ])


def _draw_street_lamp(
    grid: list[list[tuple[str, str]]],
    base_y: int,
    center_x: int,
    blink_step: int,
) -> None:
    post = "bold #94A3B8"
    lamp_core = "bold #FFF59D" if blink_step % 2 == 0 else "bold #FFD700"
    halo = "#FDE047" if blink_step % 2 == 0 else "dim #FDE047"

    _draw_cells(grid, base_y - 6, center_x - 1, [("·", halo), ("✦", lamp_core), ("·", halo)])
    _draw_cells(grid, base_y - 5, center_x - 1, [("┌", post), ("┴", lamp_core), ("┐", post)])
    for dy in range(1, 5):
        _draw_cells(grid, base_y - dy, center_x, [("│", post)])
    _draw_cells(grid, base_y, center_x - 1, [("═", post), ("╧", post), ("═", post)])


def _draw_festive_garland(
    grid: list[list[tuple[str, str]]],
    top_y: int,
    start_x: int,
    end_x: int,
    blink_step: int,
) -> None:
    span = max(1, end_x - start_x)
    colors = ["bold #FF3B5C", "bold #FFD700", "bold #2ECC71", "bold #00E5FF"]
    for i in range(span):
        x = start_x + i
        ratio = i / max(1, span - 1)
        sag = 1 if 0.2 < ratio < 0.8 else 0
        y = top_y + sag
        if i % 3 == 1:
            ch = "✦" if (i + blink_step) % 4 == 0 else "*"
            style = colors[(i // 3 + blink_step) % len(colors)]
        else:
            ch = "~" if i % 2 == 0 else "·"
            style = "bold #2ECC71"
        _draw_cells(grid, y, x, [(ch, style)])


def _draw_penguin(
    grid: list[list[tuple[str, str]]],
    base_y: int,
    start_x: int,
    flap_up: bool = False,
) -> None:
    wing = "bold cyan"
    belly = "bold bright_white"
    hat_red = "bold red"
    eye = "^" if flap_up else "•"
    beak_feet = "bold yellow"
    left_wing = "\\" if flap_up else "/"
    right_wing = "/" if flap_up else "\\"

    _draw_cells(grid, base_y - 4, start_x, [
        ("", ""), ("", ""), ("*", belly), ("", ""), ("", ""),
    ])
    _draw_cells(grid, base_y - 3, start_x, [
        ("", ""), ("/", hat_red), ("_", belly), ("\\", hat_red), ("", ""),
    ])
    _draw_cells(grid, base_y - 2, start_x, [
        ("(", wing), (eye, belly), ("v", beak_feet), (eye, belly), (")", wing),
    ])
    _draw_cells(grid, base_y - 1, start_x, [
        (left_wing, wing), ("(", belly), (" ", ""), (")", belly), (right_wing, wing),
    ])
    _draw_cells(grid, base_y, start_x, [
        ("", ""), ("^", beak_feet), (" ", ""), ("^", beak_feet), ("", ""),
    ])


def _draw_snowman(
    grid: list[list[tuple[str, str]]],
    base_y: int,
    start_x: int,
    wave_up: bool = False,
) -> None:
    eye = "^" if wave_up else "o"
    left_arm = "\\" if wave_up else "/"
    right_arm = "/" if wave_up else "\\"

    _draw_cells(grid, base_y - 5, start_x, [
        ("", ""), ("", ""), ("", ""),
        ("_", "bold red"), ("_", "bold red"), ("_", "bold red"),
        ("", ""), ("", ""), ("", ""),
    ])
    _draw_cells(grid, base_y - 4, start_x, [
        ("", ""), ("_", "bold white"),
        ("|", "bold red"), ("_", "bold red"), ("_", "bold red"), ("_", "bold red"), ("|", "bold red"),
        ("_", "bold white"), ("", ""),
    ])
    _draw_cells(grid, base_y - 3, start_x, [
        ("", ""), ("", ""),
        ("(", "bold bright_white"), (eye, "bold cyan"), (">", "bold yellow"), (eye, "bold cyan"), (")", "bold bright_white"),
        ("", ""), ("", ""),
    ])
    _draw_cells(grid, base_y - 2, start_x, [
        ("", ""), ("", ""),
        ("~", "bold yellow"), ("=", "bold red"), ("=", "bold red"), ("=", "bold red"), ("~", "bold yellow"),
        ("", ""), ("", ""),
    ])
    _draw_cells(grid, base_y - 1, start_x, [
        ("", ""),
        (left_arm, "bold yellow"), ("(", "bold bright_white"), (" ", ""), (":", "bold red"),
        (" ", ""), (")", "bold bright_white"), (right_arm, "bold yellow"),
        ("", ""),
    ])
    _draw_cells(grid, base_y, start_x, [
        ("", ""),
        ("(", "bold bright_white"), (" ", ""), (" ", ""), (":", "bold red"),
        (" ", ""), (" ", ""), (")", "bold bright_white"),
        ("", ""),
    ])


def _draw_signboard(
    grid: list[list[tuple[str, str]]],
    base_y: int,
    start_x: int,
    text: str,
) -> int:
    label = text.strip() or "Noel"
    inner_w = len(label) + 2
    sign_w = inner_w + 2
    post_offset = sign_w // 2

    border_style = "bold yellow"
    text_style = "bold bright_cyan"

    top_row = [("┌", border_style)] + [("─", border_style)] * inner_w + [("┐", border_style)]
    _draw_cells(grid, base_y - 3, start_x, top_row)

    mid_row = (
        [("│", border_style), (" ", "")]
        + [(ch, text_style) for ch in label]
        + [(" ", ""), ("│", border_style)]
    )
    _draw_cells(grid, base_y - 2, start_x, mid_row)

    left_bar = post_offset - 1
    right_bar = inner_w - left_bar - 1
    bottom_row = (
        [("└", border_style)]
        + [("─", border_style)] * left_bar
        + [("┬", border_style)]
        + [("─", border_style)] * right_bar
        + [("┘", border_style)]
    )
    _draw_cells(grid, base_y - 1, start_x, bottom_row)

    pole_row = [("", "")] * sign_w
    pole_row[post_offset] = ("│", border_style)
    _draw_cells(grid, base_y, start_x, pole_row)

    return sign_w


def _draw_snowy_ground(grid: list[list[tuple[str, str]]], blink_step: int) -> None:
    height = len(grid)
    width = len(grid[0])
    y_top = height - 2
    y_bot = height - 1

    top_cells: list[tuple[str, str]] = []
    for x in range(width):
        if x in (1, width - 2):
            top_cells.append(("❄", "bold #38BDF8"))
        elif x % 14 == 6:
            top_cells.append(("❄", "bold #7DD3FC" if (x + blink_step) % 2 == 0 else "bold white"))
        elif (x % 7) in (1, 2):
            top_cells.append(("~", "bold #F8FAFC"))
        elif (x % 7) == 4:
            top_cells.append(("·", "#BAE6FD"))
        else:
            top_cells.append(("─", "bold white"))
    _draw_cells(grid, y_top, 0, top_cells)

    bot_cells: list[tuple[str, str]] = []
    for x in range(width):
        if x % 9 == 2:
            bot_cells.append(("·", "#7DD3FC"))
        elif x % 13 == 0:
            bot_cells.append(("°", "dim #BAE6FD"))
        elif x % 5 in (1, 3):
            bot_cells.append(("~", "dim #94A3B8"))
        else:
            bot_cells.append((" ", ""))
    _draw_cells(grid, y_bot, 0, bot_cells)


def build_christmas_scene(
    stars: list[dict],
    snowflakes: list[dict],
    fireworks: list[dict],
    blink_step: int = 0,
    train_step: int = 0,
    current_time: float = 0.0,
    intense: bool = False,
    sign_text: str = SIGN_TEXT,
) -> Text:
    width, height = get_scene_dimensions(sign_text)
    center = width // 2
    wave_up = (blink_step // 2) % 2 == 1
    base_y = height - 3

    grid: list[list[tuple[str, str]]] = [[(" ", "") for _ in range(width)] for _ in range(height)]
    _draw_starry_sky(grid, stars, train_step, intense=intense)

    for flake in snowflakes:
        x, y = flake["x"], flake["y"]
        if 0 <= y < height - 2 and 0 <= x < width:
            grid[y][x] = (flake["char"], flake["style"])

    _draw_fireworks(grid, fireworks)

    _draw_astral_express_horizontal(
        grid,
        current_time=current_time,
        train_step=train_step,
        intense=intense,
    )

    cabin_x = center - 38
    _draw_christmas_cabin(grid, base_y, cabin_x, blink_step)

    penguin_x = center - 21
    _draw_penguin(grid, base_y, penguin_x, flap_up=not wave_up)

    lamp_left_x = center - 12
    lamp_right_x = center + 12
    _draw_festive_garland(grid, base_y - 5, lamp_left_x + 2, lamp_right_x - 1, blink_step)
    _draw_street_lamp(grid, base_y, lamp_left_x, blink_step)
    _draw_street_lamp(grid, base_y, lamp_right_x, blink_step + 1)

    left_big_x = center - 9
    left_small_x = center - 3
    right_small_x = center + 1
    right_big_x = center + 5

    _draw_cells(grid, base_y - 2, left_big_x, [
        ("", ""), ("_", "bold yellow"), ("v", "bold yellow"), ("_", "bold yellow"), ("", ""),
    ])
    _draw_cells(grid, base_y - 1, left_big_x, [
        ("┌", "bold red"), ("─", "bold red"), ("┼", "bold yellow"), ("─", "bold red"), ("┐", "bold red"),
    ])
    _draw_cells(grid, base_y, left_big_x, [
        ("└", "bold red"), ("─", "bold red"), ("┴", "bold yellow"), ("─", "bold red"), ("┘", "bold red"),
    ])

    _draw_cells(grid, base_y - 1, left_small_x, [
        ("_", "bold white"), ("v", "bold white"), ("_", "bold white"),
    ])
    _draw_cells(grid, base_y, left_small_x, [
        ("[", "bold cyan"), ("+", "bold white"), ("]", "bold cyan"),
    ])

    _draw_cells(grid, base_y - 1, right_small_x, [
        ("_", "bold yellow"), ("v", "bold yellow"), ("_", "bold yellow"),
    ])
    _draw_cells(grid, base_y, right_small_x, [
        ("[", "bold magenta"), ("+", "bold yellow"), ("]", "bold magenta"),
    ])

    _draw_cells(grid, base_y - 2, right_big_x, [
        ("", ""), ("_", "bold red"), ("v", "bold red"), ("_", "bold red"), ("", ""),
    ])
    _draw_cells(grid, base_y - 1, right_big_x, [
        ("┌", "bold green"), ("─", "bold green"), ("┼", "bold red"), ("─", "bold green"), ("┐", "bold green"),
    ])
    _draw_cells(grid, base_y, right_big_x, [
        ("└", "bold green"), ("─", "bold green"), ("┴", "bold red"), ("─", "bold green"), ("┘", "bold green"),
    ])

    snowman_x = center + 17
    _draw_snowman(grid, base_y, snowman_x, wave_up=wave_up)

    sign_x = snowman_x + 9
    _draw_signboard(grid, base_y, sign_x, sign_text)

    _draw_snowy_ground(grid, blink_step)

    return _grid_to_rich_text(grid)


def build_finale_scene(
    width: int,
    height: int,
    snowflakes: list[dict],
    fireworks: list[dict],
    elapsed: float,
    message: str = FINALE_MESSAGE,
) -> Text:
    center = width // 2
    burst_y = height // 2 - 1

    grid: list[list[tuple[str, str]]] = [[(" ", "") for _ in range(width)] for _ in range(height)]
    for flake in snowflakes:
        x, y = flake["x"], flake["y"]
        if 0 <= y < height - 2 and 0 <= x < width:
            grid[y][x] = (flake["char"], flake["style"])

    _draw_fireworks(grid, fireworks)

    launch_duration = 0.95
    if elapsed < launch_duration:
        t = elapsed / launch_duration
        eased_t = 1.0 - (1.0 - t) ** 2
        ry = int(round((height - 3) - eased_t * ((height - 3) - burst_y)))
        if 0 <= ry < height - 2:
            grid[ry][center] = ("▲", "bold bright_yellow")
        if 0 <= ry + 1 < height - 2:
            grid[ry + 1][center] = ("|", "bold bright_red")
        if 0 <= ry + 2 < height - 2:
            grid[ry + 2][center] = (":", "bold yellow")
        if 0 <= ry + 3 < height - 2:
            grid[ry + 3][center] = ("·", "dim white")

    reveal_start = 1.30
    reveal_duration = 0.75
    if elapsed >= reveal_start:
        banner = f"★  {message}  ★"
        n = len(banner)
        start_x = center - n // 2
        progress = min(1.0, (elapsed - reveal_start) / reveal_duration)
        visible_half = int(math.ceil((n / 2) * progress))
        mid = n / 2

        pad = 2
        clear_cells = [(" ", "")] * (n + pad * 2)
        for dy in (-1, 0, 1):
            _draw_cells(grid, burst_y + dy, start_x - pad, clear_cells)

        if progress >= 1.0:
            sparkle_step = int(elapsed / 0.25)
            halo_colors = ["bold bright_yellow", "bold bright_red", "bold bright_cyan", "bold bright_green"]
            halo_chars = ["✦", "*", "·", "*"]
            for dy in (-2, 2):
                halo_cells = []
                for idx in range(n):
                    if idx % 4 == 0:
                        c_idx = (idx // 4 + sparkle_step + (1 if dy > 0 else 0)) % len(halo_colors)
                        ch = halo_chars[(idx // 4 + sparkle_step) % len(halo_chars)]
                        halo_cells.append((ch, halo_colors[c_idx]))
                    else:
                        halo_cells.append((" ", ""))
                _draw_cells(grid, burst_y + dy, start_x, halo_cells)

        shimmer_step = int(elapsed / 0.35)
        word_palette = ["bold bright_yellow", "bold bright_white", "bold bright_red", "bold bright_cyan", "bold bright_green"]
        word_idx = 0
        row_cells = []
        for i, ch in enumerate(banner):
            if ch == " " and i > 0 and banner[i - 1] != " ":
                word_idx += 1
            dist = abs((i + 0.5) - mid)
            if dist <= visible_half:
                if progress < 1.0 and dist > visible_half - 1.5 and ch != " ":
                    row_cells.append(("✦", "bold bright_white"))
                elif ch == "★":
                    row_cells.append((ch, "bold bright_yellow" if shimmer_step % 2 == 0 else "bold bright_red"))
                else:
                    style = word_palette[(word_idx + shimmer_step) % len(word_palette)]
                    row_cells.append((ch, style))
            else:
                row_cells.append((" ", ""))
        _draw_cells(grid, burst_y, start_x, row_cells)

    _draw_snowy_ground(grid, int(elapsed / 0.4))
    return _grid_to_rich_text(grid)


def get_current_lyric_index(lyrics: list[dict], current_time: float) -> int:
    idx = -1
    for i, item in enumerate(lyrics):
        if current_time >= item["start"]:
            idx = i
        else:
            break
    return idx


def get_lyric_reveal_count(lyrics: list[dict], current_idx: int, current_time: float) -> int:
    if not (0 <= current_idx < len(lyrics)):
        return -1

    text = lyrics[current_idx]["text"]
    if not text:
        return 0

    start_t = lyrics[current_idx]["start"]
    if current_idx + 1 < len(lyrics):
        raw_duration = lyrics[current_idx + 1]["start"] - start_t
        duration = max(0.3, min(raw_duration, 4.0))
    else:
        duration = 3.5

    effective_duration = max(0.25, duration * 0.88)
    progress = max(0.0, min(1.0, (current_time - start_t) / effective_duration))
    return int(round(len(text) * progress))


def build_lyrics_panel(
    lyrics: list[dict],
    current_idx: int,
    reveal_count: int = -1,
    effect: str = LYRIC_EFFECT,
) -> Panel:
    prev_line = lyrics[current_idx - 1]["text"] if current_idx > 0 else " "
    next_line = lyrics[current_idx + 1]["text"] if current_idx + 1 < len(lyrics) else " "

    lyrics_block = Text(justify="center")
    lyrics_block.append(f"{prev_line}\n", style="bright_black")

    if 0 <= current_idx < len(lyrics):
        curr_line = lyrics[current_idx]["text"]
        count = len(curr_line) if reveal_count < 0 else max(0, min(len(curr_line), reveal_count))
        sung = curr_line[:count]
        unsung = curr_line[count:]

        lyrics_block.append("▶ ", style="bold bright_red")
        if effect == "typewriter":
            if sung:
                if count < len(curr_line):
                    lyrics_block.append(sung[:-1], style="bold bright_yellow")
                    lyrics_block.append(sung[-1], style="bold bright_white")
                else:
                    lyrics_block.append(sung, style="bold bright_yellow")
            if unsung:
                lyrics_block.append(" " * len(unsung))
        else:
            if sung:
                if count < len(curr_line):
                    lyrics_block.append(sung[:-1], style="bold bright_yellow")
                    lyrics_block.append(sung[-1], style="bold bright_white")
                else:
                    lyrics_block.append(sung, style="bold bright_yellow")
            if unsung:
                lyrics_block.append(unsung, style="dim white")
        lyrics_block.append(" ◀\n", style="bold bright_red")
    else:
        lyrics_block.append("♪ ... ♪\n", style="bold bright_yellow")

    lyrics_block.append(f"{next_line}", style="dim white")

    return Panel(
        Align.center(lyrics_block),
        border_style="bright_green",
        title="[bold red]❄ Hoà NHịp Giáng Sinh ❄[/bold red]",
        padding=(0, 4),
    )


def build_finale_panel(elapsed: float) -> Panel:
    block = Text(justify="center")
    if elapsed < 1.35:
        block.append(" \n", style="bright_black")
        block.append("✦  ♪  ...  ♪  ✦\n", style="bold bright_yellow")
        block.append(" ", style="dim white")
    else:
        block.append("❄ Mùa Giáng Sinh An Lành & Ấm Áp ❄\n", style="bold bright_cyan")
        block.append(f"★ {FINALE_MESSAGE} ★\n", style="bold bright_yellow")
        block.append("Nhấn Ctrl + C để thoát ngay", style="dim white")

    return Panel(
        Align.center(block),
        border_style="bright_yellow",
        title="[bold red]🎆 MERRY CHRISTMAS 🎆[/bold red]",
        padding=(0, 4),
    )


def run_finale_firework(
    live: Live,
    clock: pygame.time.Clock,
    scene_width: int,
    scene_height: int,
    snowflakes: list[dict],
) -> None:
    start_t = monotonic()
    burst_y = scene_height // 2 - 1
    center_x = scene_width // 2

    finale_fireworks: list[dict] = []
    main_burst_triggered = False
    last_snow_step = -1
    last_fw_step = -1

    while True:
        elapsed = monotonic() - start_t
        if elapsed >= FINALE_DURATION:
            break

        if not main_burst_triggered and elapsed >= 0.95:
            finale_fireworks.append(create_finale_burst(center_x, burst_y))
            main_burst_triggered = True

        snow_step = int(elapsed / SNOW_INTERVAL)
        if snow_step != last_snow_step:
            snowflakes = update_snowflakes(snowflakes, scene_width, scene_height)
            last_snow_step = snow_step

        fw_step = int(elapsed / FIREWORK_INTERVAL)
        if fw_step != last_fw_step:
            side_spawn = elapsed >= 2.2 and elapsed <= FINALE_DURATION - 1.2
            finale_fireworks = update_fireworks(
                finale_fireworks,
                scene_width,
                scene_height,
                intense=False,
                auto_spawn=side_spawn,
            )
            last_fw_step = fw_step

        scene = build_finale_scene(
            scene_width,
            scene_height,
            snowflakes,
            finale_fireworks,
            elapsed,
            message=FINALE_MESSAGE,
        )
        panel = build_finale_panel(elapsed)

        layout = Align.center(
            Group(
                Align.center(scene),
                panel,
            ),
            vertical="middle",
        )
        live.update(layout)
        clock.tick(20)


def play_synced_show(
    bgm_path: str | None,
    vocal_path: str | None,
    lyrics: list[dict],
) -> None:
    scene_width, scene_height = get_scene_dimensions(SIGN_TEXT)
    stars = init_sky_stars(scene_width, sky_height=11)
    snowflakes = init_snowflakes(scene_width, scene_height)
    fireworks = [create_firework(scene_width, scene_height)]

    clock = pygame.time.Clock()

    if TEST_FINALE:
        try:
            with Live(console=console, screen=True, refresh_per_second=20) as live:
                run_finale_firework(live, clock, scene_width, scene_height, snowflakes)
        except KeyboardInterrupt:
            pass
        return

    pygame.mixer.init()
    vocal_channel = None

    if bgm_path and vocal_path and VOCAL_VOLUME > 0:
        pygame.mixer.music.load(bgm_path)
        pygame.mixer.music.set_volume(BGM_VOLUME)

        vocal_sound = pygame.mixer.Sound(vocal_path)
        vocal_sound.set_volume(VOCAL_VOLUME)

        vocal_channel = vocal_sound.play()
        pygame.mixer.music.play()
    else:
        single_path = bgm_path or vocal_path
        pygame.mixer.music.load(single_path)
        pygame.mixer.music.set_volume(BGM_VOLUME if bgm_path else VOCAL_VOLUME)
        pygame.mixer.music.play()

    last_blink_step = -1
    last_train_step = -1
    last_snow_step = -1
    last_fw_step = -1
    last_lyric_idx = -2
    last_reveal_count = -2

    try:
        with Live(console=console, screen=True, refresh_per_second=20) as live:
            while pygame.mixer.music.get_busy():
                pos_ms = pygame.mixer.music.get_pos()
                if pos_ms < 0:
                    break

                current_time = pos_ms / 1000.0
                current_idx = get_current_lyric_index(lyrics, current_time)
                intense = is_chorus_line(lyrics, current_idx)
                reveal_count = get_lyric_reveal_count(lyrics, current_idx, current_time)

                blink_step = int(current_time / BLINK_INTERVAL)
                train_step = int(current_time / TRAIN_INTERVAL)
                snow_step = int(current_time / SNOW_INTERVAL)
                fw_step = int(current_time / FIREWORK_INTERVAL)

                needs_redraw = False
                if blink_step != last_blink_step:
                    last_blink_step = blink_step
                    needs_redraw = True

                if train_step != last_train_step:
                    last_train_step = train_step
                    needs_redraw = True

                if snow_step != last_snow_step:
                    snowflakes = update_snowflakes(snowflakes, scene_width, scene_height)
                    last_snow_step = snow_step
                    needs_redraw = True

                if fw_step != last_fw_step:
                    fireworks = update_fireworks(fireworks, scene_width, scene_height, intense=intense)
                    last_fw_step = fw_step
                    needs_redraw = True

                if current_idx != last_lyric_idx or reveal_count != last_reveal_count:
                    last_lyric_idx = current_idx
                    last_reveal_count = reveal_count
                    needs_redraw = True

                if needs_redraw:
                    scene = build_christmas_scene(
                        stars,
                        snowflakes,
                        fireworks,
                        blink_step=blink_step,
                        train_step=train_step,
                        current_time=current_time,
                        intense=intense,
                        sign_text=SIGN_TEXT,
                    )
                    lyrics_panel = build_lyrics_panel(
                        lyrics,
                        current_idx,
                        reveal_count=reveal_count,
                        effect=LYRIC_EFFECT,
                    )

                    layout = Align.center(
                        Group(
                            Align.center(scene),
                            lyrics_panel,
                        ),
                        vertical="middle",
                    )
                    live.update(layout)

                clock.tick(20)

            run_finale_firework(live, clock, scene_width, scene_height, snowflakes)
    except KeyboardInterrupt:
        if vocal_channel:
            vocal_channel.stop()
        pygame.mixer.music.stop()
    finally:
        pygame.mixer.quit()


def main() -> None:
    if TEST_FINALE:
        play_synced_show(None, None, [])
        return

    bgm_path, vocal_path = find_audio_files()
    console.print(f"[cyan]Nhạc nền:[/cyan] {bgm_path or 'Không có'}")
    console.print(f"[cyan]Giọng hát:[/cyan] {vocal_path or 'Không có'}")

    align_source = vocal_path or bgm_path
    lyrics = load_or_align_lyrics(align_source)
    play_synced_show(bgm_path, vocal_path, lyrics)


if __name__ == "__main__":
    main()