---
name: senapi-media-gen
description: Unified single-key 4K commercial image (gpt-image-2.6-sunburst-4k) and native 2K video (MiniMax-H3-933-1440p-10-15s) generator for OpenClaw / xiaobei agents via https://yun.senapi.pro/v1. Replaces multi-vendor image/video keys with one pay-as-you-go SENAPI_API_KEY.
---

# `senapi-media-gen` (OpenClaw / `xiaobei` Drop-in Media Skill)

Use this skill whenever an OpenClaw / `xiaobei` marketing or content crew needs high-contrast **4K stills** (e.g., Xiaohongshu `3:4` vertical covers, `16:9` thumbnails) or **native 2K 10–15s video clips** without juggling multiple vendor API keys.

## Prerequisites

- Environment variable `SENAPI_API_KEY` must be set (token created under group `1-图片+视频全系` at `https://yun.senapi.pro`).
- Python 3.9+ with `requests`.

## Commands

### 1. Generate a 4K Image

```bash
python3 senapi_media.py image \
  --prompt "<detailed visual prompt; end with ZERO text, ZERO watermarks when leaving room for clean typography>" \
  --ratio 3:4 \
  --out ./output_4k.png
```

Supported `--ratio` values: `3:4` (`1024x1536`, Xiaohongshu), `16:9` (`1536x1024`, YouTube/Bilibili), `1:1` (`1024x1024`), `9:16` (`1024x1536`, Shorts/Reels).

### 2. Generate a Native 2K Video (10s or 15s)

```bash
python3 senapi_media.py video \
  --prompt "<cinematic shot description with camera movement and lighting>" \
  --duration 10 \
  --out ./output_2k.mp4
```

Optional: pass `--image-url "https://..."` for I2V mode (**must be a public HTTP/HTTPS URL** — base64 `data:` URIs are rejected by the video endpoint).

## Reliability Notes

- Video files are downloaded strictly via `GET {SENAPI_BASE_URL}/videos/{task_id}/content` with Bearer auth to avoid upstream proxy `502` failures.
- Never print or persist `SENAPI_API_KEY` into logs, markdown posts, or git commits.
