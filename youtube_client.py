import os
import requests
import csv
import json
from typing import List, Dict
from dotenv import load_dotenv
from pathlib import Path

dotenv_path = Path('.env')
load_dotenv(dotenv_path=dotenv_path)

class YouTubeClient:
    BASE = "https://www.googleapis.com/youtube/v3"

    def __init__(self, api_key: str):
        self.api_key = api_key

    def get_channel_stats(self, channel_id: str) -> Dict:
        url = f"{self.BASE}/channels"
        params = {"part": "statistics,snippet,brandingSettings", "id": channel_id, "key": self.api_key}
        r = requests.get(url, params=params)
        r.raise_for_status()
        items = r.json().get("items", [])
        return items[0] if items else {}

    def list_videos_for_channel(self, channel_id: str, max_results:int = 50) -> List[Dict]:
        url = f"{self.BASE}/search"
        params = {
            "part": "id",
            "channelId": channel_id,
            "maxResults": max_results,
            "order": "date",
            "type": "video",
            "key": self.api_key
        }
        r = requests.get(url, params=params); r.raise_for_status()
        items = r.json().get("items", [])
        return [i["id"]["videoId"] for i in items]

    def get_videos_stats(self, video_ids: List[str]) -> List[Dict]:
        results = []
        
        for i in range(0, len(video_ids), 50):
            chunk = video_ids[i:i+50]
            url = f"{self.BASE}/videos"
            params = {
                "part": "snippet,statistics,contentDetails",
                "id": ",".join(chunk),
                "key": self.api_key
            }
            r = requests.get(url, params=params); r.raise_for_status()
            items = r.json().get("items", [])
            for it in items:
                snippet = it.get("snippet", {})
                stats = it.get("statistics", {})
                content = it.get("contentDetails", {})
                results.append({
                    "video_id": it.get("id"),
                    "title": snippet.get("title"),
                    "description": snippet.get("description"),
                    "published_at": snippet.get("publishedAt"),
                    "view_count": int(stats.get("viewCount", 0)),
                    "like_count": int(stats.get("likeCount", 0)),
                    "comment_count": int(stats.get("commentCount", 0)),
                    "duration": content.get("duration")
                })
        return results

    def save_json(self, obj, path: str):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)

    def save_csv(self, rows: List[Dict], path: str):
        if not rows:
            return
        keys = list(rows[0].keys())
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            for r in rows:
                writer.writerow(r)

if __name__ == "__main__":
    API_KEY = os.getenv("YOUTUBE_API_KEY")
    CHANNEL_ID = os.getenv("YOUTUBE_CHANNEL_ID")
    client = YouTubeClient(API_KEY)
    channel = client.get_channel_stats(CHANNEL_ID)
    client.save_json(channel, "raw/channel.json")

    video_ids = client.list_videos_for_channel(CHANNEL_ID, max_results=50)
    videos = client.get_videos_stats(video_ids)
    client.save_json(videos, "raw/videos.json")
    client.save_csv(videos, "raw/videos.csv")
