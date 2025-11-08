import os

def speak_str(text):
    os.system(f'espeak "{text}"')


if __name__ == '__main__':
    speak_str("Hello, I am Garbis AI.")
