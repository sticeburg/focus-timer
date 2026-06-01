"""
Focus Timer — terminal Pomodoro with session logging and daily summary.

Usage:
  python timer.py            # 25-min focus + 5-min break
  python timer.py --work 50 --break 10
  python timer.py --summary  # show today's stats and quit
"""

import argparse
import json
import os
import sys
import time
from datetime import date, datetime

LOG_FILE = os.path.join(os.path.dirname(__file__), "sessions.json")

# ── ANSI colors ──────────────────────────────────────────────────────────────
RED    = "\033[91m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
RESET  = "\033[0m"

def clr(text, *codes): return "".join(codes) + text + RESET

# ── Session log ───────────────────────────────────────────────────────────────
def load_log():
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE) as f:
            return json.load(f)
    return []

def save_log(log):
    with open(LOG_FILE, "w") as f:
        json.dump(log, f, indent=2)

def record_session(kind: str, minutes: int):
    log = load_log()
    log.append({"date": str(date.today()), "time": datetime.now().strftime("%H:%M"), "kind": kind, "minutes": minutes})
    save_log(log)

def show_summary():
    log = load_log()
    today = str(date.today())
    today_sessions = [s for s in log if s["date"] == today]
    focus = [s for s in today_sessions if s["kind"] == "focus"]
    brk   = [s for s in today_sessions if s["kind"] == "break"]

    total_focus = sum(s["minutes"] for s in focus)
    total_break = sum(s["minutes"] for s in brk)

    print(clr(f"\n  Daily Summary — {today}", BOLD, CYAN))
    print(f"  {'Sessions completed:':<24} {len(focus)}")
    print(f"  {'Total focus time:':<24} {total_focus} min")
    print(f"  {'Total break time:':<24} {total_break} min")

    if focus:
        print(clr("\n  Sessions today:", BOLD))
        for s in today_sessions:
            icon = "🎯" if s["kind"] == "focus" else "☕"
            col  = GREEN if s["kind"] == "focus" else YELLOW
            print(f"    {icon}  {s['time']}  {clr(s['kind'].capitalize(), col)}  {s['minutes']} min")
    else:
        print(clr("\n  No sessions yet today. Go get 'em!", YELLOW))
    print()

# ── Countdown ─────────────────────────────────────────────────────────────────
def countdown(label: str, color: str, minutes: int):
    total = minutes * 60
    bar_width = 30
    try:
        for elapsed in range(total + 1):
            remaining = total - elapsed
            m, s = divmod(remaining, 60)
            pct = elapsed / total if total else 1
            filled = int(pct * bar_width)
            bar = "█" * filled + "░" * (bar_width - filled)

            line = (
                f"\r  {clr(label, color, BOLD)}  "
                f"{clr(f'{m:02d}:{s:02d}', BOLD)}  "
                f"[{clr(bar, color)}]  "
                f"{int(pct * 100):3d}%"
            )
            sys.stdout.write(line)
            sys.stdout.flush()
            if elapsed < total:
                time.sleep(1)
    except KeyboardInterrupt:
        print(clr("\n\n  Timer interrupted.", RED))
        return False
    print(clr("\n\n  ✓ Done!", GREEN, BOLD))
    return True

# ── Bell / notification ───────────────────────────────────────────────────────
def beep():
    print("\a", end="", flush=True)  # terminal bell

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Focus Timer (Pomodoro)")
    parser.add_argument("--work",    type=int, default=25, metavar="MIN", help="Work duration in minutes (default 25)")
    parser.add_argument("--break",   type=int, default=5,  metavar="MIN", help="Break duration in minutes (default 5)", dest="brk")
    parser.add_argument("--summary", action="store_true", help="Show today's summary and exit")
    args = parser.parse_args()

    if args.summary:
        show_summary()
        return

    session_num = 0
    print(clr(f"\n  Focus Timer  —  {args.work} min work / {args.brk} min break", BOLD, CYAN))
    print(clr("  Press Ctrl+C to stop.\n", YELLOW))

    while True:
        session_num += 1
        print(clr(f"  ─── Session {session_num} ───────────────────────────────", CYAN))
        print()

        ok = countdown("FOCUS", GREEN, args.work)
        if not ok:
            show_summary()
            break
        beep()
        record_session("focus", args.work)

        print()
        ok = countdown("BREAK", YELLOW, args.brk)
        if not ok:
            show_summary()
            break
        beep()
        record_session("break", args.brk)

        print(clr("\n  Ready for the next session? Press Enter to continue or Ctrl+C to stop.", CYAN))
        try:
            input()
        except (KeyboardInterrupt, EOFError):
            show_summary()
            break
        print()

if __name__ == "__main__":
    main()
