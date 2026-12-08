# Umbra Media Toolkit

[![Live Verified](https://img.shields.io/badge/Live%20Verified-4K%20Image%20%2B%202K%20Video-00C2A8)](https://yun.senapi.pro)
[![Zero GPU Canvas](https://img.shields.io/badge/Umbra%20Canvas-Free%20Zero--GPU-FF6B35)](https://huabu.senapi.pro)
[![Adapters](https://img.shields.io/badge/Works%20With-OpenClaw%20%28xiaobei%29%20%7C%20WorkBuddy%20%7C%20CLI-5B6CFF)](#quick-start-30-seconds)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)

**Single-key 4K commercial image & native 2K video toolkit** for **OpenClaw (`TeamWiseFlow/xiaobei`)**, **WorkBuddy**, and standalone Python CLI — paired with the free zero-GPU **[Umbra Infinite Canvas](https://huabu.senapi.pro)**.

> **中文简介**：一套零依赖（仅 `requests`）、零硬编码密钥的开源多模态工具包。用**单个按量付费 OpenAI 兼容密钥**（`SENAPI_API_KEY`）同时接管 **4K 商业级出图** 与 **原生 2K 10–15s 视频生成**，即插即用兼容 **OpenClaw / `xiaobei`**（替代阿里百炼 + 火山 + MiniMax 三套碎密钥）与 **WorkBuddy**，并配套免费零显卡浏览器端 **[Umbra 无限画布](https://huabu.senapi.pro)**。

---

## Live 4K Output Showcase (`gpt-image-2.6-sunburst-4k`)

All 4 visuals below were generated directly through this toolkit's verified `gpt-image-2.6-sunburst-4k` endpoint (zero Photoshop retouching on the 4K subjects):

| Commercial Still Before/After | Cubicle → Blue-Hour Editorial Desk | Neo-Chinese 4K Clean Negative Space | 3D Collectible Blind-Box Toy |
| :---: | :---: | :---: | :---: |
| <img src="./examples/perfume_4k_before_after.jpg" width="210" alt="4K Perfume Commercial Before After"/> | <img src="./examples/desk_4k_before_after.jpg" width="210" alt="Blue-Hour Desk Transformation"/> | <img src="./examples/neo_chinese_tea_4k.jpg" width="210" alt="Neo-Chinese 4K Tea Poster"/> | <img src="./examples/umbra_blindbox_3d_4k.jpg" width="210" alt="3D Collectible Blind-Box Toy"/> |

---

## Live-Verified Models Only (No Broken "Paper" Lists)

We probe upstream models continuously and **only ship endpoints that pass live end-to-end generation & download tests**:

| Capability | Live-Verified Model ID | Endpoint | Typical Latency | Key Reliability Notes |
| --- | --- | --- | --- | --- |
| **4K Commercial Stills** | `gpt-image-2.6-sunburst-4k` | `POST /v1/images/generations` | ~25–65s | Crisp `3:4` & `16:9` 4K stills; clean negative space & zero garbled glyphs |
| **Native 2K Video (10–15s)** | `MiniMax-H3-933-1440p-10-15s` | `POST /v1/videos` → `GET /v1/videos/{id}/content` | ~90–180s | Downloads via `/content` proxy (avoids upstream 502); supports T2V or public `http(s)` image URL |

> **Honest Probe Disclosure**: Models that timed out or returned upstream `503/400` in our latest probes (e.g., `seedream-5-0-pro`, `bytedance-seed/seed-tts-3-0`, `suno-v6-hq`) are intentionally excluded until upstream stability recovers.

---

## Repository Structure

```text
umbra-media-toolkit/
├── README.md
├── LICENSE                                   # MIT
├── requirements.txt                          # requests>=2.31.0
├── examples/                                 # Real 4K output showcase samples
├── packages/                                 # Ready-to-upload POSIX .zip skill bundles
│   ├── umbra-multimodel-4k-video-workbuddy-skill.zip
│   └── senapi-media-gen-openclaw-skill.zip
├── xiaobei_senapi_adapter/                   # Drop-in OpenClaw / xiaobei single-key skill
│   ├── README.md                             # 3-minute setup for TeamWiseFlow/xiaobei
│   ├── openclaw_provider_patch.example.json  # Provider snippet for ~/.openclaw/openclaw.json
│   └── senapi_media_skill/
│       ├── SKILL.md                          # OpenClaw AgentSkill manifest
│       └── senapi_media.py                   # 4K image + 2K video CLI
└── workbuddy_multimodel_skill/               # Drop-in WorkBuddy 4K/2K Skill
    ├── SKILL.md                              # WorkBuddy Skill specification
    └── senapi_quick_gen.py                   # Standalone 4K image & 2K video generator
```

---

## 1-Click Skill Packages (Ready to Import)

All `.zip` bundles are built with strict POSIX forward slashes (`/`), allowlisted text/code files only, and zero hardcoded secrets:

- **WorkBuddy / SkillHub Package**: [Download `umbra-multimodel-4k-video-workbuddy-skill.zip`](https://github.com/huanggaoxian343-crypto/umbra-media-toolkit/raw/main/packages/umbra-multimodel-4k-video-workbuddy-skill.zip)
- **OpenClaw (`TeamWiseFlow/xiaobei`) Package**: [Download `senapi-media-gen-openclaw-skill.zip`](https://github.com/huanggaoxian343-crypto/umbra-media-toolkit/raw/main/packages/senapi-media-gen-openclaw-skill.zip)

---

## Quick Start (30 Seconds)

### Option A — Free Zero-GPU Visual Canvas (No Code)

Want to drag nodes visually, compare multiple 4K drafts side-by-side, and wire stills straight into 2K video shots on a regular laptop?
- **Umbra Infinite Canvas**: [https://huabu.senapi.pro](https://huabu.senapi.pro)
- **Interactive Guide**: [https://huabu.senapi.pro/help/#tutorial](https://huabu.senapi.pro/help/#tutorial)

### Option B — CLI / WorkBuddy / OpenClaw (`xiaobei`)

1. **Install dependency**:
   ```bash
   pip install -r requirements.txt
   ```
2. **Create one pay-as-you-go API key** at [https://yun.senapi.pro](https://yun.senapi.pro) (select token group **`1-图片+视频全系`** so one key unlocks both 4K images and 2K videos).
3. **Export your key** (never commit secrets to Git):
   ```bash
   export SENAPI_API_KEY="sk-your-key-here"
   ```
4. **Generate a 4K image (`3:4` or `16:9`)**:
   ```bash
   python3 workbuddy_multimodel_skill/senapi_quick_gen.py image \
     --prompt "Exquisite neo-Chinese celadon porcelain teacup on wet dark inkstone with swirling emerald tea mist and golden-leaf mountain silhouettes, clean upper third negative space, ZERO text" \
     --ratio 3:4 \
     --out ./tea_4k.png
   ```
5. **Generate a native 2K 10s video**:
   ```bash
   python3 workbuddy_multimodel_skill/senapi_quick_gen.py video \
     --prompt "Cinematic tracking shot across a sunlit minimalist creator desk at rainy blue hour, warm amber lamp light, sharp 2K motion" \
     --duration 10 \
     --out ./desk_2k.mp4
   ```

---

## Using with `TeamWiseFlow/xiaobei` (OpenClaw OPC)

Replace 3 fragmented vendor keys (`AWK_API_KEY` + `MINIMAX_API_KEY` + `VOLC_SEEDANCE_API_KEY`) with a single `SENAPI_API_KEY` without modifying `xiaobei` core code:

```bash
mkdir -p ~/.openclaw/skills/senapi-media-gen
cp -r ./xiaobei_senapi_adapter/senapi_media_skill/* ~/.openclaw/skills/senapi-media-gen/
export SENAPI_API_KEY="sk-your-key-here"
```

Full setup instructions & `openclaw.json` provider patch: [`xiaobei_senapi_adapter/README.md`](./xiaobei_senapi_adapter/README.md).

---

## Security & Disclosure

- **Zero Hardcoded Secrets**: Every script reads `SENAPI_API_KEY` exclusively from environment variables.
- **Transparency**: Both [huabu.senapi.pro](https://huabu.senapi.pro) (free online canvas) and [yun.senapi.pro](https://yun.senapi.pro) (pay-as-you-go API hub) are maintained by our team. You can also point `SENAPI_BASE_URL` to any compatible OpenAI-format endpoint.
- **License**: Released under the [MIT License](./LICENSE).
