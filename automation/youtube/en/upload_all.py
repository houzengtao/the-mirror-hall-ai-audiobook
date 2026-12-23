"""全自動上傳英文版《Mirror Hall》有聲書視頻到 YouTube「Book」頻道。

用法：
    python upload_all.py --check    # 只驗證授權與頻道，不上傳
    python upload_all.py            # 按 chapters.csv 依序上傳，斷點續傳

碰到頻道每日上限或 API 配額用盡即停止；改天再跑同一支腳本，只補沒傳完的。
"""

import csv
import json
import os
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

HERE = Path(__file__).parent
CLIENT_SECRETS = HERE / "client_secrets.json"
TOKEN_FILE = HERE / "token.json"
STATE_FILE = HERE / "upload_state.json"
CSV_FILE = HERE / "chapters.csv"

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
]
EXPECTED_CHANNEL = "Book"      # 設為 None 可跳過頻道校驗
PLAYLIST_TITLE = "Mirror Hall"
PRIVACY = "unlisted"           # 先不公開，之後到 YouTube Studio 一鍵轉 public
CATEGORY_ID = "27"             # 教育
LANGUAGE = "en"
TAGS = ["Mirror Hall", "audiobook", "novel", "full audiobook", "fiction"]
CHUNK_SIZE = 8 * 1024 * 1024
SLEEP_BETWEEN = 5
CHROME_CANDIDATES = [
    os.environ.get("CHROME_PATH", ""),
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    str(Path(os.environ.get("LOCALAPPDATA", "")) / "Google/Chrome/Application/chrome.exe"),
]


def find_chrome():
    for path in CHROME_CANDIDATES:
        if path and Path(path).is_file():
            return path
    return None


class ChromeBrowser(webbrowser.BaseBrowser):
    """直接用 Chrome 執行檔開啟授權頁，跳過系統預設瀏覽器（Edge）。"""

    def __init__(self, exe):
        super().__init__("chrome-exe")
        self.exe = exe

    def open(self, url, new=0, autoraise=True):
        subprocess.Popen([self.exe, "--new-window", url])
        return True


def register_chrome():
    exe = find_chrome()
    if not exe:
        return False
    webbrowser.register("chrome-exe", None, ChromeBrowser(exe), preferred=True)
    return True


def youtube_client():
    creds = None
    if TOKEN_FILE.exists():
        creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)
    if not creds or not creds.valid:
        if creds and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as err:
                # 測試模式下 refresh_token 7 天失效，直接重跑一次瀏覽器授權
                print(f"既有憑證無法刷新（{err}），重新授權…")
                creds = None
        if not creds or not creds.valid:
            use_chrome = register_chrome()
            print("已改用 Chrome 開啟授權頁；請選你的帳號，再選頻道「Book」。"
                  if use_chrome else
                  "找不到 Chrome，改用系統預設瀏覽器——請手動把網址貼進 Chrome。")
            flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT_SECRETS), SCOPES)
            creds = flow.run_local_server(
                port=0,
                browser="chrome-exe" if use_chrome else None,
                authorization_prompt_message="若 Chrome 沒有自動跳出，請複製這行到 Chrome 開啟：\n{url}",
                prompt="select_account",   # 每次都強迫選帳號，避免連到別人的 Google 帳號
            )
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")
    return build("youtube", "v3", credentials=creds)


def load_state():
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {"channel": None, "playlist_id": None, "done": {}, "failed": {}, "in_progress": None}


def save_state(state):
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def verify_channel(yt, state):
    """確認這個 token 上傳到的就是讀書頻道，否則拒絕執行。"""
    items = yt.channels().list(part="snippet", mine=True).execute().get("items", [])
    if not items:
        raise SystemExit("授權成功但讀不到頻道，請刪除 token.json 後重跑。")
    names = [i["snippet"]["title"] for i in items]
    state["channel"] = names
    save_state(state)
    if EXPECTED_CHANNEL and EXPECTED_CHANNEL not in names:
        raise SystemExit(
            f"目前授權的頻道是 {names}，不是「{EXPECTED_CHANNEL}」。\n"
            f"請刪除 {TOKEN_FILE} 再跑一次，在瀏覽器同意畫面裡改用{EXPECTED_CHANNEL}頻道。"
        )
    print(f"頻道校驗通過：{names}")
    return items[0]


def get_or_create_playlist(yt, state):
    if state.get("playlist_id"):
        return state["playlist_id"]
    resp = yt.playlists().insert(
        part="snippet,status",
        body={
            "snippet": {"title": PLAYLIST_TITLE, "defaultLanguage": LANGUAGE},
            "status": {"privacyStatus": PRIVACY},
        },
    ).execute()
    state["playlist_id"] = resp["id"]
    save_state(state)
    print(f"已建立播放清單「{PLAYLIST_TITLE}」：{resp['id']}")
    return resp["id"]


def read_rows():
    with CSV_FILE.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def upload_video(yt, row):
    media = MediaFileUpload(row["file"], chunksize=CHUNK_SIZE, mimetype="video/*", resumable=True)
    body = {
        "snippet": {
            "title": row["title"][:100],
            "description": row["description"],
            "tags": TAGS,
            "categoryId": CATEGORY_ID,
            "defaultLanguage": LANGUAGE,
            "defaultAudioLanguage": LANGUAGE,
        },
        "status": {
            "privacyStatus": PRIVACY,
            "selfDeclaredMadeForKids": False,
        },
    }
    request = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    started = time.time()
    while response is None:
        status, response = request.next_chunk(num_retries=3)
        if status:
            done_mb = os.path.getsize(row["file"]) * status.progress() / 1e6
            speed = done_mb / max(time.time() - started, 1)
            print(f"  上傳中 {int(status.progress() * 100)}%  ({done_mb:.0f}MB, {speed:.1f}MB/s)", flush=True)
    return response["id"]


def add_to_playlist(yt, playlist_id, video_id, position):
    yt.playlistItems().insert(
        part="snippet",
        body={
            "snippet": {
                "playlistId": playlist_id,
                "resourceId": {"kind": "youtube#video", "videoId": video_id},
                "position": position,
            }
        },
    ).execute()


def error_reason(err):
    try:
        payload = json.loads(err.body)
        return payload["error"]["errors"][0].get("reason", "")
    except Exception:
        return ""


def main():
    if not CSV_FILE.exists():
        raise SystemExit(f"找不到 {CSV_FILE}，先跑 python make_chapters.py")

    yt = youtube_client()
    state = load_state()
    verify_channel(yt, state)

    rows = read_rows()
    pending = [r for r in rows if r["file"] not in state["done"]]
    print(f"共 {len(rows)} 集，已完成 {len(state['done'])} 集，本次待傳 {len(pending)} 集")

    if state.get("in_progress"):
        print(f"⚠ 上次中斷在「{Path(state['in_progress']).name}」，若 YouTube Studio 裡有半截影片請先手動刪除。")

    playlist_id = get_or_create_playlist(yt, state)
    limit_hit = False

    for i, row in enumerate(pending, 1):
        key = row["file"]
        print(f"[{i}/{len(pending)}] {row['title']}")
        if not os.path.exists(key):
            print("  找不到檔案，跳過")
            state["failed"][key] = "file not found"
            save_state(state)
            continue
        state["in_progress"] = key
        save_state(state)
        try:
            video_id = upload_video(yt, row)
            state["done"][key] = video_id          # 先落盤，避免後續步驟掛掉造成重傳
            save_state(state)
            add_to_playlist(yt, playlist_id, video_id, len(state["done"]) - 1)
            state["in_progress"] = None
            save_state(state)
            print(f"  完成 https://youtu.be/{video_id}", flush=True)
            time.sleep(SLEEP_BETWEEN)
        except HttpError as err:
            state["in_progress"] = None
            state["failed"][key] = f"{err.resp.status} {error_reason(err) or err}"
            save_state(state)
            reason = error_reason(err)
            print(f"  失敗：HTTP {err.resp.status} {reason or err}")
            if err.resp.status in (403, 429) or "quotaExceeded" in reason or "Limit" in reason:
                print("  觸及頻道每日上限或 API 配額，本次到此為止。改天再跑同一支腳本即可續傳。")
                print("  這是「每日上傳次數」上限，同一個 Google Cloud 專案下所有頻道共用；太平洋時間午夜重置。")
                limit_hit = True
                break
            time.sleep(15)
        except KeyboardInterrupt:
            print("\n手動中斷，進度已存檔，直接重跑即可續傳。")
            return
        except OSError as err:
            state["in_progress"] = None
            state["failed"][key] = f"network: {err}"
            save_state(state)
            print(f"  網路中斷：{err}，15 秒後下一集")
            time.sleep(15)

    print(f"\n本次結束。累計完成 {len(state['done'])}/{len(rows)}，失敗 {len(state['failed'])} 集。")
    if limit_hit or state["failed"]:
        print("重跑指令：python upload_all.py   （只補沒傳完的）")


if __name__ == "__main__":
    if "--check" in sys.argv:
        yt = youtube_client()
        verify_channel(yt, load_state())
        print("授權可用。")
        sys.exit(0)
    main()
