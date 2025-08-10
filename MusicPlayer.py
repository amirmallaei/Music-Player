import tkinter as tk
from tkinter import ttk,  filedialog
from mutagen.mp3 import MP3
from mutagen.id3 import ID3
from  PIL import Image, ImageTk
import pygame
from io import BytesIO


class MusicPlayer:
    def __init__(self, root):
        self.root = root
        self.root.title("Music Player")
        self.root.geometry('360x680')
        self.root.configure(bg="#121212")
        self.root.resizable(False, False)
        #self.root.iconbitmap('logo.ico')  #add Your logo here
        self.playlist = []
        self.current_index = 0
        self.duration = 0
        self.play = False
        self.pause = False
        self.muted = False
        self.volume = 0.7
        pygame.mixer.init()
        pygame.mixer.music.set_volume(self.volume) 
        self.setup_ui()
        self.update_seekbar()
        
        
    def setup_ui(self):
        """Setup the user interface for the music player."""
        # COVER PHOTO
        placeholder = Image.new('RGB', (320, 320), color="#1DB954")
        self.cover_photo = ImageTk.PhotoImage(placeholder)
        self.cover_label = tk.Label(self.root, image=self.cover_photo, bg="#121212")
        self.cover_label.pack(pady=10)
        
        #Song info
        self.song_title = tk.Label(self.root, text="Song Title", font=("Arial", 16, "bold"), bg="#121212", fg="white")
        self.song_title.pack(pady=5)
        self.song_artist = tk.Label(self.root, text="Artist Name", font=("Arial", 12), bg="#121212", fg="white")
        self.song_artist.pack()
        
        #seekbar
        self.seekbar = tk.Scale(self.root, from_=0, to=100, orient='horizontal',showvalue=0,  length=320, bg="#1DB954", fg="white", troughcolor="#404040", highlightthickness=0) 
        self.seekbar.pack(pady=10)
        self.time_label= tk.Label(self.root, text="00:00 / 00:00", font=("Arial", 10), bg="#121212", fg="white")
        self.time_label.pack()
        
        #Playback ctrls
        btn_frame = tk.Frame(self.root, bg="#121212")
        btn_frame.pack(pady=20)
        
        self.open_btn = tk.Button(btn_frame, text="📁",
                          font=("Arial",18), width=3,
                          bg="#404040", fg="white", command=self.open_file)
        self.open_btn.grid(row=0, column=0, padx=5)
        self.prev_btn = tk.Button(btn_frame, text="⏮️",
                          font=("Arial",18), width=3,
                          bg="#404040", fg="white", command=self.play_previous)
        self.prev_btn.grid(row=0, column=1, padx=5)
        self.play_btn = tk.Button(btn_frame, text="▶️",
                          font=("Arial",18), width=3,
                          bg="#1DB954", fg="white", command=self.toggle_play_pause)
        self.play_btn.grid(row=0, column=2, padx=5)
        self.stop_btn = tk.Button(btn_frame, text="⏹️",
                          font=("Arial",18), width=3,
                          bg="#404040", fg="white", command=self.stop_music)
        self.stop_btn.grid(row=0, column=3, padx=5)
        self.next_btn = tk.Button(btn_frame, text="⏭️",
                          font=("Arial",18), width=3,
                          bg="#404040", fg="white", command=self.play_next) 
        self.next_btn.grid(row=0, column=4, padx=5)

        #volume control
        self.volume_frame = tk.Frame(self.root, bg="#121212")
        self.volume_frame.pack(pady=10)
        
        self.volume_slider = tk.Scale(self.volume_frame, from_=0, to=1, resolution=0.01, orient='horizontal', \
            length=250, bg="#121212", fg="white", troughcolor="#404040",
            highlightthickness=0, showvalue=0, command=self.set_volume)
        self.volume_slider.set(self.volume)
        self.volume_slider.pack(side='left', padx=10)
        
        self.mute_btn = tk.Button(self.volume_frame, text="🔊", font=("Arial", 18), width=3,\
            bg="#404040", fg="white", command=self.toggle_mute)
        self.mute_btn.pack(side='left', padx=5)
        
        self.status_label = tk.Label(self.root, text="Status: Stopped", font=("Arial", 10), bg="#121212", fg="white")
        self.status_label.pack(pady=10)

    def open_file(self):
        """Open a file dialog to select a music file."""
        files = filedialog.askopenfilenames(title="Select Music Files",
                                            filetypes=[("Audio Files", "*.mp3 *.wav *.ogg")])
        if files:
            self.playlist = list(files)
            pygame.mixer.stop()
            self.current_index = 0
            self.play = False
            self.pause = False
            self.load_track(self.playlist[self.current_index])
    
    def load_track(self, file_path):
        """Load a track and update the UI."""
        try:
            pygame.mixer.music.load(file_path)
        except pygame.error :
            self.status_label.config(text=f"Error loading track")
            return
        self.set_song_info(file_path)
        try:
            audio = MP3(file_path)
            self.duration = audio.info.length
        except:
            self.duration = 0
        pygame.mixer.music.play()
        self.play = True
        self.pause = False
        self.status_label.config(text=f"Status: Playing")
        self.play_btn.config(text="⏸️")
    
    def set_song_info(self, file_path):
        """Set the song title, artist, and cover image from the file metadata."""
        try:
            audio = ID3(file_path)

            # Title & artist
            title_tag = audio.get('TIT2')
            artist_tag = audio.get('TPE1')

            title = title_tag.text[0] if title_tag else "Unknown Title"
            artist = artist_tag.text[0] if artist_tag else "Unknown Artist"

            self.song_title.config(text=title)
            self.song_artist.config(text=artist)

            # Cover art
            apic_tag = audio.get('APIC:')
            if apic_tag:
                image_data = apic_tag.data
                image = Image.open(BytesIO(image_data))
                image = image.resize((320, 320), Image.LANCZOS)  # Resize to fit UI
                self.cover_photo = ImageTk.PhotoImage(image)
                self.cover_label.config(image=self.cover_photo)
            else:
                # No cover art — show green placeholder
                placeholder = Image.new('RGB', (320, 320), color="#1DB954")
                self.cover_photo = ImageTk.PhotoImage(placeholder)
                self.cover_label.config(image=self.cover_photo)

        except Exception as e:
            print("Error reading metadata:", e)
            self.song_title.config(text="Unknown Title")
            self.song_artist.config(text="Unknown Artist")
            placeholder = Image.new('RGB', (320, 320), color="#1DB954")
            self.cover_photo = ImageTk.PhotoImage(placeholder)
            self.cover_label.config(image=self.cover_photo)
    
    def toggle_play_pause(self):
        """Toggle between play and pause."""
        if len(self.playlist)>0:
            if  self.play:
                pygame.mixer.music.pause()
                self.status_label.config(text=f"Status: Paused")
                self.play = False
                self.pause = True
                self.play_btn.config(text="▶️")
           
            elif self.pause:
                pygame.mixer.music.unpause()
                self.status_label.config(text=f"Status: Playing")
                self.play = True
                self.pause = False
                self.play_btn.config(text="⏸️")
            else:
                self.load_track(self.playlist[self.current_index])
    
                
                
    def stop_music(self):
        """Stop the music playback."""
        pygame.mixer.music.stop()
        self.play = False
        self.pause = False
        self.status_label.config(text=f"Status: Stopped")
        self.play_btn.config(text="▶️")    
    
    def play_next(self):
        """Play the next track in the playlist."""
        if len(self.playlist) > 0 and self.current_index < len(self.playlist) - 1:
            self.current_index += 1
            self.play = False
            self.pause = False              
            self.load_track(self.playlist[self.current_index]) 
            
    def play_previous(self):
        """Play the previous track in the playlist."""
        if len(self.playlist) > 0 and self.current_index > 0:         
            self.current_index -= 1
            self.play = False
            self.pause = False              
            self.load_track(self.playlist[self.current_index])
    
    def set_volume(self, volume):
        """Set the volume of the music player."""
        self.volume = float(volume)
        pygame.mixer.music.set_volume(self.volume)
        self.update_volume(self.volume)
        
    def toggle_mute(self):
        """Toggle mute on and off."""
        if self.muted:
            pygame.mixer.music.set_volume(self.volume)
            self.update_volume(self.volume)
            self.muted = False
        else:
            pygame.mixer.music.set_volume(0)
            self.mute_btn.config(text="🔇")
            self.muted = True   
    
    def update_volume(self, volume):
        """Update the volume button icon based on the current volume."""
        if volume == 0:
            self.mute_btn.config(text="🔇")
        elif volume< 0.4:
            self.mute_btn.config(text="🔈")
        elif volume < 0.6:
            self.mute_btn.config(text="🔉")
        else:
            self.mute_btn.config(text="🔊")
    
    def update_seekbar(self):
        """Update the seekbar based on the current playback position."""
        if self.play and not self.pause:
            current_time = pygame.mixer.music.get_pos() / 1000
            if current_time <0:
                current_time = 0
            if self.duration > 0:
                progress = (current_time / self.duration) * 100
                self.seekbar.set(progress)
            current_time_str = self.format_time(current_time)
            duration_str = self.format_time(self.duration)
            self.time_label.config(text=f"{current_time_str} / {duration_str}")
        self.root.after(500, self.update_seekbar)
            
            
    def format_time(self, seconds):
        """Format time in seconds to MM:SS format."""
        minutes = int(seconds // 60)
        seconds = int(seconds % 60)
        return f"{int(minutes):02}:{int(seconds):02}"
           

if __name__=="__main__":
    root = tk.Tk()
    app = MusicPlayer(root)
    root.mainloop()
