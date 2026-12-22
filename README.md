# geo-shorts (Remotion YouTube Shorts)

Map-based Korean YouTube Shorts production project built with **Remotion + React + TypeScript**.

## Setup

```bash
npm install
```

Make sure `ffmpeg` is installed locally if you want to mux narration/BGM `.wav` files into final `.mp4` renders.

## Preview & Render

```bash
# Open interactive Remotion Studio
npx remotion studio

# Render a specific composition (example: ep-035 Japan 50Hz/60Hz grid divide)
npx remotion render src/index.ts JapanGridDivideEp035 out/ep035_video.mp4 --concurrency=2

# Mux narration + BGM
ffmpeg -y -i out/ep035_video.mp4 -i episodes/ep-035/narration_v3_with_bgm.wav \
  -c:v copy -c:a aac -b:a 192k -shortest out/ep035_master.mp4
```

## Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit: geo-shorts Remotion project"
git branch -M main
git remote add origin https://github.com/<YOUR_ID>/<YOUR_REPO>.git
git push -u origin main
```
