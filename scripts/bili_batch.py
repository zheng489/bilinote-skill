#!/usr/bin/env python3
"""
BiliNote Batch Runner — submit multiple videos, poll, save to Desktop.

Usage:
    python bili_batch.py

Edit the `videos` list below to customize which videos to process.
"""

import urllib.request, urllib.error, json, time, os, sys

BILI = "http://localhost:8483"
RESULTS = os.path.join(os.path.expanduser("~"), "Desktop")


def api_get(path):
    req = urllib.request.Request(f"{BILI}{path}")
    try:
        resp = urllib.request.urlopen(req, timeout=15)
        return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return {}
        return {"error": str(e)}
    except Exception as e:
        return {"error": str(e)}


def api_post(path, data):
    body = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(f"{BILI}{path}", data=body,
                                 headers={"Content-Type": "application/json"})
    try:
        resp = urllib.request.urlopen(req, timeout=30)
        return json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        return {"error": f"HTTP {e.code}: {e.read().decode()[:200]}"}
    except Exception as e:
        return {"error": str(e)}


# ============================================================
# EDIT THIS LIST — add your videos here
# Format: ("Description", "URL")
# ============================================================
videos = [
    ("Example video", "https://v.douyin.com/xxxxx/"),
]

print("=== BiliNote Batch Runner ===", flush=True)

# Health check
try:
    req = urllib.request.Request(f"{BILI}/")
    urllib.request.urlopen(req, timeout=10)
except urllib.error.HTTPError as e:
    if e.code == 404:
        print("BiliNote: running", flush=True)
    else:
        print(f"BiliNote error: {e.code}", flush=True)
        sys.exit(1)
except Exception as e:
    print(f"BiliNote error: {e}", flush=True)
    sys.exit(1)

# Submit
task_ids = {}
for name, url in videos:
    result = api_post("/api/generate_note", {
        "video_url": url, "platform": "douyin", "quality": "medium",
        "model_name": "deepseek-chat", "provider_id": "deepseek",
        "format": ["markdown"], "style": "", "extras": ""
    })
    tid = result.get("task_id")
    if tid:
        task_ids[name] = tid
        print(f"[OK] {name}: {tid}", flush=True)
    else:
        print(f"[FAIL] {name}: {result}", flush=True)

print(f"\nSubmitted {len(task_ids)} tasks", flush=True)

# Poll up to 10 min
completed = set()
for cycle in range(30):
    time.sleep(20)
    for name, tid in list(task_ids.items()):
        if name in completed:
            continue
        st = api_get(f"/api/task_status/{tid}")
        status = st.get("data", {}).get("status", "UNKNOWN")
        if status == "SUCCESS":
            md = st.get("data", {}).get("result", {}).get("markdown", "")
            if md:
                safe = name.replace("/", "_").replace("\\", "_")
                fpath = os.path.join(RESULTS, f"BiliNote_{safe}.md")
                with open(fpath, "w", encoding="utf-8") as f:
                    f.write(md)
                print(f"[DONE] {name} -> {fpath}", flush=True)
            completed.add(name)
        elif status == "FAILED":
            msg = st.get("data", {}).get("message", "?")
            print(f"[FAIL] {name}: {msg}", flush=True)
            completed.add(name)
    if len(completed) >= len(task_ids):
        break
    print(f"  Cycle {cycle+1}: {len(completed)}/{len(task_ids)} done", flush=True)

print(f"\n=== COMPLETE: {len(completed)} videos processed ===", flush=True)
