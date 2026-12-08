# ytdlp downloader
## TrayZone

A small command-line tool to download audio (mp3) or video (mp4) from YouTube and
[the other sites yt-dlp supports](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md).
It is built on [yt-dlp](https://github.com/yt-dlp/yt-dlp) and [Click](https://click.palletsprojects.com/).

Features:
- Download one or more URLs, or a `.txt` file with one URL per line
- Interactive mode: just run `python main.py` and answer the questions
- Choose the quality (mp3 bitrate or maximum video resolution)
- Download complete playlists into their own folder
- Title, artist and cover art are embedded in the file
- Already downloaded files are skipped; failed downloads are listed at the end

# Prerequisites
- Python 3.10 or newer
- [ffmpeg](https://ffmpeg.org/) (needed to convert to mp3 and to merge video and audio)

On Windows you can install ffmpeg with [Chocolatey](https://chocolatey.org/). In an elevated shell:
```bash
choco install ffmpeg
```

# Installation
1. Create a virtual environment:
```bash
python -m venv venv
```

2. Activate it:
```bash
source ./venv/Scripts/activate      # Git Bash
.\venv\Scripts\Activate.ps1         # PowerShell
```

3. Install the dependencies:
```bash
pip install -r requirements.txt
```

4. Run!
```bash
python main.py
```

# Usage
```
python main.py [SOURCES]... [OPTIONS]
```
`SOURCES` are URLs and/or paths to `.txt` files. Leave them out to use interactive mode.

| Option | Description | Default |
| --- | --- | --- |
| `-f`, `--format` | `mp3` (audio) or `mp4` (video) | `mp3` |
| `-q`, `--quality` | mp3: bitrate in kbps (`96`, `128`, `160`, `192`, `256`, `320`)<br>mp4: max. height in pixels (`360`, `480`, `720`, `1080`, `1440`, `2160`)<br>or `best` | mp3: `256`<br>mp4: `720` |
| `-o`, `--output` | Folder to save the downloads in | `output` |
| `-p`, `--playlist` | Download the whole playlist instead of only the one video | off |
| `-v`, `--verbose` | Show the full yt-dlp output | off |
| `-h`, `--help` | Show the help | |

## Examples
Interactive mode:
```bash
python main.py
```

Download a single video as mp3:
```bash
python main.py https://www.youtube.com/watch?v=jNQXAC9IVRw
```

Download a single video as mp4 in 1080p:
```bash
python main.py https://www.youtube.com/watch?v=jNQXAC9IVRw -f mp4 -q 1080
```

Download all URLs from a text file as mp3 in 320 kbps:
```bash
python main.py urls.txt -q 320
```

Download a complete playlist (saved in `output/<playlist name>/`):
```bash
python main.py "https://www.youtube.com/playlist?list=..." --playlist
```

## Text files
Put one URL per line. Empty lines and lines starting with `#` are ignored, and duplicate URLs are downloaded only once:
```
# Music
https://www.youtube.com/watch?v=aaaaaaaaaaa
https://www.youtube.com/watch?v=bbbbbbbbbbb
```

# Troubleshooting
Streaming sites like YouTube regularly change their site to block bots, so a download can suddenly fail.
Updating yt-dlp usually fixes this:
```bash
pip install -U "yt-dlp[default,curl-cffi]"
```

# AI
This project was partially made with AI. An LLM was used to refactor the code to use best practices.
