#!/usr/bin/env python3
"""Zero-secret WorkBuddy multi-model CLI for 4K images & native 2K videos.

Requires environment variable SENAPI_API_KEY (token group: 1-图片+视频全系).
Optional: SENAPI_BASE_URL (default: https://yun.senapi.pro/v1).
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import pathlib
import time
import requests

BASE_URL = os.environ.get("SENAPI_BASE_URL", "https://yun.senapi.pro/v1").rstrip("/")
IMAGE_MODEL = "gpt-image-2.6-sunburst-4k"
VIDEO_MODEL = "MiniMax-H3-933-1440p-10-15s"
SIZE_BY_RATIO = {
    "3:4": "1024x1536",
    "16:9": "1536x1024",
    "1:1": "1024x1024",
    "9:16": "1024x1536",
    "4:3": "1536x1024",
}


def _require_key() -> str:
    key = os.environ.get("SENAPI_API_KEY", "").strip()
    if not key:
        raise SystemExit(
            "Missing SENAPI_API_KEY. Get a pay-as-you-go key (group: 1-图片+视频全系) "
            "at https://yun.senapi.pro and set export SENAPI_API_KEY='sk-...'"
        )
    return key


def run_image(prompt: str, ratio: str, out: pathlib.Path) -> dict:
    key = _require_key()
    t0 = time.time()
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "workbuddy-senapi/1.0"}
    resp = requests.post(
        f"{BASE_URL}/images/generations",
        headers=headers,
        json={"model": IMAGE_MODEL, "prompt": prompt, "size": SIZE_BY_RATIO[ratio], "aspect_ratio": ratio, "n": 1},
        timeout=240,
    )
    resp.raise_for_status()
    item = (resp.json().get("data") or [{}])[0]
    out.parent.mkdir(parents=True, exist_ok=True)
    if item.get("b64_json"):
        out.write_bytes(base64.b64decode(item["b64_json"]))
    elif item.get("url"):
        dl_h = {"User-Agent": "workbuddy-senapi/1.0"}
        if item["url"].startswith(BASE_URL.split("/v1")[0]):
            dl_h["Authorization"] = f"Bearer {key}"
        dl = requests.get(item["url"], headers=dl_h, timeout=180)
        dl.raise_for_status()
        out.write_bytes(dl.content)
    else:
        raise RuntimeError(f"Unexpected image response: {item}")
    return {"ok": True, "model": IMAGE_MODEL, "out": str(out.resolve()), "bytes": out.stat().st_size, "sec": round(time.time() - t0, 1)}


def run_video(prompt: str, duration: int, out: pathlib.Path, image_url: str | None = None) -> dict:
    key = _require_key()
    if image_url and image_url.startswith("data:"):
        raise SystemExit("ERROR: --image-url must be a public http(s) URL (base64 data: URI is rejected).")
    t0 = time.time()
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "workbuddy-senapi/1.0"}
    body: dict = {"model": VIDEO_MODEL, "prompt": prompt, "duration": duration}
    if image_url:
        body["images"] = [image_url]
    r = requests.post(f"{BASE_URL}/videos", headers=headers, json=body, timeout=120)
    r.raise_for_status()
    task = r.json()
    task_id = task.get("id") or task.get("task_id")
    if not task_id:
        raise RuntimeError(f"No task id returned: {task}")
    st = str(task.get("status", "queued")).lower()
    while st not in {"completed", "succeeded", "success"}:
        if st in {"failed", "error", "cancelled"}:
            raise RuntimeError(f"Video task failed: {task}")
        if time.time() - t0 > 420:
            raise TimeoutError(f"Timed out polling {task_id} (status={st})")
        time.sleep(8)
        pr = requests.get(f"{BASE_URL}/videos/{task_id}", headers=headers, timeout=60)
        pr.raise_for_status()
        task = pr.json()
        st = str(task.get("status", "")).lower()
    dl = requests.get(f"{BASE_URL}/videos/{task_id}/content", headers={"Authorization": f"Bearer {key}", "User-Agent": "workbuddy-senapi/1.0"}, timeout=240)
    dl.raise_for_status()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(dl.content)
    return {"ok": True, "model": VIDEO_MODEL, "task_id": task_id, "out": str(out.resolve()), "bytes": out.stat().st_size, "sec": round(time.time() - t0, 1)}


def main() -> None:
    p = argparse.ArgumentParser(description="WorkBuddy 4K Image & 2K Video CLI")
    sub = p.add_subparsers(dest="cmd", required=True)
    pi = sub.add_parser("image")
    pi.add_argument("--prompt", required=True)
    pi.add_argument("--ratio", default="3:4", choices=list(SIZE_BY_RATIO.keys()))
    pi.add_argument("--out", required=True, type=pathlib.Path)

    pv = sub.add_parser("video")
    pv.add_argument("--prompt", required=True)
    pv.add_argument("--duration", type=int, default=10, choices=[10, 15])
    pv.add_argument("--image-url", default=None)
    pv.add_argument("--out", required=True, type=pathlib.Path)

    args = p.parse_args()
    res = run_image(args.prompt, args.ratio, args.out) if args.cmd == "image" else run_video(args.prompt, args.duration, args.out, args.image_url)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
