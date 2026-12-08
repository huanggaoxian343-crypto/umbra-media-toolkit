#!/usr/bin/env python3
"""Drop-in single-key 4K image & 2K video generator for OpenClaw / TeamWiseFlow/xiaobei.

Reads SENAPI_API_KEY from environment variables (zero hardcoded secrets).
Verified live models (token group: 1-图片+视频全系):
  - Image: gpt-image-2.6-sunburst-4k (POST /v1/images/generations)
  - Video: MiniMax-H3-933-1440p-10-15s (POST /v1/videos -> GET /v1/videos/{id}/content)
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import pathlib
import sys
import time
import requests

DEFAULT_BASE_URL = "https://yun.senapi.pro/v1"
IMAGE_MODEL = "gpt-image-2.6-sunburst-4k"
VIDEO_MODEL = "MiniMax-H3-933-1440p-10-15s"

RATIO_SIZE_MAP = {
    "3:4": "1024x1536",
    "16:9": "1536x1024",
    "1:1": "1024x1024",
    "9:16": "1024x1536",
    "4:3": "1536x1024",
}


def _get_auth() -> tuple[str, str]:
    api_key = os.environ.get("SENAPI_API_KEY", "").strip()
    if not api_key:
        raise SystemExit(
            "ERROR: SENAPI_API_KEY environment variable is not set.\n"
            "Create a pay-as-you-go token (group: 1-图片+视频全系) at https://yun.senapi.pro "
            "and run: export SENAPI_API_KEY='sk-...'"
        )
    base_url = os.environ.get("SENAPI_BASE_URL", DEFAULT_BASE_URL).rstrip("/")
    return api_key, base_url


def generate_image(prompt: str, ratio: str, out_path: pathlib.Path, model: str = IMAGE_MODEL) -> dict:
    api_key, base_url = _get_auth()
    size = RATIO_SIZE_MAP.get(ratio, "1024x1536")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": "senapi-media-gen/1.0",
    }
    payload = {
        "model": model,
        "prompt": prompt,
        "size": size,
        "aspect_ratio": ratio,
        "n": 1,
    }
    t0 = time.time()
    resp = requests.post(f"{base_url}/images/generations", headers=headers, json=payload, timeout=240)
    resp.raise_for_status()
    data = (resp.json().get("data") or [{}])[0]

    out_path.parent.mkdir(parents=True, exist_ok=True)
    if data.get("b64_json"):
        out_path.write_bytes(base64.b64decode(data["b64_json"]))
    elif data.get("url"):
        dl_headers = {"User-Agent": "senapi-media-gen/1.0"}
        if data["url"].startswith(base_url.split("/v1")[0]):
            dl_headers["Authorization"] = f"Bearer {api_key}"
        dl = requests.get(data["url"], headers=dl_headers, timeout=180)
        dl.raise_for_status()
        out_path.write_bytes(dl.content)
    else:
        raise RuntimeError(f"Unexpected image API response: {data}")

    return {
        "status": "ok",
        "type": "image",
        "model": model,
        "ratio": ratio,
        "output": str(out_path.resolve()),
        "bytes": out_path.stat().st_size,
        "elapsed_sec": round(time.time() - t0, 1),
    }


def generate_video(
    prompt: str,
    duration: int,
    out_path: pathlib.Path,
    image_url: str | None = None,
    model: str = VIDEO_MODEL,
    poll_timeout: int = 420,
) -> dict:
    api_key, base_url = _get_auth()
    if image_url and image_url.startswith("data:"):
        raise SystemExit(
            "ERROR: MiniMax-H3-933-1440p-10-15s does not accept base64 data: URIs. "
            "Provide a public http(s) URL or omit --image-url for T2V mode."
        )

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "User-Agent": "senapi-media-gen/1.0",
    }
    payload: dict = {
        "model": model,
        "prompt": prompt,
        "duration": duration,
    }
    if image_url:
        payload["images"] = [image_url]

    t0 = time.time()
    create_resp = requests.post(f"{base_url}/videos", headers=headers, json=payload, timeout=120)
    create_resp.raise_for_status()
    task_data = create_resp.json()
    task_id = task_data.get("id") or task_data.get("task_id")
    if not task_id:
        raise RuntimeError(f"Missing task id in response: {task_data}")

    status = str(task_data.get("status", "queued")).lower()
    while status not in {"completed", "succeeded", "success"}:
        if status in {"failed", "error", "cancelled"}:
            raise RuntimeError(f"Video task {task_id} failed: {task_data}")
        if time.time() - t0 > poll_timeout:
            raise TimeoutError(f"Video task {task_id} timed out after {poll_timeout}s (last status: {status})")
        time.sleep(8)
        poll_resp = requests.get(f"{base_url}/videos/{task_id}", headers=headers, timeout=60)
        poll_resp.raise_for_status()
        task_data = poll_resp.json()
        status = str(task_data.get("status", "")).lower()

    # Always download via /v1/videos/{task_id}/content to avoid upstream direct-link 502s
    content_url = f"{base_url}/videos/{task_id}/content"
    dl = requests.get(content_url, headers={"Authorization": f"Bearer {api_key}", "User-Agent": "senapi-media-gen/1.0"}, timeout=240)
    dl.raise_for_status()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(dl.content)

    return {
        "status": "ok",
        "type": "video",
        "model": model,
        "task_id": task_id,
        "duration": duration,
        "output": str(out_path.resolve()),
        "bytes": out_path.stat().st_size,
        "elapsed_sec": round(time.time() - t0, 1),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Single-key 4K Image & 2K Video CLI for OpenClaw / xiaobei")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_img = sub.add_parser("image", help="Generate a 4K image via gpt-image-2.6-sunburst-4k")
    p_img.add_argument("--prompt", required=True, help="Visual prompt")
    p_img.add_argument("--ratio", default="3:4", choices=list(RATIO_SIZE_MAP.keys()), help="Aspect ratio")
    p_img.add_argument("--model", default=IMAGE_MODEL)
    p_img.add_argument("--out", required=True, type=pathlib.Path)

    p_vid = sub.add_parser("video", help="Generate a native 2K video via MiniMax-H3-933-1440p-10-15s")
    p_vid.add_argument("--prompt", required=True, help="Cinematic video prompt")
    p_vid.add_argument("--duration", type=int, default=10, choices=[10, 15])
    p_vid.add_argument("--image-url", default=None, help="Optional public http(s) reference image URL")
    p_vid.add_argument("--model", default=VIDEO_MODEL)
    p_vid.add_argument("--out", required=True, type=pathlib.Path)

    args = parser.parse_args()
    if args.cmd == "image":
        res = generate_image(args.prompt, args.ratio, args.out, args.model)
    else:
        res = generate_video(args.prompt, args.duration, args.out, args.image_url, args.model)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
