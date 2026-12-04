# Audiomack Music Downloader

A Python command-line tool to download music from Audiomack using simple HTTP requests. This script authenticates with the Audiomack API and downloads high-quality audio files to your local machine.

## Features

- 🎵 Download individual songs or full albums
- 📋 Batch download — process multiple URLs in one run
- 🔐 OAuth 1.0 authentication with HMAC-SHA1 signature
- 📁 Automatic file organization: songs go to `downloads/`, album tracks go to `downloads/<album title>/`
- 🎧 High-quality audio downloads (HQ enabled)
- ⏭️ Skips failed tracks and continues to the next one

## Prerequisites

- Python 3.6 or higher
- pip (Python package installer)

## Installation

1. Clone this repository:
```bash
git clone https://github.com/OkoyaUsman/audiomack.git
cd audiomack
```

2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Edit the `URLS` list in `main.py` with one or more Audiomack URLs (songs and/or albums can be mixed freely):

```python
URLS = [
    "https://audiomack.com/artist/song/song-name",
    "https://audiomack.com/artist/album/album-name",
]
```

Then run:

```bash
python main.py
```

### Output

- **Song** → `downloads/<song-name>.<ext>`
- **Album** → `downloads/<album title>/<track name>.<ext>`

File extensions (`.mp3`, `.m4a`, etc.) are detected automatically from the API response.

## How It Works

1. **URL detection**: Each URL is checked — `/album/` paths trigger album mode, everything else is treated as a single song.
2. **Album track discovery**: For albums, track URLs are extracted from the page's JSON-LD metadata (`<script type="application/ld+json">`).
3. **OAuth authentication**: Each API request is signed with HMAC-SHA1 OAuth 1.0, generating a fresh nonce and timestamp per request.
4. **Signed URL download**: The Audiomack API returns a time-limited signed URL; the audio file is downloaded from that URL and saved locally.

## Project Structure

```
audiomack/
├── main.py              # Main script
├── requirements.txt     # Python dependencies
├── README.md            # This file
└── downloads/           # Downloaded files (created automatically)
```

## Code Overview

### Functions

| Function | Description |
|---|---|
| `main()` | Entry point; iterates over `URLS` and dispatches to song or album handler |
| `fetch_soup(session, url)` | Fetches a page and returns a BeautifulSoup object |
| `get_song_id(soup)` | Extracts the Audiomack song ID from the page HTML |
| `get_album_info(soup)` | Parses JSON-LD to get album title and list of track URLs |
| `download_album(session, url)` | Fetches album track list and downloads each track |
| `download_song(session, url)` | Downloads a single song |
| `download_track_by_id(...)` | Calls the play API and saves the audio file |
| `build_params(section)` | Builds OAuth query parameters |
| `generate_signature(params, url)` | Generates HMAC-SHA1 OAuth signature |
| `sanitize(name)` | Strips unsafe characters from filenames/folder names |

## Requirements

- `requests`
- `beautifulsoup4`

All other dependencies are part of Python's standard library.

## Notes

- The script uses a hardcoded consumer secret for OAuth authentication
- The `downloads` directory (and album subdirectories) are created automatically if they don't exist
- If a track fails to download, the error is printed and the script moves on to the next track

## License

This project is provided as-is for educational purposes. Please respect Audiomack's terms of service and copyright policies when using this tool.

## Disclaimer

This tool is for educational purposes only. Users are responsible for ensuring they have the right to download content from Audiomack and must comply with all applicable laws and terms of service.
