---
name: umbra-multimodel-4k-video
description: WorkBuddy multi-model media skill unlocking live-verified 4K commercial image generation (gpt-image-2.6-sunburst-4k) and native 2K 10-15s video generation (MiniMax-H3-933-1440p-10-15s) through one pay-as-you-go SENAPI_API_KEY, plus zero-GPU visual canvas companion (huabu.senapi.pro).
---

# WorkBuddy Multi-Model 4K Image & 2K Video Skill

Import this lightweight skill into **WorkBuddy** to unlock native **4K commercial stills** and **2K 10–15s dynamic video** directly inside your WorkBuddy chat workflow using a single OpenAI-compatible pay-as-you-go key.

## Setup (60 Seconds)

1. Get a single pay-as-you-go key at `https://yun.senapi.pro` (choose token group **`1-图片+视频全系`**).
2. Set the environment variable `SENAPI_API_KEY` in WorkBuddy's skill/environment settings (never paste your key into tracked files).
3. Need visual multi-node layout or before/after storyboard comparison? Open the free zero-GPU web canvas at `https://huabu.senapi.pro`.

## Usage

### Generate 4K Still Image (`3:4` Xiaohongshu / `16:9` Cover / `1:1`)

```bash
python3 senapi_quick_gen.py image \
  --prompt "Ultra-luxury commercial photography of a glass perfume bottle with frozen water splashes, golden bokeh, ZERO text" \
  --ratio 3:4 \
  --out ./out_4k.png
```

### Generate Native 2K Video (`10s` or `15s`)

```bash
python3 senapi_quick_gen.py video \
  --prompt "Smooth cinematic tracking shot across a sunlit desk with gentle steam rising from a celadon teacup, 2K sharp focus" \
  --duration 10 \
  --out ./out_2k.mp4
```

## Notes

- Only ships live-verified endpoints (`gpt-image-2.6-sunburst-4k` & `MiniMax-H3-933-1440p-10-15s`).
- For packaging this folder into a WorkBuddy `.zip`, use Python `zipfile` with POSIX forward slashes (`/`) and include only `SKILL.md` + `senapi_quick_gen.py`.
