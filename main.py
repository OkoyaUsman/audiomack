import os
import hmac
import json
import time
import base64
import random
import string
import hashlib
import requests
import urllib.parse
from pathlib import Path
from bs4 import BeautifulSoup

URLS = [
    "https://audiomack.com/ayrastarr/song/ms-paper-6783918",
]


def main():
    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0", "Accept": "application/json"})

    for url in URLS:
        path_parts = urllib.parse.urlparse(url).path.strip("/").split("/")
        if len(path_parts) >= 2 and path_parts[1] == "album":
            download_album(session, url)
        else:
            download_song(session, url)


def fetch_soup(session, url):
    resp = session.get(url)
    return BeautifulSoup(resp.text, "html.parser")


def get_song_id(soup):
    span = soup.find("span", id=lambda i: i and i.startswith("am-labs-player"))
    return span.get("id").split("am-labs-player")[1]


def get_album_info(soup):
    script = soup.find("script", type="application/ld+json")
    if not script:
        return None, []
    data = json.loads(script.string)
    album_title = data.get("name", "album")
    tracks = [{"name": t["name"], "url": t["url"]} for t in data.get("track", [])]
    return album_title, tracks


def download_album(session, album_url):
    soup = fetch_soup(session, album_url)
    album_title, tracks = get_album_info(soup)

    if not tracks:
        print("No tracks found in album page JSON-LD.")
        return

    output_dir = Path("downloads") / sanitize(album_title)
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"Downloading album '{album_title}' ({len(tracks)} tracks) → {output_dir}")

    for i, track in enumerate(tracks, 1):
        track_title = track["name"]
        track_url = track["url"]
        track_path = urllib.parse.urlparse(track_url).path
        print(f"  [{i}/{len(tracks)}] {track_title}")
        try:
            track_soup = fetch_soup(session, track_url)
            song_id = get_song_id(track_soup)
            download_track_by_id(session, song_id, track_title, output_dir, track_path)
        except Exception as e:
            print(f"    Skipped (error: {e})")


def download_song(session, song_url):
    soup = fetch_soup(session, song_url)
    song_id = get_song_id(soup)
    song_path = urllib.parse.urlparse(song_url).path
    output_dir = Path("downloads")
    output_dir.mkdir(parents=True, exist_ok=True)
    title = song_path.split("/")[-1]
    download_track_by_id(session, song_id, title, output_dir, song_path)


def download_track_by_id(session, track_id, title, output_dir, section_path):
    api_url = f"https://api.audiomack.com/v1/music/play/{track_id}"
    params = build_params(section_path)
    params["oauth_signature"] = generate_signature(params, api_url)
    response = session.get(api_url, params=params).json()
    audio_url = response["signedUrl"]
    extension = os.path.splitext(urllib.parse.urlparse(audio_url).path)[1]
    audio_data = session.get(audio_url).content
    output_file = output_dir / (sanitize(title) + extension)
    with open(output_file, "wb") as f:
        f.write(audio_data)
    print(f"    Saved → {output_file}")


def build_params(section):
    return {
        "environment": "desktop-web",
        "oauth_consumer_key": "audiomack-web",
        "hq": "true",
        "oauth_nonce": "".join(
            random.choice(string.ascii_letters + string.digits) for _ in range(32)
        ),
        "oauth_signature_method": "HMAC-SHA1",
        "oauth_timestamp": str(int(time.time())),
        "oauth_version": "1.0",
        "section": section,
    }


def sanitize(name):
    return "".join(c if c.isalnum() or c in " -_." else "_" for c in name).strip()


def generate_signature(params, api_url):
    consumer_secret = "bd8a07e9f23fbe9d808646b730f89b8e"
    encoded_params = {
        urllib.parse.quote(k, safe=""): urllib.parse.quote(v, safe="")
        for k, v in params.items()
    }
    sorted_params = sorted(encoded_params.items())
    param_string = "&".join(f"{k}={v}" for k, v in sorted_params)
    base_string = "&".join(
        [
            "GET",
            urllib.parse.quote(api_url, safe=""),
            urllib.parse.quote(param_string, safe=""),
        ]
    )
    signing_key = urllib.parse.quote(consumer_secret, safe="") + "&"
    hmac_hash = hmac.new(signing_key.encode(), base_string.encode(), hashlib.sha1)
    return base64.b64encode(hmac_hash.digest()).decode()


if __name__ == "__main__":
    main()
