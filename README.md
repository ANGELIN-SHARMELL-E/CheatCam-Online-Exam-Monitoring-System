# CheatCam

A lightweight Python script for detecting potential cheating behavior using a webcam.

## Features

- Detects face presence and movement using OpenCV.
- Alerts on multiple faces, looking away, head down, or no movement.
- Logs cheat events with optional screenshots saved in `logs/evidence`.
- Plays an alert sound (uses `playsound` if available, otherwise falls back to `winsound` on Windows).
- Auto-terminates after 600 cheat events.

## Requirements

- Python 3.10 or newer (tested on 3.14).
- [`opencv-python`](https://pypi.org/project/opencv-python/) for camera and image processing.

## Installation

```bash
python -m pip install opencv-python
```

If you want sound alerts on Windows, ensure an `alert.wav` file is present alongside the script. The script will fall back to the standard library if `playsound` isn't installable.

## Usage

Run the main script:

```bash
python cheatcam.py
```

- Press `q` to quit.
- Press `s` to save a screenshot to the `logs` folder.

Logs are appended to `logs/session_log.txt` and evidence images are stored in `logs/evidence`.

## Notes

This is a simple proof-of-concept; use responsibly and respect privacy.