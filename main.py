import os
import sys
from typing import List
import click
from spotdl import Spotdl
from yt_dlp import YoutubeDL

OUTPUT_DIR = "output"


def read_sources(source_path: str) -> List[str]:
    with open(source_path, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


@click.command()
@click.argument("source", type=str)
@click.argument(
    "file_format",
    type=click.Choice(["yt_mp3", "yt_mp4", "spotify"], case_sensitive=False),
)
def main(source: str, file_format: str) -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    file_format = file_format.lower()

    is_file = os.path.exists(source)
    sources = read_sources(source) if is_file else [source]

    try:
        if file_format == "spotify":
            spotdl = Spotdl(
                client_id=None,
                client_secret=None,
                downloader_settings={
                    "output": os.path.join(
                        OUTPUT_DIR, "{artists} - {title}.{output-ext}"
                    )
                }
            )
            songs = spotdl.search(sources)
            spotdl.download_songs(songs)

        elif file_format in ("yt_mp3", "yt_mp4"):
            if file_format == "yt_mp3":
                ydl_opts = {
                    "format": "bestaudio/best",
                    "outtmpl": os.path.join(OUTPUT_DIR, "%(title)s.%(ext)s"),
                    "quiet": False,
                    "noplaylist": True,
                    "postprocessors": [
                        {
                            "key": "FFmpegExtractAudio",
                            "preferredcodec": "mp3",
                            "preferredquality": "256",
                        }
                    ],
                }
            else:
                ydl_opts = {
                    "format": "bestvideo[height<=720]+bestaudio/best[height<=720]",
                    "merge_output_format": "mp4",
                    "outtmpl": os.path.join(OUTPUT_DIR, "%(title)s.%(ext)s"),
                    "quiet": False,
                    "noplaylist": True,
                }

            with YoutubeDL(ydl_opts) as ydl:
                ydl.download(sources)

        click.echo(f"\nDownload voltooid. Opgeslagen in ./{OUTPUT_DIR}/")

    except Exception as e:
        click.echo(f"Fout tijdens verwerking: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()