# ytdlp + spotdl
## TrayZone

This project allows you to download various media from YT and Spotify. Check out the options inside the code if you wish to change aspect ratios and quality.    
This script uses ytdlp and spotdl to fetch and download media. This is a CLI program made with Click.     
# Prerequisites
- ffmpeg
- ytdlp
- spotdl

## You can use a Windows package manager like Chocolatey to download these software:      
In an elevated shell: `choco install [Package]`      
Example: `choco install ffmpeg` and `choco install yt-dlp`   

# Installation:   
1. Initialise venv:
```bash
python -m venv venv
```

2. Activate venv:
```bash
source ./venv/Scripts/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run!
```bash
python main.py urls.txt yt_mp3
```

# Usage:

## YT
Download a single YT video to mp4: `python main.py [LINK] yt_mp4`     
Download a single YT video to mp3: `python main.py [LINK] yt_mp3`      

Download multiple videos to mp4: `python main.py [PATH TO .txt] yt_mp4` (Make sure to seperate URL's with enters!)      
Download multiple videos to mp3: `python main.py [PATH TO .txt] yt_mp3` (Make sure to seperate URL's with enters!)        

## Spotify
Download a single YT video to mp4: `python main.py [LINK] spotify`      
Download a single YT video to mp3: `python main.py [LINK] spotify`       

Download multiple videos to mp4: `python main.py [PATH TO .txt] spotify` (Make sure to seperate URL's with enters!)       
Download multiple videos to mp3: `python main.py [PATH TO .txt] spotify` (Make sure to seperate URL's with enters!)      

# YT-DLP    
This script might not always work as most streaming websites (like YouTube) update their policies against bot traffic.     

# AI
This project was partially made with AI. An LLM was used to refactor the code to use best practises. 