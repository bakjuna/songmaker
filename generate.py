"""ACE-Step 1.5 REST API를 통해 음악을 생성하는 스크립트."""

import json
import shutil
import sys
import time
from pathlib import Path

import requests

API_BASE = "http://127.0.0.1:8001"
POLL_INTERVAL = 3  # seconds


def wait_for_server(timeout: int = 30) -> bool:
    """API 서버가 준비될 때까지 대기."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            r = requests.get(f"{API_BASE}/health", timeout=2)
            if r.status_code == 200:
                return True
        except requests.ConnectionError:
            pass
        time.sleep(1)
    return False


def generate(song_dir: Path) -> Path | None:
    prompt = (song_dir / "prompt.txt").read_text().strip()
    lyrics = (song_dir / "lyrics.txt").read_text().strip()

    print(f"Caption: {prompt[:80]}...")
    print(f"Lyrics: {len(lyrics)} chars")

    # 생성 요청
    payload = {
        "prompt": prompt,
        "lyrics": lyrics,
        "audio_duration": 120,
        "audio_format": "wav",
        "vocal_language": "ko",
        "thinking": True,
        "use_cot_caption": True,
        "use_cot_language": True,
        "inference_steps": 8,
        "guidance_scale": 7.0,
        "batch_size": 1,
    }

    print("\nSubmitting generation task...")
    r = requests.post(f"{API_BASE}/release_task", json=payload)
    r.raise_for_status()
    resp = r.json()

    task_id = resp["data"]["task_id"]
    print(f"Task ID: {task_id}")
    print(f"Queue position: {resp['data'].get('queue_position', '?')}")

    # 결과 폴링
    print("\nWaiting for generation...")
    while True:
        time.sleep(POLL_INTERVAL)
        r = requests.post(
            f"{API_BASE}/query_result",
            json={"task_id_list": [task_id]},
        )
        r.raise_for_status()
        results = r.json()["data"]

        if not results:
            print("  polling...")
            continue

        task = results[0]
        status = task.get("status", 0)
        progress = task.get("progress_text", "")

        if progress:
            print(f"  {progress}")

        # status: 0=queued, 1=running, 2=completed/failed
        if status < 2:
            continue

        # 완료
        result_str = task.get("result", "")
        if not result_str:
            print("ERROR: Empty result")
            return None

        result_data = json.loads(result_str) if isinstance(result_str, str) else result_str
        if not result_data:
            print("ERROR: No result data")
            return None

        item = result_data[0]
        if item.get("error"):
            print(f"ERROR: {item['error']}")
            return None

        audio_path = item.get("file", "")
        if not audio_path:
            print("ERROR: No audio file in result")
            return None

        # 오디오 다운로드
        print(f"\nDownloading audio...")
        if audio_path.startswith("/") or audio_path.startswith("\\"):
            # 로컬 파일 경로인 경우 직접 복사
            src = Path(audio_path)
            if src.exists():
                output = song_dir / f"output{src.suffix}"
                shutil.copy2(src, output)
                print(f"Saved: {output}")
                return output

        # URL 경로인 경우 API를 통해 다운로드
        audio_url = f"{API_BASE}/v1/audio?path={audio_path}"
        r = requests.get(audio_url)
        r.raise_for_status()

        suffix = Path(audio_path).suffix or ".wav"
        output = song_dir / f"output{suffix}"
        output.write_bytes(r.content)
        print(f"Saved: {output}")
        return output


def main():
    song_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("songs/junha_anthem")
    song_dir = Path(song_dir).resolve()

    if not (song_dir / "prompt.txt").exists():
        print(f"ERROR: {song_dir}/prompt.txt not found")
        sys.exit(1)
    if not (song_dir / "lyrics.txt").exists():
        print(f"ERROR: {song_dir}/lyrics.txt not found")
        sys.exit(1)

    print("Connecting to ACE-Step API server...")
    if not wait_for_server():
        print("ERROR: API server not responding at", API_BASE)
        print("Start it first with: mise run api")
        sys.exit(1)
    print("Connected!\n")

    result = generate(song_dir)
    if result:
        print(f"\nDone! Output: {result}")
    else:
        print("\nGeneration failed.")
        sys.exit(1)


if __name__ == "__main__":
    main()
