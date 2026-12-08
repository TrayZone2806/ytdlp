"""Download audio (mp3) or video (mp4) with yt-dlp.

Run with arguments for scripting, or without arguments for an interactive prompt.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path
from typing import Any, Iterable

import click
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError

DEFAULT_OUTPUT_DIR = Path("output")
DEFAULT_QUALITY = {"mp3": "256", "mp4": "720"}
VALID_QUALITY = {
    "mp3": ("96", "128", "160", "192", "256", "320", "best"),
    "mp4": ("360", "480", "720", "1080", "1440", "2160", "best"),
}


# --------------------------------------------------------------------------- #
# Input handling
# --------------------------------------------------------------------------- #
def expand_sources(sources: Iterable[str]) -> list[str]:
    """Turn URLs and/or paths to .txt files into a de-duplicated list of URLs.

    In text files, empty lines and lines starting with '#' are ignored.
    """
    urls: list[str] = []
    for source in sources:
        path = Path(source)
        if path.is_file():
            lines = path.read_text(encoding="utf-8").splitlines()
            urls.extend(
                line.strip()
                for line in lines
                if line.strip() and not line.lstrip().startswith("#")
            )
        else:
            urls.append(source.strip())
    return list(dict.fromkeys(url for url in urls if url))


def validate_quality(file_format: str, quality: str | None) -> str:
    quality = (quality or DEFAULT_QUALITY[file_format]).lower()
    if quality not in VALID_QUALITY[file_format]:
        allowed = ", ".join(VALID_QUALITY[file_format])
        raise click.BadParameter(
            f"'{quality}' is not valid for {file_format}. Choose from: {allowed}.",
            param_hint="'--quality'",
        )
    return quality


def prompt_interactively() -> tuple[list[str], str, str, bool]:
    """Ask the user for everything that is needed to start a download."""
    click.secho("yt-dlp downloader", bold=True)
    click.echo("Enter one or more URLs and/or paths to a .txt file (separated by spaces).")
    raw = click.prompt("Source(s)", type=str)
    sources = expand_sources(raw.split())

    file_format = click.prompt(
        "Format", type=click.Choice(["mp3", "mp4"], case_sensitive=False), default="mp3"
    ).lower()
    unit = "kbps" if file_format == "mp3" else "max. height in pixels"
    quality = click.prompt(
        f"Quality ({unit})",
        type=click.Choice(VALID_QUALITY[file_format], case_sensitive=False),
        default=DEFAULT_QUALITY[file_format],
    )

    playlist = False
    if any("list=" in url or "/playlist" in url for url in sources):
        playlist = click.confirm(
            "One or more links contain a playlist. Download the whole playlist?",
            default=False,
        )
    return sources, file_format, quality, playlist


# --------------------------------------------------------------------------- #
# yt-dlp configuration
# --------------------------------------------------------------------------- #
def build_options(
    file_format: str, quality: str, output_dir: Path, playlist: bool, verbose: bool
) -> dict[str, Any]:
    # Playlist items go into a subfolder named after the playlist, numbered in order.
    # Single videos (no playlist info) are saved directly in the output folder.
    if playlist:
        template = "%(playlist_title|)s/%(playlist_index&{:03d} - |)s%(title)s.%(ext)s"
    else:
        template = "%(title)s.%(ext)s"

    opts: dict[str, Any] = {
        "outtmpl": str(output_dir / template),
        "noplaylist": not playlist,
        "quiet": not verbose,
        "no_warnings": not verbose,
        "noprogress": False,
        "writethumbnail": True,
        "postprocessors": [],
    }

    if file_format == "mp3":
        opts["format"] = "bestaudio/best"
        opts["postprocessors"].append(
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "320" if quality == "best" else quality,
            }
        )
    else:
        # Prefer H.264 + AAC so the mp4 plays everywhere without re-encoding.
        opts["format"] = "bv*+ba/b"
        opts["format_sort"] = ["vcodec:h264", "acodec:m4a"]
        if quality != "best":
            opts["format_sort"].insert(0, f"res:{quality}")
        opts["merge_output_format"] = "mp4"

    # Add title/artist metadata and the video thumbnail as cover art.
    opts["postprocessors"] += [
        {"key": "FFmpegMetadata", "add_metadata": True},
        {"key": "EmbedThumbnail"},
    ]
    return opts


# --------------------------------------------------------------------------- #
# Downloading
# --------------------------------------------------------------------------- #
def download_all(urls: list[str], opts: dict[str, Any]) -> list[str]:
    """Download every URL; return the URLs that failed."""
    failed: list[str] = []
    with YoutubeDL(opts) as ydl:
        for number, url in enumerate(urls, start=1):
            click.secho(f"\n[{number}/{len(urls)}] {url}", fg="cyan", bold=True)
            try:
                if ydl.download([url]) != 0:
                    failed.append(url)
            except DownloadError:
                # yt-dlp has already printed the error message.
                failed.append(url)
    return failed


@click.command(context_settings={"help_option_names": ["-h", "--help"]})
@click.argument("sources", nargs=-1)
@click.option(
    "-f",
    "--format",
    "file_format",
    type=click.Choice(["mp3", "mp4"], case_sensitive=False),
    default="mp3",
    show_default=True,
    help="Download as audio (mp3) or video (mp4).",
)
@click.option(
    "-q",
    "--quality",
    help="mp3: bitrate in kbps (96-320). mp4: max. height in pixels (360-2160). "
    "Or 'best'. Defaults: mp3 256, mp4 720.",
)
@click.option(
    "-o",
    "--output",
    "output_dir",
    type=click.Path(file_okay=False, path_type=Path),
    default=DEFAULT_OUTPUT_DIR,
    show_default=True,
    help="Folder to save the downloads in.",
)
@click.option(
    "-p", "--playlist", is_flag=True, help="Download the whole playlist, not just the one video."
)
@click.option("-v", "--verbose", is_flag=True, help="Show the full yt-dlp output.")
def main(
    sources: tuple[str, ...],
    file_format: str,
    quality: str | None,
    output_dir: Path,
    playlist: bool,
    verbose: bool,
) -> None:
    """Download media from YouTube (and other sites supported by yt-dlp).

    SOURCES are URLs and/or paths to .txt files with one URL per line.
    Start without SOURCES to get an interactive prompt.

    \b
    Examples:
      python main.py https://youtu.be/dQw4w9WgXcQ
      python main.py urls.txt -f mp4 -q 1080
      python main.py "https://youtube.com/playlist?list=..." --playlist
    """
    if not shutil.which("ffmpeg"):
        raise click.ClickException(
            "ffmpeg was not found. Install it (e.g. 'choco install ffmpeg') and try again."
        )

    if sources:
        urls = expand_sources(sources)
        file_format = file_format.lower()
        quality = validate_quality(file_format, quality)
    else:
        urls, file_format, quality, playlist = prompt_interactively()

    if not urls:
        raise click.ClickException("No URLs found. Check your input or text file.")

    output_dir.mkdir(parents=True, exist_ok=True)
    opts = build_options(file_format, quality, output_dir, playlist, verbose)
    failed = download_all(urls, opts)

    succeeded = len(urls) - len(failed)
    click.echo()
    click.secho(
        f"Done: {succeeded}/{len(urls)} downloaded to {output_dir.resolve()}",
        fg="green" if not failed else "yellow",
        bold=True,
    )
    if failed:
        click.secho("Failed:", fg="red", bold=True, err=True)
        for url in failed:
            click.echo(f"  {url}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        click.echo("\nCancelled.", err=True)
        sys.exit(130)
