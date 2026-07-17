# BiliNote Skill — Hermes Agent Skill

BiliNote is a video-to-notes workflow for Hermes Agent. It connects to a local BiliNote backend service to download videos from Bilibili/Douyin/YouTube, extract transcripts, generate structured notes with AI, and save them to Obsidian.

## What it does

- Submit video URLs to BiliNote backend (localhost:8483) for note generation
- Poll tasks until completion
- Save generated markdown to Obsidian vault
- Batch-process multiple videos at once
- Video note format: TL;DR summary + [mm:ss] timestamps + key node quick-reference table

## Prerequisites

- Hermes Agent
- BiliNote backend running at `http://localhost:8483` (or configured port)
- Obsidian vault path configured

## Installation

Clone this repo into your Hermes profile's skills directory:

```bash
cd ~/.hermes/profiles/default/skills/
git clone https://github.com/郑zzzzzlh/bilinote-skill.git bilinote
```

Or symlink from wherever you cloned it.

## Skill Contents

| File | Description |
|------|-------------|
| `SKILL.md` | Main skill definition — loaded by Hermes on matching triggers |
| `scripts/bili_batch.py` | Batch submit video URLs, poll, and save markdown |
| `scripts/save_to_obsidian.py` | Map BiliNote output files to Obsidian paths and copy them |
| `references/bilinote-api-reference.md` | BiliNote REST API endpoint reference |

## Usage

The skill auto-triggers when you say things like:
- "帮我总结这个视频" / "生成视频笔记"
- "把这个B站视频做成攻略"
- "批处理这几个视频链接"
- "把视频笔记存到Obsidian"

## Note Format

Every generated note follows this structure:

```
TL;DR: [one-sentence summary]

## 步骤

1. [Step name] [mm:ss]
   - Detail...
2. ...

## 关键节点速查表

| 时间点 | 内容 |
|--------|------|
| mm:ss | Key point |
```

## License

MIT
