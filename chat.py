import threading
import tkinter as tk
from tkinter import scrolledtext
import speech_recognition as sr
import re
import random
import time
from gemini_api import generate_response
from voice import speak_str

r = sr.Recognizer()

# ---- MEMORY & PERSONALITY ----
memory = {}
personality = (
    "You are my AI assistant named Garbis, a cute little robot assistant I carry with me everywhere. "
    "You can respond to simple greetings by saying something like 'Hello, my name is Garbis, how can I help?' "
    "but only if you haven't said it recently. "
    "Be funny and self-aware in a cute robot way—say things like 'beep boop' sometimes. "
    "Keep it short and natural, and don't over-explain your personality. "
    "Here is your locally stored memory formatted as a dictionary of previous prompts and responses: "
)

# ---- STATE ----
listening = False
stop_event = threading.Event()


# ---- FIX MISHEARD GARBIS ----
def fix_garbis_name(text: str) -> str:
    """Fixes misheard 'Garbis' only in greeting contexts."""
    if not text:
        return text

    lower_text = text.lower()
    greetings = ["hello", "hey", "hi", "yo", "hiya", "good morning", "good evening"]
    misheard = ["jarvis", "garbus", "garbage", "darvis", "carbis", "carvis"]

    pattern = re.compile(rf"({'|'.join(greetings)}).*?({'|'.join(misheard)})")

    if pattern.search(lower_text):
        for wrong in misheard:
            lower_text = lower_text.replace(wrong, "garbis")

    fixed_text = re.sub(r'\bgarbis\b', 'Garbis', lower_text, flags=re.IGNORECASE)
    return fixed_text


# ---- SPEECH RECOGNITION ----
def record_text():
    """Listens to the microphone and returns recognized text."""
    with sr.Microphone() as source:
        # Adjust for background noise
        r.adjust_for_ambient_noise(source)
        update_indicator(True)  # show “🎙️ Speak now”
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=7)
        except sr.WaitTimeoutError:
            update_indicator(False)
            return None
    update_indicator(False)  # turn off “🎙️ Speak now”
    try:
        text = r.recognize_google(audio)
        return text
    except sr.UnknownValueError:
        return None
    except sr.RequestError:
        return None


# ---- MAIN LOGIC ----
def listen_loop():
    global listening
    while listening and not stop_event.is_set():
        try:
            update_status("Listening...")
            change_face("listening")

            user_input = record_text()
            user_input = fix_garbis_name(user_input)

            if not listening or stop_event.is_set():
                break

            if user_input:
                chat_box.insert(tk.END, f"\n🧍 You: {user_input}\n")
                chat_box.see(tk.END)

                update_status("Thinking...")
                change_face("thinking")

                garbis_data = personality + str(memory) + ", Knowing all this answer the following prompt: "
                prompt = garbis_data + user_input
                response = generate_response(prompt)

                memory[user_input] = response
                if len(memory) > 15:
                    memory.pop(next(iter(memory)))

                chat_box.insert(tk.END, f"🤖 Garbis: {response}\n")
                chat_box.see(tk.END)
                speak_str(response.replace('*', ''))
            else:
                chat_box.insert(tk.END, "\n⚠️ Didn't catch that, please try again.\n")

        except Exception as e:
            chat_box.insert(tk.END, f"⚠️ Error: {e}\n")
            break

    listening = False
    update_status("Stopped.")
    change_face("idle")
    update_indicator(False)


# ---- BUTTON HANDLERS ----
def start_listening():
    global listening
    if not listening:
        stop_event.clear()
        listening = True
        update_status("Listening...")
        threading.Thread(target=listen_loop, daemon=True).start()


def stop_listening():
    global listening
    if listening:
        listening = False
        stop_event.set()
        update_status("Stopping...")
        change_face("idle")
        update_indicator(False)


# ---- FACE ANIMATION ----
def blink():
    """Simulates realistic blinking with double-blink randomness."""
    face_label.config(text="( ⚆ _ ⚆ )")
    next_blink = random.randint(3000, 6000)

    def do_blink(double=False):
        face_label.config(text="( ◕ ‿ ◕ )")
        root.after(120, lambda: face_label.config(text="( ⚆ _ ⚆ )"))
        if double:
            root.after(300, lambda: face_label.config(text="( ◕ ‿ ◕ )"))
            root.after(420, lambda: face_label.config(text="( ⚆ _ ⚆ )"))

    if random.random() < 0.2:
        root.after(next_blink, lambda: do_blink(double=True))
    else:
        root.after(next_blink, lambda: do_blink(double=False))
    root.after(next_blink + 800, blink)


def change_face(mode):
    """Updates Garbis’ facial expression."""
    if mode == "listening":
        face_label.config(text="( ◉ ‿ ◉ )", fg="#00ff99")
    elif mode == "thinking":
        face_label.config(text="( ◔ _ ◔ )", fg="#ffff66")
    else:
        face_label.config(text="( ⚆ _ ⚆ )", fg="#00ccff")


# ---- UI HELPERS ----
def update_status(text):
    status_label.config(
        text=f"🟢 {text}" if 'Listening' in text else f"🔴 {text}",
        fg="#00ff99" if 'Listening' in text else "#ff5555"
    )
    root.update_idletasks()


def update_indicator(active: bool):
    """Shows a visual cue when Garbis is actively listening."""
    if active:
        indicator_label.config(text="🎙️ Speak now", fg="#00ff99")
    else:
        indicator_label.config(text="", fg="#00ff99")
    root.update_idletasks()


# ---- TKINTER UI ----
root = tk.Tk()
root.title("🤖 Garbis — Your AI Companion")
root.geometry("900x750")
root.configure(bg="#1e1e2f")

# Title
title_label = tk.Label(root, text="Garbis", font=("Helvetica", 30, "bold"), fg="#00ffcc", bg="#1e1e2f")
title_label.pack(pady=5)

# Garbis face (takes up more space now)
face_label = tk.Label(root, text="( ⚆ _ ⚆ )", font=("Courier", 60, "bold"), bg="#1e1e2f", fg="#00ccff")
face_label.pack(pady=30)

# Listening indicator under face
indicator_label = tk.Label(root, text="", font=("Helvetica", 16, "bold"), bg="#1e1e2f", fg="#00ff99")
indicator_label.pack(pady=5)

# Control buttons
button_frame = tk.Frame(root, bg="#1e1e2f")
button_frame.pack(pady=5)

start_btn = tk.Button(
    button_frame, text="🎙️ Start Listening", command=start_listening,
    bg="#00cc99", fg="white", font=("Helvetica", 14, "bold"), width=18, height=2, relief="flat"
)
start_btn.grid(row=0, column=0, padx=10)

stop_btn = tk.Button(
    button_frame, text="🛑 Stop", command=stop_listening,
    bg="#cc3333", fg="white", font=("Helvetica", 14, "bold"), width=10, height=2, relief="flat"
)
stop_btn.grid(row=0, column=1, padx=10)

# Chat box (smaller area now)
chat_box = scrolledtext.ScrolledText(
    root, wrap=tk.WORD, width=90, height=15, bg="#2b2b3d", fg="white", font=("Helvetica", 12)
)
chat_box.pack(padx=10, pady=20)

# Status bar
status_label = tk.Label(root, text="🔴 Idle", font=("Helvetica", 13, "bold"), bg="#1e1e2f", fg="white")
status_label.pack(pady=5)

# Start Garbis blinking animation
blink()

root.mainloop()
