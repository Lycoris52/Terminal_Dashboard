#!/usr/bin/env python3
import curses
import os
import subprocess
import time
import urllib.request
import urllib.error
from typing import Optional, Tuple


REFRESH_SECONDS = 60
BLANK_DURATION_SECONDS = 1

CHECK_HOST = "https://www.google.com"
SERVER_URL = "https://yoursiteurl.com/"
EXPECTED_GPU_NAME = "RTX 5090"

PIXEL_ON = "██"
PIXEL_OFF = "  "

BITMAP_FONT = {
    "A": [
        "01110",
        "10001",
        "10001",
        "11111",
        "10001",
        "10001",
        "10001",
    ],
    "C": [
        "01111",
        "10000",
        "10000",
        "10000",
        "10000",
        "10000",
        "01111",
    ],
    "D": [
        "11110",
        "10001",
        "10001",
        "10001",
        "10001",
        "10001",
        "11110",
    ],
    "E": [
        "11111",
        "10000",
        "10000",
        "11110",
        "10000",
        "10000",
        "11111",
    ],
    "I": [
        "11111",
        "00100",
        "00100",
        "00100",
        "00100",
        "00100",
        "11111",
    ],
    "K": [
        "10001",
        "10010",
        "10100",
        "11000",
        "10100",
        "10010",
        "10001",
    ],
    "L": [
        "10000",
        "10000",
        "10000",
        "10000",
        "10000",
        "10000",
        "11111",
    ],
    "N": [
        "10001",
        "11001",
        "10101",
        "10011",
        "10001",
        "10001",
        "10001",
    ],
    "O": [
        "01110",
        "10001",
        "10001",
        "10001",
        "10001",
        "10001",
        "01110",
    ],
    "P": [
        "11110",
        "10001",
        "10001",
        "11110",
        "10000",
        "10000",
        "10000",
    ],
    "R": [
        "11110",
        "10001",
        "10001",
        "11110",
        "10100",
        "10010",
        "10001",
    ],
    "S": [
        "01111",
        "10000",
        "10000",
        "01110",
        "00001",
        "00001",
        "11110",
    ],
    "T": [
        "11111",
        "00100",
        "00100",
        "00100",
        "00100",
        "00100",
        "00100",
    ],
    "U": [
        "10001",
        "10001",
        "10001",
        "10001",
        "10001",
        "10001",
        "01110",
    ],
    "V": [
        "10001",
        "10001",
        "10001",
        "10001",
        "10001",
        "01010",
        "00100",
    ],
    "W": [
        "10001",
        "10001",
        "10001",
        "10101",
        "10101",
        "10101",
        "01010",
    ],
    "Y": [
        "10001",
        "10001",
        "01010",
        "00100",
        "00100",
        "00100",
        "00100",
    ],
    "/": [
        "00001",
        "00010",
        "00100",
        "01000",
        "10000",
        "00000",
        "00000",
    ],
    "-": [
        "00000",
        "00000",
        "00000",
        "11111",
        "00000",
        "00000",
        "00000",
    ],
    ".": [
        "00000",
        "00000",
        "00000",
        "00000",
        "00000",
        "01100",
        "01100",
    ],
    " ": [
        "00000",
        "00000",
        "00000",
        "00000",
        "00000",
        "00000",
        "00000",
    ],
    "0": [
        "01110",
        "10001",
        "10011",
        "10101",
        "11001",
        "10001",
        "01110",
    ],
    "1": [
        "00100",
        "01100",
        "00100",
        "00100",
        "00100",
        "00100",
        "01110",
    ],
    "2": [
        "01110",
        "10001",
        "00001",
        "00010",
        "00100",
        "01000",
        "11111",
    ],
    "3": [
        "11110",
        "00001",
        "00001",
        "01110",
        "00001",
        "00001",
        "11110",
    ],
    "4": [
        "00010",
        "00110",
        "01010",
        "10010",
        "11111",
        "00010",
        "00010",
    ],
    "5": [
        "11111",
        "10000",
        "10000",
        "11110",
        "00001",
        "00001",
        "11110",
    ],
    "6": [
        "01110",
        "10000",
        "10000",
        "11110",
        "10001",
        "10001",
        "01110",
    ],
    "7": [
        "11111",
        "00001",
        "00010",
        "00100",
        "01000",
        "01000",
        "01000",
    ],
    "8": [
        "01110",
        "10001",
        "10001",
        "01110",
        "10001",
        "10001",
        "01110",
    ],
    "9": [
        "01110",
        "10001",
        "10001",
        "01111",
        "00001",
        "00001",
        "01110",
    ],
}


def run_command(cmd: list[str], timeout: float = 3.0) -> Tuple[bool, str]:
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False
        )
        output = (result.stdout or "") + (result.stderr or "")
        return result.returncode == 0, output.strip()
    except Exception as e:
        return False, str(e)


def get_cpu_temp() -> Optional[float]:
    candidates = []
    thermal_base = "/sys/class/thermal"

    if os.path.isdir(thermal_base):
        for entry in os.listdir(thermal_base):
            if not entry.startswith("thermal_zone"):
                continue
            temp_path = os.path.join(thermal_base, entry, "temp")
            type_path = os.path.join(thermal_base, entry, "type")
            try:
                with open(temp_path, "r", encoding="utf-8") as f:
                    raw = f.read().strip()
                value = int(raw)
                celsius = value / 1000.0 if value > 1000 else float(value)

                zone_type = ""
                if os.path.exists(type_path):
                    with open(type_path, "r", encoding="utf-8") as f:
                        zone_type = f.read().strip().lower()

                candidates.append((zone_type, celsius))
            except Exception:
                pass

    preferred_keywords = ["x86_pkg_temp", "cpu", "package", "tctl", "tdie"]
    for keyword in preferred_keywords:
        for zone_type, celsius in candidates:
            if keyword in zone_type:
                return celsius

    ok, output = run_command(["sensors"], timeout=3.0)
    if ok:
        for line in output.splitlines():
            lower = line.lower()
            if "package id 0" in lower or lower.startswith("temp1:") or "tdie:" in lower or "tctl:" in lower:
                parts = line.replace("°C", "").split()
                for part in parts:
                    if part.startswith("+") or part.startswith("-"):
                        try:
                            return float(part.replace("+", ""))
                        except ValueError:
                            pass

    if candidates:
        return candidates[0][1]

    return None


def get_gpu_temp() -> Optional[int]:
    ok, output = run_command(
        ["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader,nounits"],
        timeout=3.0
    )
    if not ok:
        return None

    lines = output.splitlines()
    if not lines:
        return None

    try:
        return int(lines[0].strip())
    except ValueError:
        return None


def check_internet(timeout: float = 3.0) -> bool:
    try:
        req = urllib.request.Request(
            CHECK_HOST,
            method="HEAD",
            headers={"User-Agent": "Mozilla/5.0"}
        )
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return 200 <= response.status < 400
    except Exception:
        return False


def check_nvidia_smi(expected_gpu_name: str) -> bool:
    ok, output = run_command(["nvidia-smi", "-L"], timeout=3.0)
    if not ok:
        return False
    return expected_gpu_name.lower() in output.lower()


def check_server_alive(url: str, timeout: float = 5.0) -> bool:
    try:
        req = urllib.request.Request(
            url,
            method="GET",
            headers={"User-Agent": "Mozilla/5.0"}
        )
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return response.status == 200
    except urllib.error.HTTPError as e:
        return e.code == 200
    except Exception:
        return False


def format_temp(value: Optional[float]) -> str:
    if value is None:
        return "N/A"
    return f"{int(round(value))}C"


def safe_addstr(win, y: int, x: int, text: str, attr=0) -> None:
    try:
        max_y, max_x = win.getmaxyx()
        if y < 0 or y >= max_y or x >= max_x:
            return
        if x < 0:
            text = text[-x:]
            x = 0
        if not text:
            return
        text = text[:max_x - x]
        if text:
            win.addstr(y, x, text, attr)
    except curses.error:
        pass


def center_text_x(width: int, text: str) -> int:
    return max(1, (width - len(text)) // 2)


def render_bitmap_lines(text: str, scale: int = 1, is_ok: bool = True):
    text = text.upper()
    rows = []

    on_attr = curses.color_pair(1) | curses.A_BOLD if is_ok else curses.color_pair(3)
    off_attr = curses.color_pair(1) if is_ok else curses.color_pair(2)

    on_text = PIXEL_ON if is_ok else PIXEL_OFF
    off_text = PIXEL_OFF

    for row in range(7):
        scaled_row_segments = [[] for _ in range(scale)]

        for idx, ch in enumerate(text):
            glyph = BITMAP_FONT.get(ch, BITMAP_FONT[" "])
            pixel_row = glyph[row]

            expanded_segments = []
            for bit in pixel_row:
                cell_text = (on_text if bit == "1" else off_text) * scale
                cell_attr = on_attr if bit == "1" else off_attr
                expanded_segments.append((cell_text, cell_attr))

            for s in range(scale):
                scaled_row_segments[s].extend(expanded_segments)

            if idx != len(text) - 1:
                spacer = PIXEL_OFF * scale
                for s in range(scale):
                    scaled_row_segments[s].append((spacer, off_attr))

        rows.extend(scaled_row_segments)

    return rows

def visual_len(segments) -> int:
    return sum(len(text) for text, _attr in segments)


def draw_segments(win, y: int, x: int, segments) -> None:
    cur_x = x
    for text, attr in segments:
        safe_addstr(win, y, cur_x, text, attr)
        cur_x += len(text)

def draw_big_block_text(win, panel_h: int, panel_w: int, text: str, is_ok: bool, preferred_scales=(2, 1)) -> None:
    for scale in preferred_scales:
        lines = render_bitmap_lines(text, scale=scale, is_ok=is_ok)
        max_len = max((visual_len(line) for line in lines), default=0)

        if len(lines) <= panel_h - 4 and max_len <= panel_w - 2:
            start_y = max(2, (panel_h - len(lines)) // 2)
            for i, segments in enumerate(lines):
                x = max(1, (panel_w - visual_len(segments)) // 2)
                draw_segments(win, start_y + i, x, segments)
            return

    fallback = text[:max(1, panel_w - 2)]
    y = panel_h // 2
    x = max(1, (panel_w - len(fallback)) // 2)
    attr = curses.color_pair(1 if is_ok else 2)
    safe_addstr(win, y, x, fallback, attr | curses.A_BOLD if is_ok else attr)


def init_colors() -> None:
    curses.start_color()
    curses.use_default_colors()

    curses.init_pair(1, curses.COLOR_WHITE, curses.COLOR_BLACK)  # normal
    curses.init_pair(2, curses.COLOR_BLACK, curses.COLOR_RED)    # error


def draw_panel(
    y: int,
    x: int,
    h: int,
    w: int,
    title: str,
    value: str,
    is_ok: bool,
    preferred_scales=(2, 1),
):
    color_pair = 1 if is_ok else 2
    attr = curses.color_pair(color_pair)
    title_attr = attr | curses.A_BOLD if is_ok else attr

    win = curses.newwin(h, w, y, x)
    win.bkgd(" ", attr)
    win.erase()
    win.box()

    title_text = f" {title} "
    title_x = center_text_x(w, title_text)
    safe_addstr(win, 0, title_x, title_text, title_attr)

    draw_big_block_text(win, h, w, value, is_ok, preferred_scales)

    return win


def show_black_screen(stdscr, seconds: int | float) -> bool:
    stdscr.erase()
    stdscr.bkgd(" ", curses.color_pair(1))
    stdscr.refresh()

    end_time = time.time() + seconds
    while time.time() < end_time:
        ch = stdscr.getch()
        if ch in (ord("q"), ord("Q")):
            return False
        time.sleep(0.05)
    return True


def main(stdscr) -> None:
    curses.curs_set(0)
    curses.noecho()
    curses.cbreak()
    stdscr.nodelay(True)
    stdscr.keypad(True)

    init_colors()

    while True:
        height, width = stdscr.getmaxyx()
        stdscr.erase()

        if height < 16 or width < 80:
            msg1 = "Terminal too small for dashboard."
            msg2 = "Try larger tty or smaller console font. Press q to quit."
            safe_addstr(stdscr, 0, 0, msg1[:width - 1], curses.A_BOLD)
            safe_addstr(stdscr, 1, 0, msg2[:width - 1], curses.A_BOLD)
            stdscr.refresh()

            ch = stdscr.getch()
            if ch in (ord("q"), ord("Q")):
                break
            time.sleep(0.2)
            continue

        cpu_temp = get_cpu_temp()
        gpu_temp = get_gpu_temp()
        internet_ok = check_internet()
        nvidia_ok = check_nvidia_smi(EXPECTED_GPU_NAME)
        server_ok = check_server_alive(SERVER_URL)

        cpu_ok = cpu_temp is not None
        gpu_ok = gpu_temp is not None

        cpu_text = format_temp(cpu_temp)
        gpu_text = format_temp(gpu_temp)
        internet_text = "OK" if internet_ok else "DOWN"
        nvidia_text = "ALIVE" if nvidia_ok else "DEAD"
        server_text = "ALIVE" if server_ok else "DEAD"

        top_h = height // 2
        bottom_h = height - top_h

        top_w1 = width // 3
        top_w2 = width // 3
        top_w3 = width - top_w1 - top_w2

        bottom_w1 = width // 2
        bottom_w2 = width - bottom_w1

        panels = [
            draw_panel(0, 0, top_h, top_w1, "CPU", cpu_text, cpu_ok),
            draw_panel(0, top_w1, top_h, top_w2, "GPU", gpu_text, gpu_ok),
            draw_panel(0, top_w1 + top_w2, top_h, top_w3, "INTERNET", internet_text, internet_ok, preferred_scales=(1,)),
            draw_panel(top_h, 0, bottom_h, bottom_w1, "NVIDIA-SMI", nvidia_text, nvidia_ok),
            draw_panel(top_h, bottom_w1, bottom_h, bottom_w2, "SERVER", server_text, server_ok),
        ]

        footer = f"Refresh: {REFRESH_SECONDS}s | q: quit"
        safe_addstr(stdscr, height - 1, 1, footer[:max(0, width - 2)], curses.A_DIM)

        stdscr.noutrefresh()
        for p in panels:
            p.noutrefresh()
        curses.doupdate()

        next_refresh_time = time.time() + REFRESH_SECONDS

        while time.time() < next_refresh_time:
            ch = stdscr.getch()
            if ch in (ord("q"), ord("Q")):
                return
            time.sleep(0.05)

        if not show_black_screen(stdscr, BLANK_DURATION_SECONDS):
            return


if __name__ == "__main__":
    curses.wrapper(main)