#!/usr/bin/env bash
# Gerçek ekranlı Türkçe reklam videosunu üretir: reklam-tr-ekranlarla.mp4 (Playwright, ffmpeg, python3 + numpy gerekir)
set -euo pipefail
cd "$(dirname "$0")"
python3 ses.py
node render-ekran.js
ffmpeg -loglevel error -y -i reklam-tr-sessiz.mp4 -i ses.wav -c:v copy -c:a aac -b:a 192k -shortest reklam-tr-ekranlarla.mp4
