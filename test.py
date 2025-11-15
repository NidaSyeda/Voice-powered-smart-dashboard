import speech_recognition as sr

recognizer = sr.Recognizer()

print("🎤 Testing microphone...")
print("Speak something...")

try:
    with sr.Microphone() as source:
        print("Listening...")
        audio = recognizer.listen(source, timeout=5)
        text = recognizer.recognize_google(audio)
        print(f"✅ You said: {text}")
except Exception as e:
    print(f"❌ Error: {e}")