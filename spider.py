import requests
import json
import pandas as pd
import time
import os

# 请求头
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Referer": "https://music.163.com/",
    "Host": "music.163.com"
}

# 接口地址
url = "https://music.163.com/api/playlist/detail"
params = {"id": "3778678"}

print("正在请求数据...")
response = requests.get(url, params=params, headers=headers, timeout=10)
data = response.json()
tracks = data["result"]["tracks"]
print(f"获取到 {len(tracks)} 首歌曲，开始处理...")

songs = []
for i, track in enumerate(tracks):
    song = {
        "rank": i + 1,
        "song_id": track["id"],
        "song_name": track["name"],
        "artist": "/".join([ar["name"] for ar in track["artists"]]),
        "album": track["album"]["name"],
        "duration_sec": track["duration"] // 1000,
        "source_url": f"https://music.163.com/song?id={track['id']}",
        "comment_count": track.get("commentCount", 0),
        "mv_id": track.get("mvid", 0)
    }
    songs.append(song)
    time.sleep(0.05)

# 创建data文件夹
os.makedirs("data", exist_ok=True)

# 保存CSV
df = pd.DataFrame(songs)
df.to_csv("data/songs.csv", index=False, encoding="utf-8-sig")

# 保存JSON
with open("data/songs.json", "w", encoding="utf-8") as f:
    json.dump(songs, f, ensure_ascii=False, indent=2)

print(f"爬取完成！共采集 {len(songs)} 条数据")
print("文件已保存到 data/songs.csv 和 data/songs.json")