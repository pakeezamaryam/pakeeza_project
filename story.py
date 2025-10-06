import tkinter as tk
from tkinter import scrolledtext
import requests  # install with: pip install requests

# 🔑 Your Groq API key
API_KEY = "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"

def generate_story():
    prompt = story_prompt.get()
    if not prompt:
        output_text.delete(1.0, tk.END)
        output_text.insert(tk.END, "Please enter a prompt.\n")
        return

    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",  # ✅ Groq endpoint
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "llama-3.1-8b-instant",  # ✅ free Groq model
            "messages": [
                {
                    "role": "user",
                    "content": f"Write a story based on the following prompt: {prompt}"
                }
            ]
        }
    )

    if response.status_code == 200:
        story = response.json()["choices"][0]["message"]["content"]
        output_text.delete(1.0, tk.END)
        output_text.insert(tk.END, story)
    else:
        output_text.delete(1.0, tk.END)
        output_text.insert(tk.END, f"Error: {response.status_code}\n{response.text}\n")


# GUI setup
root = tk.Tk()
root.title("Story Generator (Groq)")
root.geometry("600x400")

tk.Label(root, text="Enter a prompt:").pack(pady=10)

story_prompt = tk.Entry(root, width=60)
story_prompt.pack(pady=10)

generate_button = tk.Button(root, text="Generate Story", command=generate_story)
generate_button.pack(pady=10)

output_text = scrolledtext.ScrolledText(root, width=70, height=15)
output_text.pack(pady=10)

root.mainloop()
