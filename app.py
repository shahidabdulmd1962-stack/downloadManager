import os
import sys
import threading
import tkinter as tk
from tkinter import filedialog, ttk

import imageio_ffmpeg
import yt_dlp

# exe er bhitore rakha deno.exe jate yt-dlp khuje pay (YouTube er jonno lage)
BASE = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
os.environ["PATH"] = BASE + os.pathsep + os.environ.get("PATH", "")


class Logger:
    def debug(self, msg): pass
    def info(self, msg): pass
    def warning(self, msg): pass
    def error(self, msg): pass


def set_status(text, percent=None):
    def update():
        status.set(text)
        if percent is not None:
            bar["value"] = percent
    root.after(0, update)


def progress(d):
    if d["status"] == "downloading":
        total = d.get("total_bytes") or d.get("total_bytes_estimate")
        if total:
            p = d.get("downloaded_bytes", 0) * 100 / total
            set_status(f"Download hocche... {p:.0f}%", p)
    elif d["status"] == "finished":
        set_status("File toiri hocche...", 100)


def download(url, folder):
    options = {
        "outtmpl": os.path.join(folder, "%(title).150B [%(id)s].%(ext)s"),
        "format": "bv*+ba/b",
        "format_sort": ["vcodec:h264", "res", "acodec:aac"],
        "merge_output_format": "mp4",
        "ffmpeg_location": imageio_ffmpeg.get_ffmpeg_exe(),
        "noplaylist": True,
        "quiet": True,
        "noprogress": True,
        "logger": Logger(),
        "progress_hooks": [progress],
    }
    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            ydl.download([url])
        set_status("Download shesh!", 100)
    except Exception as e:
        set_status(f"Download holo na: {str(e)[:200]}", 0)
    finally:
        root.after(0, lambda: button.config(state="normal"))


def start():
    url = url_entry.get().strip()
    if not url.startswith(("http://", "https://")):
        set_status("Age video er link paste korun.")
        return
    button.config(state="disabled")
    set_status("Video khoja hocche...", 0)
    threading.Thread(target=download, args=(url, folder_var.get()), daemon=True).start()


def choose_folder():
    path = filedialog.askdirectory(initialdir=folder_var.get())
    if path:
        folder_var.set(path)


root = tk.Tk()
root.title("Video Downloader")
root.resizable(False, False)

frame = ttk.Frame(root, padding=16)
frame.grid()

ttk.Label(frame, text="Video er link").grid(row=0, column=0, sticky="w")
url_entry = ttk.Entry(frame, width=60)
url_entry.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(2, 10))

folder_var = tk.StringVar(value=os.path.join(os.path.expanduser("~"), "Downloads"))
ttk.Label(frame, textvariable=folder_var, wraplength=300).grid(row=2, column=0, sticky="w")
ttk.Button(frame, text="Folder bodlan", command=choose_folder).grid(row=2, column=1, sticky="e")

button = ttk.Button(frame, text="Download korun", command=start)
button.grid(row=3, column=0, columnspan=2, sticky="ew", pady=10)

bar = ttk.Progressbar(frame, maximum=100)
bar.grid(row=4, column=0, columnspan=2, sticky="ew")

status = tk.StringVar(value="Link paste kore button chapun.")
ttk.Label(frame, textvariable=status, wraplength=380).grid(row=5, column=0, columnspan=2, sticky="w", pady=(6, 0))

root.mainloop()
