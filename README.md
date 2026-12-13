# VideoFlow MCP & Video-to-Prompt Cookbook

Open-source **FFmpeg shot-splitting scripts**, a **4-layer video-to-prompt JSON Schema**, and **remote HTTP MCP / JSON-RPC client examples** for turning reference videos into structured prompts with [VideoFlow](https://videoflow.cc/zh/landing).

> **中文简介**：面向 **视频反推提示词**（Video-to-Prompt）与 **AI 视频分析** 的开源工程示例库，包含可直接运行的 FFmpeg 镜头切分脚本、四层结构化 JSON Schema，以及 VideoFlow 远程 HTTP MCP（`https://videoflow.cc/api/mcp`）的 Python 调用示例。

## What's Inside

| Path | Description |
| --- | --- |
| [`scripts/ffmpeg_scene_split.py`](scripts/ffmpeg_scene_split.py) | Deterministic FFmpeg scene-cut detection, minimum-gap merging, and shot-interval export (`JSON`). |
| [`schemas/four_layer_prompt_schema.json`](schemas/four_layer_prompt_schema.json) | Model-agnostic 4-layer JSON Schema (`meta`, `assets`, `shots`, `segments`). |
| [`examples/mcp_client_example.py`](examples/mcp_client_example.py) | Minimal Python JSON-RPC client calling `get_quota`, `analyze_video`, and `get_analysis` against VideoFlow's remote HTTP MCP endpoint. |

## Core VideoFlow Links

- **Main Workbench（反推工具首页）**: https://videoflow.cc/zh/landing
- **AI Video Analysis（AI 视频分析）**: https://videoflow.cc/zh/ai-video-analysis
- **Developer Docs（API 与 MCP 文档）**: https://videoflow.cc/zh/developers
- **Remote HTTP MCP Endpoint**: `https://videoflow.cc/api/mcp`
- **Public Documentation**: https://videoflow.gitbook.io/videoflow-docs/

## Quick Start

### 1. Local FFmpeg Shot Splitting

```bash
python scripts/ffmpeg_scene_split.py input.mp4 --threshold 0.32 --min-gap 0.6 --out shots.json
```

Requires `ffmpeg` and `ffprobe` in `PATH`.

### 2. Call VideoFlow Remote HTTP MCP

```bash
export VIDEOFLOW_API_KEY="your_api_key"
python examples/mcp_client_example.py --quota-only
python examples/mcp_client_example.py --url "https://example.com/public-video"
```

### Available MCP Tools

| Tool | Parameters | Purpose |
| --- | --- | --- |
| `get_quota` | *(none)* | Check remaining credit seconds shared with web |
| `create_video_upload` | `filename`, `size_bytes` | Create a presigned PUT upload URL for local files |
| `analyze_video` | `url` or `upload_key`, optional `title`/`dims` | Create an async video analysis job |
| `analyze_videos` | `items` (up to 8) | Submit a batch of analysis jobs |
| `get_analysis` | `id` | Fetch job status, structured result, and error code |
| `get_video_link` | `id`, `mode=play\|download` | Get temporary processed MP4 link |
| `list_analyses` | `limit`, `cursor`, `status` | Paginate historical analysis jobs |
| `get_capabilities` | *(none)* | Query supported site capabilities |
| `list_usage` | `limit`, `cursor`, `type` | Read usage ledger |
| `retry_analysis` | `id` | Retry a failed job |
| `cancel_analysis` | `id` | Cancel an unfinished job |

## Honest Boundaries

- Supports local MP4 / MOV / WebM files up to **500 MB** and **10 minutes**, or publicly accessible video share links.
- Private, DRM-protected, or login-gated links cannot be fetched remotely and require local upload.
- Video-to-prompt extracts shot boundaries, camera language, action, and narrative structure for learning and creative adaptation; it does not guarantee pixel-identical frame-by-frame reproduction in downstream video generators.

## License

MIT — see [LICENSE](LICENSE).
