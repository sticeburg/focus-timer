# Focus Timer

A terminal Pomodoro timer with session logging and a daily summary.

## Requirements

Python 3.8+

## Usage

```
python timer.py                      # 25-min focus + 5-min break (default)
python timer.py --work 50 --break 10 # custom durations
python timer.py --summary            # show today's stats and exit
```

On Windows you can also use the included launcher:

```
focus.bat
focus.bat --work 50 --break 10
```

> **Note:** `focus.bat` points to a specific Python interpreter. Edit line 2 if your Python is installed elsewhere.

## Session log

Completed sessions are saved to `sessions.json` in the same folder. The `--summary` flag reads this file to show focus and break totals for the current day.
