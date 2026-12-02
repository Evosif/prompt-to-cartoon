#!/usr/bin/env bash
# Encode frames + mix -> mp4 with ONE linear loudness gain (~-14 LUFS) + -1 dBFS peak limiter, then QA.
# Usage: bash finish.sh "Title Of Short"
set -e
T="${1:-short}"
F="out/${T// /-}.mp4"
mkdir -p out

# Measure integrated loudness of mix_raw.wav and compute ONE linear gain to hit -14.0 LUFS
LUFS=$(LC_ALL=C ffmpeg -i mix_raw.wav -af ebur128 -f null - 2>&1 | awk '/I:/ {val=$2} END {print val}')
GAIN=$(LC_ALL=C awk -v i="$LUFS" 'BEGIN { printf "%.2f", -14.0 - i }')
echo "Measured mix_raw.wav I=${LUFS} LUFS -> applying ONE linear gain ${GAIN} dB + -1 dBFS peak limiter"

# One linear gain + -1 dBFS peak limiter (0.8913) — NO dynamic compression / loudnorm!
ffmpeg -v error -y -i mix_raw.wav -af "volume=${GAIN}dB,alimiter=limit=0.891:attack=5:release=50:level=disabled" -ar 48000 -ac 2 mix.wav

# Encode H.264 CRF 17 + AAC 192k
ffmpeg -v error -y -framerate 30 -i frames/f%04d.jpg -i mix.wav \
  -map 0:v:0 -map 1:a:0 -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest -movflags +faststart "$F"

ffprobe -v error -show_entries format=duration -show_entries stream=width,height,r_frame_rate -of compact "$F"
echo "--- QA (empty = no black/frozen spans)"
ffmpeg -i "$F" -vf "freezedetect=n=0.0005:d=0.4,blackdetect=d=0.05" -an -f null - 2>&1 | grep -E "freeze_start|black_start" || true
ffmpeg -i "$F" -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1
ffmpeg -v error -y -i "$F" -vf "fps=1,scale=216:-1,tile=7x5" -frames:v 1 out/qa_sheet.jpg
echo "$F"
