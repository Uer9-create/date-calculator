# Date Calculator

A Linux desktop app that calculates the difference between two dates.

## Features
- Shows the difference as **years, months, and days**
- Shows the **total number of days**
- Supports dates from **1 January 1800** to today and beyond
- Swap button to quickly flip start/end dates
- "Set to today" shortcuts for both date fields

## Requirements
- Linux with GTK4 (`python3-gi`, `gir1.2-gtk-4.0`)
- Ubuntu 22.04 or later (pre-installed on the Desktop ISO)

## Install
```bash
chmod +x install.sh
./install.sh
```
Then launch **Date Calculator** from your app menu, or run `date-calculator`.

## Run without installing
```bash
python3 date_calculator.py
```
