import os
import tkinter as tk
import pygame
from tkinter import Listbox, Scrollbar, Scale, HORIZONTAL

class MusicPlayer:
    def __init__(self, folder_path):
        self.folder_path = folder_path
        self.music_files = [file for file in os.listdir(folder_path) if file.endswith(('.mp3', '.wav'))]
        self.current_song = 0
        self.is_repeating = False
        self.next=True
        pygame.mixer.init()
        pygame.display.init()  # Initialize the Pygame display module
        pygame.mixer.music.set_endevent(pygame.USEREVENT)
        
        self.root = tk.Tk()
        self.root.title("Music Player")
        self.label = tk.Label(self.root, text="Music Files")
        self.label.pack()

        self.scrollbar = Scrollbar(self.root)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.listbox = Listbox(self.root, yscrollcommand=self.scrollbar.set)
        for music_file in self.music_files:
            self.listbox.insert(tk.END, music_file)
        self.listbox.pack(fill=tk.BOTH, expand=True)
        
        self.scrollbar.config(command=self.listbox.yview)
        button_frame = tk.Frame(self.root)
        button_frame.pack()

        self.play_back_button = tk.Button(button_frame, text=" << ", command=self.play_back_music)
        self.play_back_button.pack(side=tk.LEFT, padx=5)

        self.play_button = tk.Button(button_frame, text="Play", command=self.play_music)
        self.play_button.pack(side=tk.LEFT, padx=5)
        
        self.next_button = tk.Button(button_frame, text=" >> ", command=self.next_music)
        self.next_button.pack(side=tk.LEFT, padx=5)

        self.stop_button =tk.Button(button_frame,text="Stop",command=self.stop_music)
        self.stop_button.pack(side=tk.LEFT, padx=5)

        self.repeat_button = tk.Button(button_frame, text="Repeat", command=self.toggle_repeat)
        self.repeat_button.pack(side=tk.LEFT, padx=5)

        

       
        self.check_music_event()

    def toggle_repeat(self):
        self.is_repeating = not self.is_repeating
        self.repeat_button.config(text="Repeat On" if self.is_repeating else "Repeat Off")


    def stop_music(self):
        if self.music_files:
            music_path = os.path.join(self.folder_path, self.music_files[self.current_song])
            print(f'Playing {music_path}')
            pygame.mixer.music.load(music_path)
            pygame.mixer.music.pause()
    
    def play_back_music(self):
         if self.is_repeating:
           self.toggle_repeat()
         self.next=False
         self.current_song = (self.current_song - 1) % len(self.music_files)
         self.play_music()

    def play_music(self):
        selected_music_index = self.listbox.curselection()
        if selected_music_index and self.next:
            if self.music_files:
             selected_music = self.listbox.get(selected_music_index)
             music_path = os.path.join(self.folder_path, selected_music)
        else:
              if self.music_files:
                     self.next=True
                     music_path = os.path.join(self.folder_path, self.music_files[self.current_song])
                     
        print(f'Playing {music_path}')
        pygame.mixer.music.load(music_path)
        pygame.mixer.music.play(loops=-1 if self.is_repeating else 0)
        
    def check_music_event(self):
        selected_music_index = self.listbox.curselection()
        for event in pygame.event.get():
            if event.type == pygame.USEREVENT:
                if self.is_repeating and selected_music_index is not None:
                    self.play_music()
                else:
                    self.next_music()
        self.root.after(100, self.check_music_event)
    
 

    def next_music(self):
        if self.is_repeating:
         self.toggle_repeat()
        self.next=False
        self.current_song = (self.current_song + 1) % len(self.music_files)
        self.play_music()

    def run(self):
        self.root.mainloop()

folder_path = r'your-folder\mymusic'
player = MusicPlayer(folder_path)
player.run()
