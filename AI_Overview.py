import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import requests
from io import BytesIO
import base64

#|||||||||||||||||||||||||||||||||||||||||||||||||||||
#IMPORTANT: ADD API KEY FROM MOONDREAM (https://moondream.ai/c/cloud/api-keys)
#|||||||||||||||||||||||||||||||||||||||||||||||||||||
API_KEY = ""

def get_image_base64(url):
    try:
        headers_download = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        response = requests.get(url, headers=headers_download)
        response.raise_for_status()
        image = Image.open(BytesIO(response.content))
        # resize img preview
        thumb = image.copy()
        thumb.thumbnail((200, 200))
        img_preview = ImageTk.PhotoImage(thumb)
        image_label.config(image=img_preview)
        image_label.image = img_preview

        # convert img to base64 for API request
        buffered = BytesIO()
        image.save(buffered, format="JPEG")
        img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
        return f"data:image/jpeg;base64,{img_str}"
    except Exception as e:
        messagebox.showerror("Error", f"Failed to download or process image: {e}")
        return None

def get_caption():
    url = entry.get().strip()
    if not url:
        messagebox.showerror("Error", "Please enter an image URL")
        return

    img_base64 = get_image_base64(url)
    if not img_base64:
        return

    payload = {"image_url": img_base64, "length": "normal"}
    headers = {"X-Moondream-Auth": API_KEY}

    try:
        response = requests.post("https://api.moondream.ai/v1/caption", json=payload, headers=headers)
        response.raise_for_status()
        caption = response.json().get("caption", "No caption returned")
        result_text.config(state="normal")
        result_text.delete("1.0", tk.END)
        result_text.insert(tk.END, caption)
        result_text.config(state="disabled")
    except requests.exceptions.RequestException as e:
        messagebox.showerror("Error", f"API request failed: {e}")

# GUI
root = tk.Tk()
root.title("AI Image Captioning")

tk.Label(root, text="Image URL:").pack(padx=10, pady=5)
entry = tk.Entry(root, width=60)
entry.pack(padx=10, pady=5)

tk.Button(root, text="Get Caption", command=get_caption).pack(padx=10, pady=10)

# img preview
image_label = tk.Label(root)
image_label.pack(padx=10, pady=5)

# caption
result_text = tk.Text(root, width=60, height=10, state="disabled")
result_text.pack(padx=10, pady=5)

root.mainloop()

