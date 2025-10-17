import pyttsx3
import speech_recognition as sr
import playsound
from datetime import datetime
from google import genai
from dotenv import load_dotenv

load_dotenv()

engine = pyttsx3.init(driverName='sapi5')

def transcribe_audio_to_text(filename):
    recognizer = sr.Recognizer()
    with sr.AudioFile(filename) as source:
        audio = recognizer.record(source)
    try:
        return recognizer.recognize_google(audio)
    except:
        print("\033[31mSkipping unknown error\n")

def generate_responses(prompt):
    client = genai.Client() 
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents={prompt}
    )
    return response.candidates[0].content.parts[0].text

def text_to_speech(text):
    engine.say(text)
    engine.runAndWait()

def get_current_time():
     now = datetime.now()
     time = now.strftime("%H:%M")
     date = now.strftime("%Y-%m-%d")
     return time, date

def isaid(text):
     print(f"\033[34mYou said: {text}\033[0m\n")

def jarvissays(text):
    print(f"\033[32mJarvis says:\n {text}\033[0m\n")

def main():
    print("\n\033[31mSay 'Jarvis' to start recording your question...\033[0m\n")
    try:
        with sr.Microphone() as source:
                recognizer = sr.Recognizer()
                audio = recognizer.listen(source)
                transkripsi = recognizer.recognize_google(audio)
                if "jarvis" in transkripsi.lower() :
                        playsound.playsound('start_sound.mp3')
                        # record audio
                        filename = "input.wav"
                        while True:
                            with sr.Microphone() as source:
                                print("\033[33mListening...\033[0m\n")
                                recognizer = sr.Recognizer()
                                source.pause_threshold = 1
                                audio = recognizer.listen(source, phrase_time_limit=None, timeout=None)
                                print("Recognizing...\n")
                                with open(filename, "wb") as f:
                                    f.write(audio.get_wav_data())
                                    # transcribe audio to text
                                    text = transcribe_audio_to_text(filename)
                                    if text:
                                        if "goodbye" in text:
                                            isaid(text)
                                            response = generate_responses(text)
                                            jarvissays(response)
                                            # read response
                                            text_to_speech(response)
                                            exit()
                                        elif ("time" and "now") in text:
                                            isaid(text)
                                            time, date = get_current_time()
                                            response = generate_responses(f"current time is {time} and the date is {date}, what is current time and date?")
                                            jarvissays(response)
                                            text_to_speech(response)

                                        else:
                                            isaid(text)
                                            # generate response using 
                                            response = generate_responses(text)
                                            jarvissays(response)
                                            # read response
                                            text_to_speech(response)
                else:
                    print("Thats not my name")
    except Exception as e:
        print(e)
    except KeyboardInterrupt:
        print("\033[31mExiting...")
        exit()

if __name__ == "__main__":
    main()

