import pyttsx3

def speak_str(text):
    engine = pyttsx3.init()

#com.apple.eloquence.en-GB.Eddy
    #engine.setProperty('voice', 'female')

    engine.say(text)
    engine.runAndWait()

if __name__ == '__main__':
    speak_str("Hello, I am Garbis AI.")
