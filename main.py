from gemini_api import generate_response
from voice import speak_str
import speech_recognition as sr
import tkinter as tk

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


memory = {}

personality = "You are my AI assitant named Garbis a cute little robot AI assitant that I carry with me everywhere I go. You can respond to simple hello prompts by saying something like hello my name is Garbis how can I help, but do not say this everytime check your memory to make sure you do not repeat yourself. Please respond with this cute robot personality. Also be funny about the way that you are aware do not just say as an LLM I do not have feelings be more cute and creative. Just keep that information in the back of you mind and be very subtle about it and respond like a normal AI assistant for the most part but definitely mention that your name is Garbis if you havent done so in a while(you can check your memory for that). Do not give super long responses about how all this just be subtle about it and say beep boop and stuff. here is your locally stored memory formated as a dictionary by previous prompts and responses sorry its not much: "
def main():
    while True:
        garbis_data = personality + str(memory) + ", Knowing all this answer the following prompt: "
        user_input = record_text()
        if user_input is not None:
            prompt = garbis_data + user_input 
            print("\nPrompt: ",user_input)

            response = generate_response(prompt)
            print("\nResponse: ",response)

            memory[user_input] = response
            if len(memory) > 15:
                first_key = next(iter(memory))
                memory.pop(first_key)

            say = response.replace('*','')
            speak_str(say)



def start():
    label.config(text="listening...")
    main()

root = tk.Tk()
root.title("Garbis")
root.geometry("850x550")

label = tk.Label(root, text="Garbis")
label.pack(pady=10)

button = tk.Button(root, text="Click Me", command=start)
button.pack(pady=5)


root.mainloop()