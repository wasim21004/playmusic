import os
import tkinter as tk
from tkinter import Listbox, Scrollbar, Scale, HORIZONTAL, messagebox, filedialog, ttk
import pygame
import threading
import time
from mutagen import File  
import json

class MusicPlayer:
    def __init__(self, folder_path=None):
        self.folder_path = folder_path or self.select_folder()
        if not self.folder_path:
            return
            
        self.music_files = self.scan_music_files()
        self.current_song = 0
        self.is_repeating = False
        self.is_shuffling = False
        self.is_paused = False
        self.is_playing = False
        self.volume = 0.7
        self.position = 0
        self.song_length = 0
        self.shuffle_history = []
        
        # Playlist management
        self.playlists = {}
        self.current_playlist = "All Songs"
        self.load_playlists()
        
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        pygame.display.init()
        pygame.mixer.music.set_endevent(pygame.USEREVENT)
        
        self.setup_ui()
        self.update_song_info()
        self.check_music_event()

    def select_folder(self):
        """Let user select music folder"""
        root = tk.Tk()
        root.withdraw()  # Hide the root window
        folder = filedialog.askdirectory(title="Select Music Folder")
        root.destroy()
        return folder

    def scan_music_files(self):
        """Scan for music files in the folder and subfolders"""
        music_files = []
        supported_formats = ('.mp3', '.wav', '.ogg', '.m4a', '.flac')
        
        for root, dirs, files in os.walk(self.folder_path):
            for file in files:
                if file.lower().endswith(supported_formats):
                    relative_path = os.path.relpath(os.path.join(root, file), self.folder_path)
                    music_files.append(relative_path)
        
        return sorted(music_files)

    def setup_ui(self):
        """Setup the user interface"""
        self.root = tk.Tk()
        self.root.title("Advanced Music Player")
        self.root.geometry("800x600")
        self.root.configure(bg='#2c3e50')
        
        # Style configuration
        style = ttk.Style()
        style.theme_use('clam')
        
        # Main container
        main_frame = tk.Frame(self.root, bg='#2c3e50')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Song info frame
        info_frame = tk.Frame(main_frame, bg='#34495e', relief=tk.RAISED, bd=2)
        info_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.song_title = tk.Label(info_frame, text="No song selected", 
                                  font=('Arial', 14, 'bold'), bg='#34495e', fg='white')
        self.song_title.pack(pady=5)
        
        self.song_artist = tk.Label(info_frame, text="", 
                                   font=('Arial', 10), bg='#34495e', fg='#bdc3c7')
        self.song_artist.pack()
        
        self.song_duration = tk.Label(info_frame, text="00:00 / 00:00", 
                                     font=('Arial', 10), bg='#34495e', fg='#bdc3c7')
        self.song_duration.pack(pady=2)
        
        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = Scale(info_frame, from_=0, to=100, orient=HORIZONTAL,
                                 variable=self.progress_var, command=self.set_position,
                                 bg='#34495e', fg='white', highlightbackground='#34495e')
        self.progress_bar.pack(fill=tk.X, padx=10, pady=5)
        
        # Playlist frame
        playlist_frame = tk.Frame(main_frame, bg='#2c3e50')
        playlist_frame.pack(fill=tk.BOTH, expand=True)
        
        # Playlist controls
        playlist_control_frame = tk.Frame(playlist_frame, bg='#2c3e50')
        playlist_control_frame.pack(fill=tk.X, pady=(0, 5))
        
        tk.Label(playlist_control_frame, text="Playlist:", 
                font=('Arial', 10, 'bold'), bg='#2c3e50', fg='white').pack(side=tk.LEFT)
        
        self.playlist_var = tk.StringVar()
        self.playlist_combo = ttk.Combobox(playlist_control_frame, textvariable=self.playlist_var,
                                          values=list(self.playlists.keys()), state="readonly")
        self.playlist_combo.pack(side=tk.LEFT, padx=5)
        self.playlist_combo.bind('<<ComboboxSelected>>', self.change_playlist)
        
        tk.Button(playlist_control_frame, text="New Playlist", 
                 command=self.create_playlist, bg='#3498db', fg='white').pack(side=tk.LEFT, padx=5)
        
        # Music list with scrollbar
        list_frame = tk.Frame(playlist_frame, bg='#2c3e50')
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        self.scrollbar = Scrollbar(list_frame)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.listbox = Listbox(list_frame, yscrollcommand=self.scrollbar.set,
                              bg='#ecf0f1', font=('Arial', 10),
                              selectbackground='#3498db')
        self.populate_playlist()
        self.listbox.pack(fill=tk.BOTH, expand=True)
        self.listbox.bind('<Double-Button-1>', self.on_song_select)
        
        self.scrollbar.config(command=self.listbox.yview)
        
        # Control buttons frame
        control_frame = tk.Frame(main_frame, bg='#34495e', relief=tk.RAISED, bd=2)
        control_frame.pack(fill=tk.X, pady=(10, 0))
        
        # First row of controls
        button_frame1 = tk.Frame(control_frame, bg='#34495e')
        button_frame1.pack(pady=5)
        
        self.shuffle_button = tk.Button(button_frame1, text="🔀 Shuffle", 
                                       command=self.toggle_shuffle, bg='#95a5a6', fg='white', width=10)
        self.shuffle_button.pack(side=tk.LEFT, padx=3)
        
        self.prev_button = tk.Button(button_frame1, text="⏮ Prev", 
                                    command=self.play_previous, bg='#3498db', fg='white', width=8)
        self.prev_button.pack(side=tk.LEFT, padx=3)
        
        self.play_pause_button = tk.Button(button_frame1, text="▶ Play", 
                                          command=self.toggle_play_pause, 
                                          bg='#27ae60', fg='white', width=8, font=('Arial', 10, 'bold'))
        self.play_pause_button.pack(side=tk.LEFT, padx=3)
        
        self.next_button = tk.Button(button_frame1, text="Next ⏭", 
                                    command=self.play_next, bg='#3498db', fg='white', width=8)
        self.next_button.pack(side=tk.LEFT, padx=3)
        
        self.repeat_button = tk.Button(button_frame1, text="🔁 Repeat", 
                                      command=self.toggle_repeat, bg='#95a5a6', fg='white', width=10)
        self.repeat_button.pack(side=tk.LEFT, padx=3)
        
        # Second row of controls
        button_frame2 = tk.Frame(control_frame, bg='#34495e')
        button_frame2.pack(pady=5)
        
        self.stop_button = tk.Button(button_frame2, text="⏹ Stop", 
                                    command=self.stop_music, bg='#e74c3c', fg='white', width=8)
        self.stop_button.pack(side=tk.LEFT, padx=3)
        
        # Volume control
        tk.Label(button_frame2, text="Volume", bg='#34495e', fg='white').pack(side=tk.LEFT, padx=(10, 5))
        
        self.volume_scale = Scale(button_frame2, from_=0, to=100, orient=HORIZONTAL,
                                 command=self.set_volume, bg='#34495e', fg='white',
                                 highlightbackground='#34495e', length=150)
        self.volume_scale.set(self.volume * 100)
        self.volume_scale.pack(side=tk.LEFT, padx=5)
        
        # File operations
        tk.Button(button_frame2, text=" Open Folder", 
                 command=self.change_folder, bg='#9b59b6', fg='white').pack(side=tk.RIGHT, padx=3)

    def populate_playlist(self):
        """Populate the listbox with current playlist"""
        self.listbox.delete(0, tk.END)
        current_list = self.playlists.get(self.current_playlist, self.music_files)
        
        for music_file in current_list:
            # Show just filename for better readability
            display_name = os.path.basename(music_file)
            self.listbox.insert(tk.END, display_name)

    def create_playlist(self):
        """Create a new playlist"""
        name = tk.simpledialog.askstring("New Playlist", "Enter playlist name:")
        if name and name not in self.playlists:
            self.playlists[name] = []
            self.save_playlists()
            self.playlist_combo['values'] = list(self.playlists.keys())

    def change_playlist(self, event=None):
        """Change current playlist"""
        self.current_playlist = self.playlist_var.get()
        self.populate_playlist()
        self.current_song = 0

    def add_to_playlist(self):
        """Add current song to selected playlist"""
        # This would be called from a context menu or button
        pass

    def load_playlists(self):
        """Load playlists from file"""
        try:
            with open('playlists.json', 'r') as f:
                self.playlists = json.load(f)
        except FileNotFoundError:
            self.playlists = {"All Songs": self.music_files}

    def save_playlists(self):
        """Save playlists to file"""
        try:
            with open('playlists.json', 'w') as f:
                json.dump(self.playlists, f, indent=2)
        except Exception as e:
            print(f"Error saving playlists: {e}")

    def get_song_info(self, file_path):
        """Get song metadata"""
        try:
            audio_file = File(file_path)
            if audio_file:
                title = audio_file.get('TIT2', [os.path.basename(file_path)])[0] if audio_file.get('TIT2') else os.path.basename(file_path)
                artist = audio_file.get('TPE1', ['Unknown Artist'])[0] if audio_file.get('TPE1') else 'Unknown Artist'
                length = audio_file.info.length if hasattr(audio_file.info, 'length') else 0
                return title, artist, length
        except:
            pass
        return os.path.basename(file_path), 'Unknown Artist', 0

    def update_song_info(self):
        """Update the song information display"""
        if self.music_files and self.current_song < len(self.music_files):
            current_list = self.playlists.get(self.current_playlist, self.music_files)
            if current_list and self.current_song < len(current_list):
                file_path = os.path.join(self.folder_path, current_list[self.current_song])
                title, artist, length = self.get_song_info(file_path)
                
                self.song_title.config(text=title)
                self.song_artist.config(text=f"by {artist}")
                self.song_length = length
                
                # Highlight current song in listbox
                self.listbox.selection_clear(0, tk.END)
                self.listbox.selection_set(self.current_song)
                self.listbox.see(self.current_song)

    def format_time(self, seconds):
        """Format time in MM:SS format"""
        minutes = int(seconds) // 60
        seconds = int(seconds) % 60
        return f"{minutes:02d}:{seconds:02d}"

    def update_progress(self):
        """Update progress bar and time display"""
        if self.is_playing and not self.is_paused:
            pos = pygame.mixer.music.get_pos()
            if pos != -1:  # -1 means no music is playing
                current_time = pos / 1000.0  # Convert to seconds
                if self.song_length > 0:
                    progress = (current_time / self.song_length) * 100
                    self.progress_var.set(progress)
                
                time_text = f"{self.format_time(current_time)} / {self.format_time(self.song_length)}"
                self.song_duration.config(text=time_text)

    def set_position(self, value):
        """Set playback position"""
        if self.is_playing and self.song_length > 0:
            position = (float(value) / 100) * self.song_length
            # Note: pygame doesn't support seeking, so we restart from position
            # This is a limitation of pygame.mixer

    def on_song_select(self, event):
        """Handle song selection from listbox"""
        selection = self.listbox.curselection()
        if selection:
            self.current_song = selection[0]
            self.play_music()

    def toggle_play_pause(self):
        """Toggle between play and pause"""
        if not self.is_playing:
            self.play_music()
        else:
            if self.is_paused:
                pygame.mixer.music.unpause()
                self.play_pause_button.config(text="⏸ Pause")
                self.is_paused = False
            else:
                pygame.mixer.music.pause()
                self.play_pause_button.config(text="▶ Resume")
                self.is_paused = True

    def play_music(self):
        """Play the current song"""
        current_list = self.playlists.get(self.current_playlist, self.music_files)
        if not current_list or self.current_song >= len(current_list):
            return
            
        try:
            music_path = os.path.join(self.folder_path, current_list[self.current_song])
            pygame.mixer.music.load(music_path)
            pygame.mixer.music.play()
            
            self.is_playing = True
            self.is_paused = False
            self.play_pause_button.config(text="⏸ Pause")
            self.update_song_info()
            
            print(f'Playing: {music_path}')
            
        except pygame.error as e:
            messagebox.showerror("Error", f"Could not play file: {e}")

    def stop_music(self):
        """Stop music playback"""
        pygame.mixer.music.stop()
        self.is_playing = False
        self.is_paused = False
        self.play_pause_button.config(text="▶ Play")
        self.progress_var.set(0)
        self.song_duration.config(text="00:00 / 00:00")

    def play_next(self):
        """Play next song"""
        current_list = self.playlists.get(self.current_playlist, self.music_files)
        if not current_list:
            return
            
        if self.is_shuffling:
            self.shuffle_history.append(self.current_song)
            remaining_songs = [i for i in range(len(current_list)) if i not in self.shuffle_history]
            if remaining_songs:
                import random
                self.current_song = random.choice(remaining_songs)
            else:
                self.shuffle_history = []
                self.current_song = 0
        else:
            self.current_song = (self.current_song + 1) % len(current_list)
        
        self.play_music()

    def play_previous(self):
        """Play previous song"""
        current_list = self.playlists.get(self.current_playlist, self.music_files)
        if not current_list:
            return
            
        if self.is_shuffling and self.shuffle_history:
            self.current_song = self.shuffle_history.pop()
        else:
            self.current_song = (self.current_song - 1) % len(current_list)
        
        self.play_music()

    def toggle_repeat(self):
        """Toggle repeat mode"""
        self.is_repeating = not self.is_repeating
        color = '#27ae60' if self.is_repeating else '#95a5a6'
        text = '🔁 Repeat On' if self.is_repeating else '🔁 Repeat'
        self.repeat_button.config(bg=color, text=text)

    def toggle_shuffle(self):
        """Toggle shuffle mode"""
        self.is_shuffling = not self.is_shuffling
        if not self.is_shuffling:
            self.shuffle_history = []
        color = '#27ae60' if self.is_shuffling else '#95a5a6'
        text = '🔀 Shuffle On' if self.is_shuffling else '🔀 Shuffle'
        self.shuffle_button.config(bg=color, text=text)

    def set_volume(self, value):
        """Set volume level"""
        self.volume = float(value) / 100
        pygame.mixer.music.set_volume(self.volume)

    def change_folder(self):
        """Change music folder"""
        new_folder = filedialog.askdirectory(title="Select New Music Folder")
        if new_folder:
            self.folder_path = new_folder
            self.music_files = self.scan_music_files()
            self.playlists["All Songs"] = self.music_files
            self.current_song = 0
            self.populate_playlist()
            self.save_playlists()

    def check_music_event(self):
        """Check for pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.USEREVENT:  # Music ended
                if self.is_repeating:
                    self.play_music()  # Replay current song
                else:
                    self.play_next()  # Play next song
        
        # Update progress bar
        self.update_progress()
        
        # Schedule next check
        self.root.after(100, self.check_music_event)

    def run(self):
        """Run the music player"""
        if hasattr(self, 'root'):
            self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
            self.root.mainloop()

    def on_closing(self):
        """Handle application closing"""
        self.save_playlists()
        pygame.mixer.quit()
        self.root.destroy()

# Usage
if __name__ == "__main__":
    # You can specify a folder path 
    # player = MusicPlayer(r'your-folder\mymusic')  # Specify folder
    player = MusicPlayer()  
    if hasattr(player, 'root'):
        player.run()