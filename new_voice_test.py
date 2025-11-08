from vosk import Model, KaldiRecognizer
import pyaudio
import json

# Path to the model you downloaded
model_path = "/home/iven/vosk-models/vosk-model-small-en-us-0.15"

print("⏳ Loading Vosk model...")
model = Model(model_path)
rec = KaldiRecognizer(model, 16000)

p = pyaudio.PyAudio()
stream = p.open(format=pyaudio.paInt16, channels=1, rate=16000,
                input=True, frames_per_buffer=8192)
stream.start_stream()

print("🎤 Speak now (Ctrl+C to stop)...")

try:
    while True:
        data = stream.read(4096, exception_on_overflow=False)
        if rec.AcceptWaveform(data):
            result = json.loads(rec.Result())
            text = result.get("text", "")
            if text.strip():
                print("🗣️", text)
except KeyboardInterrupt:
    print("\n🛑 Stopped by user.")
