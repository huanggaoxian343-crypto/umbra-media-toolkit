# OpenClaw / `TeamWiseFlow/xiaobei` 单密钥多模态适配器（SenAPI Edition）

> 面向正在部署 **`TeamWiseFlow/xiaobei`**（OpenClaw OPC 营销员工）的开发者与一人公司老板：
> 默认情况下，`xiaobei` 的 `awk-img-gen` 与 `aigc-video-gen` 需要分别申请并维护 **阿里百炼（`AWK_API_KEY`）+ 火山引擎（`VOLC_SEEDANCE_API_KEY`）+ MiniMax（`MINIMAX_API_KEY`）** 多套账号与密钥。
> 本适配器提供一个即插即用的 OpenClaw Skill（`senapi-media-gen`），用**单个按量付费密钥 `SENAPI_API_KEY`** 同时接管 **4K 精图** 与 **2K 10–15s 原生视频** 生成。

---

## 一、为什么适合 `xiaobei` / OpenClaw 玩家？

1. **零侵入兼容**：不改动 `xiaobei` 核心编排代码，只需把 `senapi_media_skill/` 复制到你的 OpenClaw skills 目录并设置环境变量即可生效。
2. **一钥通吃 4K 图 + 2K 视频**：在 [yun.senapi.pro](https://yun.senapi.pro) 创建令牌时选择 **`1-图片+视频全系`** 分组，按量计费、免多平台绑卡与包月浪费。
3. **直连可靠下载路径**：已内置踩坑修复——视频下载强制走 `https://yun.senapi.pro/v1/videos/{task_id}/content`（规避上游直链偶发 502），并自动拦截误传 base64 `data:` URI 给视频接口的 400 报错。
4. **配套零显卡可视化调试**：需要人工微调构图或给团队交付模板时，可直接打开免费无限画布 [huabu.senapi.pro](https://huabu.senapi.pro) 复用同一把密钥。

---

## 二、3 分钟安装部署

### 1. 复制 Skill 到 OpenClaw 工作区

```bash
# 将 senapi_media_skill 放入 OpenClaw / xiaobei 的 skills 目录
mkdir -p ~/.openclaw/skills/senapi-media-gen
cp -r ./senapi_media_skill/* ~/.openclaw/skills/senapi-media-gen/
pip install requests
```

### 2. 配置环境变量（严禁硬编码进仓库）

```bash
export SENAPI_API_KEY="sk-your-key-from-yun-senapi-pro"
# 可选：自定义接口地址，默认 https://yun.senapi.pro/v1
export SENAPI_BASE_URL="https://yun.senapi.pro/v1"
```

如果你希望同时把 `yun.senapi.pro` 注册为 OpenClaw 对话/推理 Provider，可参考 [`openclaw_provider_patch.example.json`](./openclaw_provider_patch.example.json) 合并进 `~/.openclaw/openclaw.json` 的 `models.providers` 节点。

### 3. 命令行冒烟测试（跑通即代表 Agent 可直接调用）

```bash
# 1) 生成一张小红书 3:4 竖版 4K 精图
python3 ~/.openclaw/skills/senapi-media-gen/senapi_media.py image \
  --prompt "Luxury minimalist glass perfume bottle on dark obsidian water with crystal water splash, golden light beam, ZERO text" \
  --ratio 3:4 \
  --out ./test_4k.png

# 2) 生成一段 2K 10秒原生动态视频
python3 ~/.openclaw/skills/senapi-media-gen/senapi_media.py video \
  --prompt "Cinematic slow camera push into a neon blue-hour creator workspace with soft rain on glass window, warm amber lamp glow" \
  --duration 10 \
  --out ./test_2k.mp4
```

---

## 三、合规与安全提醒（配合 `xiaobei` 使用必读）

- **国内平台风控红线**：配合 `xiaobei` 的小红书 / 公众号 / 企微工作流时，请坚持「优质 4K/2K 原创内容 + 企微 7×24 合规客服（`sales-cs`）」，**不要开启高频批量刷评论或主动私信陌生人**，避免账号风控。
- **密钥隔离**：生产环境请将 `SENAPI_API_KEY` 写入 `.env`（加入 `.gitignore`）或系统密钥管理，切勿提交到任何公开仓库或截图里。
