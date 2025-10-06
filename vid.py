import tkinter as tk
from tkinter import scrolledtext, messagebox
import requests
import os
import textwrap
from gtts import gTTS
from PIL import Image, ImageDraw, ImageFont
from moviepy.editor import ImageSequenceClip, AudioFileClip
from deep_translator import GoogleTranslator   # ✅ correct import

# ====== PUT YOUR GROQ API KEY HERE ======
API_KEY = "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"

# ====== OUTPUT FOLDERS ======
OUTPUT_DIR = "story_output"
SLIDES_DIR = os.path.join(OUTPUT_DIR, "slides")
os.makedirs(SLIDES_DIR, exist_ok=True)

# ====== STORY GENERATION ======
def generate_story():
    prompt = story_prompt.get()
    if not prompt.strip():
        output_text.delete(1.0, tk.END)
        output_text.insert(tk.END, "Please enter a prompt.\n")
        return

    try:
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": "llama-3.1-8b-instant",
                "messages": [
                    {"role": "user", "content": f"Write a story based on this prompt: {prompt}"}
                ]
            },
            timeout=60
        )
    except Exception as e:
        output_text.delete(1.0, tk.END)
        output_text.insert(tk.END, f"Network error:\n{e}\n")
        return

    if response.status_code == 200:
        try:
            story = response.json()["choices"][0]["message"]["content"]
        except Exception:
            story = response.text
        output_text.delete(1.0, tk.END)
        output_text.insert(tk.END, story)
    else:
        output_text.delete(1.0, tk.END)
        output_text.insert(tk.END, f"Error: {response.status_code}\n{response.text}\n")

# ====== CREATE VIDEO ======
def create_story_video():
    story = output_text.get("1.0", "end-1c").strip()
    if not story:
        messagebox.showinfo("No story", "Please generate a story first.")
        return

    # Clear old slides
    for name in os.listdir(SLIDES_DIR):
        try:
            os.remove(os.path.join(SLIDES_DIR, name))
        except:
            pass

    # Make audio from story
    mp3_path = os.path.join(OUTPUT_DIR, "story.mp3")
    try:
        tts = gTTS(story)
        tts.save(mp3_path)
    except Exception as e:
        messagebox.showerror("TTS error", f"Could not create audio.\n{e}")
        return

    # Split into chunks for slides
    chunks = chunk_text(story, max_chars=260)
    if not chunks:
        chunks = [story]

    slide_paths = []
    for i, chunk in enumerate(chunks, start=1):
        img_path = os.path.join(SLIDES_DIR, f"slide_{i:03d}.png")
        render_slide(chunk, img_path)
        slide_paths.append(img_path)

    # Combine into video
    video_path = os.path.join(OUTPUT_DIR, "story_video.mp4")
    try:
        audio = AudioFileClip(mp3_path)
        total_audio = max(audio.duration, 2.0)
        per_slide = max(total_audio / max(len(slide_paths), 1), 2.5)

        clip = ImageSequenceClip(slide_paths, durations=[per_slide] * len(slide_paths))
        final = clip.set_audio(audio).set_duration(total_audio)
        final.write_videofile(video_path, fps=24, codec="libx264", audio_codec="aac")
    except Exception as e:
        messagebox.showerror("Video error", f"Could not create video.\n{e}")
        return

    output_text.insert(tk.END, f"\n[Done] Video saved to: {video_path}\n")

    try:
        if os.name == "nt":
            os.startfile(video_path)  # auto-open on Windows
    except:
        pass

# ====== HELPERS ======
def chunk_text(text, max_chars=260):
    words = text.split()
    chunks, current = [], ""
    for w in words:
        if len(current) + len(w) + 1 <= max_chars:
            current += (" " if current else "") + w
        else:
            chunks.append(current)
            current = w
    if current:
        chunks.append(current)
    return chunks

def render_slide(text, save_path, size=(1280, 720), margin=80):
    img = Image.new("RGB", size, "white")
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 40)
        title_font = ImageFont.truetype("arial.ttf", 48)
    except:
        font = ImageFont.load_default()
        title_font = font

    y = margin // 2
    draw.text((margin, y), "Story", fill="black", font=title_font)
    y += 60

    wrapped = textwrap.wrap(text, width=42)
    for line in wrapped:
        draw.text((margin, y), line, fill="black", font=font)
        y += 50

    img.save(save_path)

# ====== TRANSLATE TO URDU ======
def translate_to_urdu():
    story = output_text.get("1.0", "end-1c").strip()
    if not story:
        output_text.delete(1.0, tk.END)
        output_text.insert(tk.END, "Please generate a story first.\n")
        return

    try:
        translated = GoogleTranslator(source="en", target="ur").translate(story)
        output_text.delete(1.0, tk.END)
        output_text.insert(tk.END, translated)
    except Exception as e:
        output_text.delete(1.0, tk.END)
        output_text.insert(tk.END, f"Translation error:\n{e}\n")

# ====== GUI ======
root = tk.Tk()
root.title("Kids Story Generator ✨")
root.geometry("800x600")
root.config(bg="#FFF8DC")

title_label = tk.Label(
    root,
    text="📖 Kids Story Generator 🎨",
    font=("Comic Sans MS", 22, "bold"),
    fg="#FF6347",
    bg="#FFF8DC"
)
title_label.pack(pady=15)

tk.Label(
    root,
    text="✨ Enter your magical story idea: ",
    font=("Comic Sans MS", 14),
    fg="#4682B4",
    bg="#FFF8DC"
).pack(pady=8)

story_prompt = tk.Entry(root, width=70, font=("Comic Sans MS", 12))
story_prompt.pack(pady=6, ipady=4)

button_row = tk.Frame(root, bg="#FFF8DC")
button_row.pack(pady=10)

tk.Button(
    button_row,
    text="🪄 Generate Story",
    command=generate_story,
    font=("Comic Sans MS", 12, "bold"),
    bg="#FFD700", fg="black",
    activebackground="#FFA500",
    relief="raised",
    padx=10, pady=5
).pack(side=tk.LEFT, padx=10)

tk.Button(
    button_row,
    text="🌙 Translate to Urdu",
    command=translate_to_urdu,
    font=("Comic Sans MS", 12, "bold"),
    bg="#87CEEB", fg="black",
    activebackground="#1E90FF",
    relief="raised",
    padx=10, pady=5
).pack(side=tk.LEFT, padx=10)

# 🎬 NEW VIDEO BUTTON (fixed)
tk.Button(
    button_row,
    text="🎬 Create Video",
    command=create_story_video,   # ✅ fixed name
    font=("Comic Sans MS", 12, "bold"),
    bg="#90EE90", fg="black",
    activebackground="#32CD32",
    relief="raised",
    padx=10, pady=5
).pack(side=tk.LEFT, padx=10)

output_text = scrolledtext.ScrolledText(
    root,
    width=90, height=20,
    font=("Comic Sans MS", 11),
    wrap=tk.WORD,
    bg="#FFFFFF", fg="#333333",
    relief="sunken", bd=3
)
output_text.pack(pady=12)

root.mainloop()
