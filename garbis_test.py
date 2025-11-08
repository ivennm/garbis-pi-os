import threading
import tkinter as tk
from tkinter import scrolledtext
from gemini_api import generate_response
from voice import speak_str
import speech_recognition as sr


r = sr.Recognizer()

def record_text():
    with sr.Microphone() as source:
        print("🎤 Say something...")
        r.adjust_for_ambient_noise(source)
        audio = r.listen(source)

    try:
        print("🧠 Recognizing...")
        text = r.recognize_google(audio)
        #print("✅ You said:", text)
        return text
    except sr.UnknownValueError:
        print("❌ Could not understand audio")
        return None
    except sr.RequestError as e:
        print("⚠️ Could not request results:", e)
        return None 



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

# ---- MAIN LOGIC ----
def listen_loop():
    global listening
    while listening:
        try:
            garbis_data = personality + str(memory) + ", Knowing all this answer the following prompt: "
            user_input = record_text()
            if not listening or user_input is None:
                break

            update_status("Thinking...")
            chat_box.insert(tk.END, f"\n🧍 You: {user_input}\n")
            chat_box.see(tk.END)

            prompt = garbis_data + user_input
            response = generate_response(prompt)

            memory[user_input] = response
            if len(memory) > 15:
                memory.pop(next(iter(memory)))

            chat_box.insert(tk.END, f"🤖 Garbis: {response}\n")
            chat_box.see(tk.END)

            speak_str(response.replace('*', ''))
            update_status("Listening...")

        except Exception as e:
            chat_box.insert(tk.END, f"⚠️ Error: {e}\n")
            update_status("Error — check mic or internet.")
            break

    update_status("Stopped.")


# ---- BUTTON HANDLERS ----
def start_listening():
    global listening
    if not listening:
        listening = True
        update_status("Listening...")
        threading.Thread(target=listen_loop, daemon=True).start()

def stop_listening():
    global listening
    listening = False
    update_status("Stopped.")

# ---- UI HELPERS ----
def update_status(text):
    status_label.config(text=f"🟢 {text}" if 'Listening' in text else f"🔴 {text}")
    root.update_idletasks()


# ---- TKINTER UI ----
root = tk.Tk()
root.title("🤖 Garbis — Your AI Companion")
root.geometry("800x600")
root.configure(bg="#1e1e2f")

title_label = tk.Label(root, text="Garbis", font=("Helvetica", 24, "bold"), fg="#00ffcc", bg="#1e1e2f")
title_label.pack(pady=10)

chat_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=90, height=25, bg="#2b2b3d", fg="white", font=("Helvetica", 12))
chat_box.pack(padx=10, pady=10)

frame = tk.Frame(root, bg="#1e1e2f")
frame.pack()

start_btn = tk.Button(frame, text="🎙️ Start Listening", command=start_listening, bg="#00cc99", fg="white", font=("Helvetica", 12), width=18)
start_btn.grid(row=0, column=0, padx=5)

stop_btn = tk.Button(frame, text="🛑 Stop", command=stop_listening, bg="#cc3333", fg="white", font=("Helvetica", 12), width=10)
stop_btn.grid(row=0, column=1, padx=5)

status_label = tk.Label(root, text="🔴 Idle", font=("Helvetica", 12), bg="#1e1e2f", fg="white")
status_label.pack(pady=5)

root.mainloop()
