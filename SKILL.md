---
name: bilinote
description: "Generate video notes from Bilibili/Douyin/YouTube via the local BiliNote backend — submit URLs, extract transcripts, generate structured markdown notes with AI, and save to Obsidian."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [windows]
metadata:
  hermes:
    tags: [video, notes, bilinote, bilibili, douyin, youtube, transcript, obsidian]
    related_skills: [food-guide, travel-guide]
---

# BiliNote Video Note Generator

Connect to your local BiliNote backend to download videos, extract transcripts, and generate structured markdown notes. Supports batch processing and Obsidian vault integration.

## Trigger Conditions

Load this skill when the user says:
- "帮我总结这个视频" / "生成视频笔记" / "做个视频攻略"
- "把这个B站/抖音视频做成指南"
- "批处理这几个视频链接"
- "把视频笔记存到Obsidian"
- "跑一下bilinote"

## Configuration

BiliNote backend is expected at: `http://localhost:8483`

Output paths in user's environment:
- Obsidian vault: `E:/obsidian/Obsidian Vault/`
- Desktop fallback: `C:/Users/郑/Desktop/`

## Phase 1: API Reference

### Health Check

```python
GET http://localhost:8483/
# Returns 404 on success (BiliNote uses 404 as "OK" signal)
```

### Submit Note Generation Task

```python
POST /api/generate_note
{
  "video_url": "https://...",
  "platform": "bilibili|douyin|youtube",
  "quality": "medium",
  "model_name": "deepseek-chat",
  "provider_id": "deepseek",
  "format": ["markdown"],
  "style": "",
  "extras": ""
}
# Returns: {"task_id": "uuid"}
```

### Check Task Status

```python
GET /api/task_status/{task_id}
# Returns: {"data": {"status": "PENDING|RUNNING|SUCCESS|FAILED", "result": {"markdown": "..."}}}
```

## Phase 2: Single Video Processing

```python
import urllib.request, urllib.error, json, time

BILI = "http://localhost:8483"

# Submit
body = json.dumps({"video_url": url, "platform": "bilibili",
                   "quality": "medium", "model_name": "deepseek-chat",
                   "provider_id": "deepseek", "format": ["markdown"],
                   "style": "", "extras": ""}).encode("utf-8")
req = urllib.request.Request(f"{BILI}/api/generate_note", data=body,
    headers={"Content-Type": "application/json"})
resp = urllib.request.urlopen(req, timeout=30)
task_id = json.loads(resp.read().decode()).get("task_id")

# Poll
for _ in range(30):
    time.sleep(20)
    st = json.loads(urllib.request.urlopen(
        urllib.request.Request(f"{BILI}/api/task_status/{task_id}"),
        timeout=15).read().decode())
    status = st.get("data", {}).get("status")
    if status == "SUCCESS":
        md = st["data"]["result"]["markdown"]
        # Save to Obsidian or Desktop
        break
```

## Phase 3: Batch Processing

Use `scripts/bili_batch.py` for batch submission and polling up to 10 minutes. The script:

1. Defines a list of (name, url) tuples
2. Submits each via `POST /api/generate_note`
3. Polls every 20 seconds
4. Saves completed markdowns to Desktop

### Add new videos for batch:

Edit the `videos` list in `scripts/bili_batch.py`:

```python
videos = [
    ("描述1", "https://v.douyin.com/xxx/"),
    ("描述2", "https://www.bilibili.com/video/BVxxx"),
    ...
]
```

## Phase 4: Save to Obsidian

Use `scripts/save_to_obsidian.py` to:

1. Read generated markdown from `D:/BiliNote/backend/note_results/`
2. Fix source link headers
3. Save to `E:/obsidian/Obsidian Vault/` under structured paths

### Add new mappings:

Edit the `videos` list in `scripts/save_to_obsidian.py`:

```python
videos = [
    ("file-uuid", None, "视频分析/分类/文件名.md"),
    ...
]
```

## Phase 5: Note Format Standard

Every generated note should follow this structure:

```markdown
> TL;DR: [one-sentence summary]

## 步骤

### 1. [Step name] [mm:ss]
- Detail...

### 2. [Step name] [mm:ss]
- Detail...

...

## 关键节点速查表

| 时间点 | 内容 |
|--------|------|
| mm:ss | Key point |
| mm:ss | Key point |
```

## Pitfalls

- **Health check returns 404**: BiliNote uses HTTP 404 as a success signal. This is intentional — don't treat it as a failure.
- **Poll timeout**: Each poll cycle is 20s. A single video typically takes 1-3 minutes. The batch script runs up to 10 minutes (30 cycles).
- **DeepSeek API key**: Stored in BiliNote's SQLite DB at `D:/BiliNote/backend/bili_note.db`. Run `update_bilinote_key.py` if key changes.
- **Task fails silently**: Check `bilinote.log` at `D:/BiliNote/backend/bilinote.log` for error details.
- **Chinese paths**: All paths may contain Chinese characters. Use `encoding="utf-8"` when reading/writing files.

## Reference

See `references/bilinote-api-reference.md` for the complete API endpoint reference.
