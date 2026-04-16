# dashboard.py

A terminal dashboard for Linux systems that shows:

- CPU temperature
- GPU temperature
- Internet connectivity
- `nvidia-smi` availability and GPU name check
- Remote server health

## Requirements

Python dependencies:

- None beyond the Python standard library

System dependencies:

- Python 3.10+ recommended
- A Unix-like terminal with `curses` support
- `nvidia-smi` available in `PATH` for GPU checks
- `sensors` available in `PATH` for CPU temperature fallback
- Access to `/sys/class/thermal` for direct thermal reads

## Notes

This script is designed for Linux. It is not expected to run correctly on a standard Windows Python installation because it uses `curses` and Linux thermal paths.

The script also checks these external endpoints/configured values:

- Internet check: `https://www.google.com`
- Server check: `https://lycoris52.net/stats/`
- Expected GPU name: `RTX 5090`

If needed, edit those constants near the top of `dashboard.py`.

## Run

```bash
python dashboard.py
```

Press `q` to quit.

## Files

- `dashboard.py`: the dashboard application
- `requirements.txt`: notes that no third-party Python packages are required
