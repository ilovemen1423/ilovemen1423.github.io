import tkinter as tk
from tkinter import filedialog
import customtkinter as ctk
import cv2
from PIL import Image
import subprocess
import threading
import os

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class VideoCutterApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("My Custom Video Cutter")
        self.geometry("900x820")
        
        self.video_url = ""
        user_videos_dir = os.path.join(os.path.expanduser("~"), "Videos")
        self.local_preview_path = os.path.join(user_videos_dir, "temp_preview.mp4")
        
        self.cap = None
        self.total_frames = 0
        self.fps = 30
        self.current_frame = 0
        self.start_sec = 0.0
        self.end_sec = 0.0
        
        # dynamic bounding box values to handle matching aspect ratios bro
        self.preview_width = 640
        self.preview_height = 360
        
        # --- UI LAYOUT SETUP ---
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.url_entry = ctk.CTkEntry(self.main_container, placeholder_text="paste youtube or tiktok link here bro...", width=550)
        self.url_entry.pack(pady=10)
        
        self.load_btn = ctk.CTkButton(self.main_container, text="Load & Process Video 🌐", command=self.start_load_video)
        self.load_btn.pack(pady=5)
        
        # dynamic frame label that resizes cleanly man
        self.video_label = ctk.CTkLabel(self.main_container, text="video preview will show here man", width=640, height=360, fg_color="black")
        self.video_label.pack(pady=10)
        
        self.slider = ctk.CTkSlider(self.main_container, from_=0, to=100, command=self.slider_moved, width=640)
        self.slider.set(0)
        self.slider.pack(pady=5)
        
        self.time_label = ctk.CTkLabel(self.main_container, text="00:00 / 00:00", font=("Helvetica", 14))
        self.time_label.pack()
        
        self.button_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.button_frame.pack(pady=10)
        
        self.start_btn = ctk.CTkButton(self.button_frame, text="Set Start [ ✂️", fg_color="#1e7e34", hover_color="#115c24", command=self.set_start_marker)
        self.start_btn.grid(row=0, column=0, padx=10)
        
        self.end_btn = ctk.CTkButton(self.button_frame, text="Set End ] ✂️", fg_color="#bd2130", hover_color="#82111b", command=self.set_end_marker)
        self.end_btn.grid(row=0, column=1, padx=10)
        
        self.marker_label = ctk.CTkLabel(self.main_container, text="trim range: not set yet bro", font=("Helvetica", 14, "bold"))
        self.marker_label.pack(pady=5)

        # --- PIXEL RESOLUTION SELECTOR ---
        self.res_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.res_frame.pack(pady=5)
        
        self.res_label = ctk.CTkLabel(self.res_frame, text="Choose Quality (YouTube Only): ", font=("Helvetica", 13))
        self.res_label.grid(row=0, column=0, padx=5)
        
        self.res_selector = ctk.CTkOptionMenu(self.res_frame, values=["4K (Ultra HD)", "1080p (Full HD)", "720p (HD)", "480p", "360p"])
        self.res_selector.set("4K (Ultra HD)")
        self.res_selector.grid(row=0, column=1, padx=5)
        
        self.export_btn = ctk.CTkButton(self.main_container, text="DOWNLOAD TRIMMED CLIP 🚀", font=("Helvetica", 16, "bold"), width=350, height=50, command=self.export_clip)
        self.export_btn.pack(pady=15)
        
        self.clean_temp_file()

    def clean_temp_file(self):
        if self.cap:
            self.cap.release()
            self.cap = None
        if os.path.exists(self.local_preview_path):
            try: os.remove(self.local_preview_path)
            except: pass

    def start_load_video(self):
        self.video_url = self.url_entry.get().strip()
        if not self.video_url: return
        self.load_btn.configure(text="Processing fast preview... ⏳", state="disabled")
        self.clean_temp_file()
        threading.Thread(target=self.download_preview_file, daemon=True).start()
        
    def download_preview_file(self):
        try:
            yt_dlp_path = r"C:\Users\Dtbpr\AppData\Local\Python\pythoncore-3.14-64\Scripts\yt-dlp.exe"
            cmd = [
                yt_dlp_path, 
                "-f", "b[ext=mp4]/worst[ext=mp4]/worst", 
                "--no-playlist",
                "-o", self.local_preview_path, 
                self.video_url
            ]
            subprocess.run(cmd, check=True)
            
            self.cap = cv2.VideoCapture(self.local_preview_path)
            self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            self.fps = self.cap.get(cv2.CAP_PROP_FPS)
            if self.fps <= 0: self.fps = 30
            
            # --- AUTOMATIC ASPECT RATIO EXTRACTOR BRO ---
            native_width = self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)
            native_height = self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
            
            if native_height > 0 and native_width > 0:
                if native_height > native_width:
                    # target a clean vertical profile box without layout breaking man
                    self.preview_height = 420
                    self.preview_width = int(420 * (native_width / native_height))
                else:
                    # standard landscape widescreen format layout channels
                    self.preview_width = 640
                    self.preview_height = int(640 * (native_height / native_width))
            
            # dynamically resize the container block instantly my guy
            self.video_label.configure(width=self.preview_width, height=self.preview_height)
            
            self.slider.configure(from_=0, to=self.total_frames - 1)
            self.slider.set(0)
            self.show_frame(0)
            self.load_btn.configure(text="Loaded! ✅", state="normal")
        except Exception:
            self.load_btn.configure(text="Failed to load link ❌", state="normal")

    def show_frame(self, frame_number):
        if self.cap is None: return
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
        ret, frame = self.cap.read()
        if ret:
            self.current_frame = frame_number
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame = cv2.resize(frame, (self.preview_width, self.preview_height))
            
            img_pil = Image.fromarray(frame)
            ctk_img = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=(self.preview_width, self.preview_height))
            
            self.video_label.configure(image=ctk_img, text="")
            self.video_label.image = ctk_img
            
            current_sec = frame_number / self.fps
            total_sec = self.total_frames / self.fps
            self.time_label.configure(text=f"{self.format_time(current_sec)} / {self.format_time(total_sec)}")
            
    def slider_moved(self, value):
        f_num = int(float(value))
        self.show_frame(f_num)
        
    def format_time(self, seconds):
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{mins:02d}:{secs:02d}"

    def set_start_marker(self):
        self.start_sec = self.current_frame / self.fps
        self.update_marker_ui()
        
    def set_end_marker(self):
        self.end_sec = self.current_frame / self.fps
        self.update_marker_ui()
        
    def update_marker_ui(self):
        self.marker_label.configure(text=f"trim range: [ {self.format_time(self.start_sec)} ] to [ {self.format_time(self.end_sec)} ]")

    def export_clip(self):
        if not self.video_url or self.end_sec <= self.start_sec: return
        
        file_types = [('MP4 Video', '*.mp4')]
        save_path = filedialog.asksaveasfilename(
            title="save your clip bro",
            defaultextension=".mp4",
            filetypes=file_types,
            initialfile="my_trimmed_video.mp4"
        )
        if not save_path: return
        
        self.export_btn.configure(text="Downloading maximum speed... ⏳", state="disabled")
        threading.Thread(target=self.run_yt_dlp_export, args=(save_path,), daemon=True).start()
        
    def run_yt_dlp_export(self, save_path):
        yt_dlp_path = r"C:\Users\Dtbpr\AppData\Local\Python\pythoncore-3.14-64\Scripts\yt-dlp.exe"
        temp_full_video = save_path.replace(".mp4", "_full.mp4")

        is_tiktok = "tiktok.com" in self.video_url.lower()

        if is_tiktok:
            command_download = [
                yt_dlp_path,
                "-f", "bestvideo+bestaudio/best",
                "--merge-output-format", "mp4",
                "-N", "8",
                "--concurrent-fragments", "8",
                "-o", temp_full_video,
                self.video_url
            ]
        else:
            chosen_res = self.res_selector.get()
            max_height = "2160"
            if "1080p" in chosen_res: max_height = "1080"
            elif "720p" in chosen_res: max_height = "720"
            elif "480p" in chosen_res: max_height = "480"
            elif "360p" in chosen_res: max_height = "360"

            # updated format string sorting rules to prefer highest framerate targets first my guy
            command_download = [
                yt_dlp_path,
                "-f", "bestvideo+bestaudio/best",
                "--format-sort", f"res:{max_height},fps,ext:mp4:m4a",
                "--merge-output-format", "mp4",
                "-N", "8",
                "--concurrent-fragments", "8",
                "-o", temp_full_video,
                self.video_url
            ]
        
        try:
            subprocess.run(command_download, check=True)
            
            duration = self.end_sec - self.start_sec
            command_cut = [
                "ffmpeg", "-y",
                "-ss", str(self.start_sec),
                "-i", temp_full_video,
                "-t", str(duration),
                "-c:v", "libx264", "-crf", "18", "-preset", "ultrafast",
                "-c:a", "aac",
                save_path
            ]
            subprocess.run(command_cut, check=True)
            
            if os.path.exists(temp_full_video):
                os.remove(temp_full_video)
                
            self.export_btn.configure(text="DOWNLOAD COMPLETE! 🎉", state="normal")
        except Exception as e:
            self.export_btn.configure(text="Download failed ❌", state="normal")
            if os.path.exists(temp_full_video):
                try: os.remove(temp_full_video)
                except: pass

if __name__ == "__main__":
    app = VideoCutterApp()
    app.mainloop()