🎵 Tkinter + Pygame Music Player

A simple Music Player GUI built with Python, using Tkinter for the interface and Pygame for audio playback.

🚀 Features

Play .mp3 and .wav files from a chosen folder

Play, Stop, Next, and Previous song controls

Repeat On/Off toggle

Scrollable music file list

Auto play next song when one finishes

🛠️ Requirements

Python 3.8+

Libraries:

pygame

tkinter (comes pre-installed with Python)

Install dependencies with:

pip install pygame

📂 Project Structure
music-player/
│── music_player.py     # Main program
│── requirements.txt    # Dependencies
│── README.md           # Documentation
│── mymusic/            # Folder containing your songs (.mp3, .wav)

▶️ Usage

Clone this repository or download the script.

Place your music files (.mp3 or .wav) inside a folder (e.g., mymusic).

Update the folder path in the script:

folder_path = r'your-folder\mymusic'


Run the program:

python music_player.py

🎮 Controls

Play → Start selected song

Stop → Pause current song

<< → Previous song

>> → Next song

Repeat → Toggle repeat mode