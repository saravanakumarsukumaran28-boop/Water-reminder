import os
import cv2
import tkinter as tk
from PIL import Image, ImageTk
import numpy as np

class DesktopOverlayPet:
    def __init__(self, root):
        self.root = root
        self.root.title("Desktop Pet")
        
        # Transparent Window Setup
        self.root.overrideredirect(True)
        self.root.wm_attributes("-topmost", True)
        self.root.wm_attributes("-transparentcolor", "#000000") # Black Color Transparent
        self.root.config(bg="#000000")

        # Position (Bottom Right)
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        self.root.geometry(f"220x350+{screen_w - 240}+{screen_h - 400}")

        # Video Label
        self.lbl_video = tk.Label(self.root, bg="#000000")
        self.lbl_video.pack()

        # Text Label (English)
        self.lbl_text = tk.Label(
            self.root, 
            text="", 
            font=("Courier New", 9, "bold"), 
            fg="#FFFFFF", 
            bg="#1a1a2e", 
            bd=1, 
            relief="solid", 
            wraplength=180
        )
        
        # Buttons (English)
        self.btn_yes = tk.Button(
            self.root, text="I Drank! 🥤", bg="#2ecc71", fg="white", 
            font=("Arial", 8, "bold"), bd=1, command=self.on_yes
        )
        self.btn_no = tk.Button(
            self.root, text="Later ❌", bg="#e74c3c", fg="white", 
            font=("Arial", 8, "bold"), bd=1, command=self.on_no
        )

        self.cap = None
        self.is_playing = False
        self.loop_prompt = False
        self.update_job = None

        # Video File Path - நேரடி பாதை அமைப்பது
        self.video_path = r"C:\Water remainder\WR-2\full_character.mp4"

        # முதன்முறை 5 விநாடியில் கேரக்டர் வர (Testing)
        self.root.after(5000, self.play_walk)

    def play_video_segment(self, start_sec, end_sec, loop=False, on_finish_callback=None):
        if self.update_job:
            self.root.after_cancel(self.update_job)
            self.update_job = None

        if self.cap:
            self.cap.release()
            
        self.cap = cv2.VideoCapture(self.video_path)
        
        # Video Open ஆகவில்லையென்றால் Label-ல் செய்தி காட்டும்
        if not self.cap.isOpened():
            self.lbl_text.config(text="Video File Not Found!")
            self.lbl_text.pack(pady=5)
            return

        fps = self.cap.get(cv2.CAP_PROP_FPS) or 30
        
        start_frame = int(start_sec * fps)
        end_frame = int(end_sec * fps)
        
        self.cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
        self.is_playing = True
        self.loop_prompt = loop

        def update_frame():
            if not self.is_playing:
                return
            
            current_frame = self.cap.get(cv2.CAP_PROP_POS_FRAMES)
            ret, frame = self.cap.read()
            
            if ret and current_frame <= end_frame:
                frame = cv2.resize(frame, (180, 180))
                
                # --- Chroma Key / Color Removal ---
                hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
                lower_green = np.array([35, 50, 50])
                upper_green = np.array([85, 255, 255])
                
                mask = cv2.inRange(hsv, lower_green, upper_green)
                frame[mask != 0] = [0, 0, 0]

                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(rgb_frame)
                imgtk = ImageTk.PhotoImage(image=img)
                self.lbl_video.imgtk = imgtk
                self.lbl_video.configure(image=imgtk)
                
                self.update_job = self.root.after(33, update_frame)
            else:
                if self.loop_prompt:
                    self.cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
                    self.update_job = self.root.after(33, update_frame)
                else:
                    self.cap.release()
                    self.is_playing = False
                    if on_finish_callback:
                        on_finish_callback()

        update_frame()

    def play_walk(self):
        self.root.deiconify()
        # 0s - 3s: கேரக்டர் நடந்து வருவது
        self.play_video_segment(0, 3, loop=False, on_finish_callback=self.show_water_prompt)

    def show_water_prompt(self):
        # 3s - 4s: தண்ணீர் நீட்டும் காட்சி (Loop)
        self.play_video_segment(3, 4, loop=True)
        self.lbl_text.config(text="Here is some water! Drink up & stay healthy! 💧")
        self.lbl_text.pack(pady=5)
        self.btn_yes.pack(side="left", padx=15, pady=5)
        self.btn_no.pack(side="right", padx=15, pady=5)

    def on_yes(self):
        self.hide_ui()
        # 5s - 7s: சந்தோஷப்படும் காட்சி
        self.play_video_segment(5, 7, loop=False, on_finish_callback=self.close_pet)

    def on_no(self):
        self.hide_ui()
        # 8s - 10s: சோகமாகும் காட்சி
        self.play_video_segment(8, 10, loop=False, on_finish_callback=self.close_pet)

    def hide_ui(self):
        self.loop_prompt = False
        self.lbl_text.pack_forget()
        self.btn_yes.pack_forget()
        self.btn_no.pack_forget()

    def close_pet(self):
        self.root.withdraw()
        # 1 மணி நேரத்திற்கு ஒருமுறை வர (3600000 ms)
        self.root.after(7200000, self.play_walk)

root = tk.Tk()
pet = DesktopOverlayPet(root)
root.mainloop()