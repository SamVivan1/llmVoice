import pyttsx3
import speech_recognition as sr
import playsound
from datetime import datetime
from google import genai
from dotenv import load_dotenv
import time
import os

load_dotenv()

# === Setup Voice Engine ===
engine = pyttsx3.init(driverName='sapi5')

# === Setup Gemini ===
client = genai.Client()

# === Global Config ===
WAKE_WORD = "jarvis"
SLEEP_TIMEOUT = 5  # detik tanpa suara sebelum tidur
START_SOUND = "start_sound.mp3"
SLEEP_SOUND = "start_sound.mp3"

# === Basic Voice ===
def speak(text):
    print(f"\033[32mJarvis:\033[0m {text}")
    engine.say(text)
    engine.runAndWait()

# === Recognizer ===
recognizer = sr.Recognizer()

def transcribe_audio(source):
    audio = recognizer.listen(source, phrase_time_limit=8)
    try:
        text = recognizer.recognize_google(audio)
        return text.lower()
    except sr.UnknownValueError:
        return None
    except sr.RequestError:
        speak("Network error.")
        return None

def generate_response(prompt):
    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[prompt]
        )
        return response.candidates[0].content.parts[0].text
    except Exception as e:
        return f"Error from Gemini: {e}"

def get_time_and_date():
    now = datetime.now()
    return now.strftime("%H:%M"), now.strftime("%Y-%m-%d")

# === MAIN LOOP ===
def main():
    speak("Jarvis system online.")
    asleep = False
    last_active = time.time()

    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source)

        while True:
            try:
                if asleep:
                    print("\033[33m[Sleeping... say 'Jarvis' to wake me up]\033[0m")
                else:
                    print("\033[36m[Listening...]\033[0m")

                audio = recognizer.listen(source, timeout=5, phrase_time_limit=5)
                try:
                    text = recognizer.recognize_google(audio).lower()
                except:
                    text = None

                if text:
                    print(f"\033[34mYou said: {text}\033[0m")
                    last_active = time.time()

                    # === WAKE UP ===
                    if WAKE_WORD in text and asleep:
                        playsound.playsound(START_SOUND)
                        speak("I'm awake, how can I help?")
                        asleep = False
                        continue

                    # === COMMAND ===
                    if not asleep:
                        if "goodbye" in text or "sleep" in text:
                            playsound.playsound(SLEEP_SOUND)
                            speak("Going to sleep.")
                            asleep = True
                            continue
                        elif "time" in text:
                            t, d = get_time_and_date()
                            response = f"The current time is {t}, on date {d}."
                        else:
                            response = generate_response(text)
                        speak(response)

                # === Auto sleep if idle ===
                if not asleep and time.time() - last_active > SLEEP_TIMEOUT:
                    playsound.playsound(SLEEP_SOUND)
                    speak("I'm going to sleep now.")
                    asleep = True

            except sr.WaitTimeoutError:
                # No sound detected in timeout window
                if not asleep and time.time() - last_active > SLEEP_TIMEOUT:
                    playsound.playsound(SLEEP_SOUND)
                    speak("I'm going to sleep now.")
                    asleep = True
                continue
            except KeyboardInterrupt:
                speak("System interrupted, restarting loop...")
                time.sleep(1)
                continue
            except Exception as e:
                print(f"Error: {e}")
                time.sleep(1)

if __name__ == "__main__":
    main()
