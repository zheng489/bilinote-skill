# BiliNote REST API Reference

## Base URL

```
http://localhost:8483
```

## Endpoints

### Health Check

```
GET /
```

Returns HTTP 404 on success (intentional — BiliNote uses 404 as healthy signal).

### Generate Note

```
POST /api/generate_note
```

**Request body:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `video_url` | string | yes | URL of the video to process |
| `platform` | string | yes | One of: `bilibili`, `douyin`, `youtube`, `kuaishou`, `tiktok`, `local` |
| `quality` | string | no | `low`, `medium`, `high` (default: `medium`) |
| `model_name` | string | no | AI model (default: `deepseek-chat`) |
| `provider_id` | string | no | Provider ID (default: `deepseek`) |
| `format` | array | no | Output formats, e.g. `["markdown"]` |
| `style` | string | no | Style guidance for note generation |
| `extras` | string | no | Extra instructions |

**Response:**

```json
{
  "task_id": "01830793-efbe-43fc-910c-ef7280525d2d"
}
```

### Check Task Status

```
GET /api/task_status/{task_id}
```

**Response (pending/running):**

```json
{
  "data": {
    "status": "PENDING"
  }
}
```

**Response (success):**

```json
{
  "data": {
    "status": "SUCCESS",
    "result": {
      "markdown": "..."
    }
  }
}
```

**Response (failed):**

```json
{
  "data": {
    "status": "FAILED",
    "message": "error description"
  }
}
```

## Output Files

Generated files are stored at:

```
D:/BiliNote/backend/note_results/
├── {task_id}.json                  # Task metadata
├── {task_id}.status.json           # Status info
├── {task_id}_audio.json            # Audio processing info
├── {task_id}_transcript.json       # Full transcript
├── {task_id}_markdown.status.json  # Markdown generation status
└── {task_id}_markdown.md           # Final markdown output
```

## Error Log

```
D:/BiliNote/backend/bilinote.log
```

## Database

```
D:/BiliNote/backend/bili_note.db
```

Contains provider configurations and task records.
