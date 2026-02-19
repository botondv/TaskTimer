#!/usr/bin/env python3
"""
Task Timer (terminal) using ONLY notify-send + Python stdlib.

Features:
- Prompts for task name + estimated duration (minutes)
- Counts elapsed time
- Desktop notification every minute: task name + elapsed (HH:MM)
- After estimate ends: every minute shows task name + total (HH:MM) + overtime (HH:MM)
- Pause/resume toggle with: p + Enter
- Quit/end task with: q + Enter (also logs END)
- CSV log updated on START / PAUSE_START / PAUSE_END / END

Log file:
~/.local/share/task_timer/task_log.csv
"""

import os
import sys
import time
import csv
import select
import subprocess
from datetime import datetime

LOG_PATH = os.path.expanduser("~/.local/share/task_timer/task_log.csv")


def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def ensure_log_dir(path: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)


def log_event(run_id: str, event: str, task: str, est_min: int, elapsed_s: int, overtime_s: int) -> None:
    ensure_log_dir(LOG_PATH)
    new_file = not os.path.exists(LOG_PATH)

    with open(LOG_PATH, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow([
                "run_id",
                "event",
                "task",
                "estimated_minutes",
                "timestamp",
                "elapsed_seconds",
                "overtime_seconds",
            ])
        w.writerow([run_id, event, task, est_min, now_iso(), elapsed_s, overtime_s])


def notify(title: str, message: str) -> None:
    # Always print to terminal too.
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {title} — {message}", flush=True)
    try:
        subprocess.run(
            ["notify-send", title, message],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
    except Exception:
        # If notify-send is missing or notifications fail, terminal output still works.
        pass


def format_hhmm(seconds: int) -> str:
    """
    Display only hours:minutes (HH:MM). Seconds are rounded DOWN to whole minutes.
    """
    seconds = max(0, int(seconds))
    total_minutes = seconds // 60
    h = total_minutes // 60
    m = total_minutes % 60
    return f"{h:02d}:{m:02d}"


def prompt_nonempty(prompt: str) -> str:
    while True:
        v = input(prompt).strip()
        if v:
            return v


def prompt_positive_int(prompt: str) -> int:
    while True:
        v = input(prompt).strip().lower()
        if v.endswith("m"):
            v = v[:-1].strip()
        try:
            n = int(v)
            if n <= 0:
                raise ValueError
            return n
        except ValueError:
            print("Please enter a positive integer (minutes), e.g. 25.")


def main() -> None:
    task = prompt_nonempty("Task name: ")
    est_min = prompt_positive_int("Estimated duration (minutes): ")
    est_s = est_min * 60

    run_id = datetime.now().strftime("%Y%m%d-%H%M%S")

    notify("Task started", f"{task} (estimate {est_min} min)")
    log_event(run_id, "START", task, est_min, 0, 0)

    print("\nCommands:")
    print("  p + Enter  → pause/resume")
    print("  q + Enter  → end task\n")

    start_mono = time.monotonic()
    paused = False
    pause_started = None
    paused_total = 0.0

    last_minute_notified = -1  # counts active-time minutes

    def active_elapsed_s() -> int:
        base = time.monotonic() - start_mono
        return int(base - paused_total)

    try:
        while True:
            # Non-blocking input (user must press Enter to submit)
            if sys.stdin in select.select([sys.stdin], [], [], 0.2)[0]:
                cmd = sys.stdin.readline().strip().lower()

                if cmd == "p":
                    if not paused:
                        paused = True
                        pause_started = time.monotonic()
                        e = active_elapsed_s()
                        ot = max(0, e - est_s)
                        notify("Paused", f"{task} — Total {format_hhmm(e)} | OT {format_hhmm(ot)}")
                        log_event(run_id, "PAUSE_START", task, est_min, e, ot)
                    else:
                        paused = False
                        paused_total += (time.monotonic() - pause_started)
                        pause_started = None
                        e = active_elapsed_s()
                        ot = max(0, e - est_s)
                        notify("Resumed", f"{task} — Total {format_hhmm(e)} | OT {format_hhmm(ot)}")
                        log_event(run_id, "PAUSE_END", task, est_min, e, ot)

                elif cmd == "q":
                    e = active_elapsed_s()
                    ot = max(0, e - est_s)
                    notify("Task ended", f"{task} — Total {format_hhmm(e)} | OT {format_hhmm(ot)}")
                    log_event(run_id, "END", task, est_min, e, ot)
                    break

                elif cmd != "":
                    print("Unknown command. Use: p (pause/resume), q (end).", flush=True)

            if paused:
                continue

            e = active_elapsed_s()
            minute_index = e // 60

            # Notify at each new minute boundary of active elapsed time
            if minute_index != last_minute_notified:
                last_minute_notified = minute_index
                ot = max(0, e - est_s)

                if e < est_s:
                    notify(
                        "Minute update",
                        f"{task} — {format_hhmm(e)} / {format_hhmm(est_s)}"
                    )
                else:
                    notify(
                        "Overtime",
                        f"{task} — Total {format_hhmm(e)} | OT {format_hhmm(ot)}"
                    )

            time.sleep(0.2)

    except KeyboardInterrupt:
        # Ctrl+C ends the task and logs END
        e = active_elapsed_s()
        ot = max(0, e - est_s)
        notify("Task ended (Ctrl+C)", f"{task} — Total {format_hhmm(e)} | OT {format_hhmm(ot)}")
        log_event(run_id, "END", task, est_min, e, ot)

    print(f"\nLog written to: {LOG_PATH}")


if __name__ == "__main__":
    main()

