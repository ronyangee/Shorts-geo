#!/usr/bin/env bash
set -euo pipefail

echo "=== Atlas Shorts Setup ==="
if command -v apt-get >/dev/null 2>&1; then
  echo "[1/3] Checking system packages (ffmpeg, cairo, noto-cjk fonts)..."
  sudo apt-get update -qq
  sudo apt-get install -y -qq ffmpeg libcairo2-dev pkg-config python3-dev fonts-noto-cjk
fi

echo "[2/3] Installing Python dependencies..."
python3 -m pip install -r requirements.txt

echo "[3/3] Running engine self-tests..."
python3 -m unittest discover -s tests -v

echo "Setup complete! Try:"
echo "  python3 make.py sheet wa_secession_1933"
echo "  python3 make.py final wa_secession_1933"
