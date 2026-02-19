# Task Timer (Terminal, Xubuntu/Linux)

## A minimal terminal-based task timer that uses only notify-send and Python standard library.

Designed for lightweight Linux environments (Xubuntu, XFCE, etc.) with no external Python dependencies.
## Features

Prompts for:

- Task name
- Estimated duration (minutes)

Tracks active time using a monotonic clock

Desktop notification every minute

Overtime notification every minute after estimate is exceeded

Displays time in HH:MM format

Pause / resume with p + Enter

Quit / end with q + Enter

CSV log file automatically updated on:

START

PAUSE_START

PAUSE_END

END

Terminal output always mirrors notifications

## Requirements

**Python 3**

**notify-send** (from libnotify-bin)

Install on Ubuntu/Xubuntu:

sudo apt update
sudo apt install libnotify-bin


**Verify:**

notify-send "Test" "Notifications working"

**Installation**

Clone or download the script:

chmod +x task_timer.py


**Run:**

./task_timer.py

**Usage**

When started, the app will prompt:

Task name:
Estimated duration (minutes):


Controls during runtime:

p + Enter   → pause / resume
q + Enter   → end task
Ctrl + C    → force end task

Time Display Format

All time values are shown in:

HH:MM


**Examples:**

Real Time	Display
5 minutes	00:05
90 minutes	01:30
2h 3m	02:03

Seconds are used internally for accuracy but are not displayed.

**Log File**

Log file location:

~/.local/share/task_timer/task_log.csv


**Structure:**

run_id,event,task,estimated_minutes,timestamp,elapsed_seconds,overtime_seconds


**Example:**

20260219-153012,START,Website Redesign,60,2026-02-19T15:30:12,0,0
20260219-153012,PAUSE_START,Website Redesign,60,2026-02-19T15:50:10,1200,0
20260219-153012,PAUSE_END,Website Redesign,60,2026-02-19T15:55:22,1200,0
20260219-153012,END,Website Redesign,60,2026-02-19T16:45:03,4500,900

**Design Goals**

Zero Python dependencies

Reliable time tracking (monotonic clock)

Works in lightweight Linux environments

Clean CSV output for later billing or reporting

Minimalist workflow

**Limitations**

Requires graphical session for notifications

Input commands require pressing Enter

Single task instance at a time

**Possible Extensions**

Sound notification

Daily/weekly summary generator

Billing export (hours per task)

Decimal-hour output (e.g. 1.75h)

Background daemon mode
