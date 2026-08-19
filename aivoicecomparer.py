import pyaudio
import numpy as np
import matplotlib.pyplot as plt
import speech_recognition as sr
import threading
import wave

RATE = 16000
BUFFER = 1024
stop = threading.Event()

def enter():
    input()
    stop.set()

def record(name):
    stop.clear()
    p = pyaudio.PyAudio()
    s = p.open(format=pyaudio.paInt16, channels=1, rate=RATE, input=True, frames_per_buffer=BUFFER)
    frames = []
    threading.Thread(target=enter, daemon=True).start()
    spin = "|/-\\"
    i = 0
    print(f"\n🎤 {name} - Speak, then press Enter")
    while not stop.is_set():
        frames.append(s.read(BUFFER, exception_on_overflow=False))
        print("\b" + spin[i % 4], end="", flush=True)
        i += 1
    s.stop_stream()
    s.close()
    width = p.get_sample_size(pyaudio.paInt16)
    p.terminate()
    return b"".join(frames), width

def save_wav(file, data, width):
    with wave.open(file, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(width)
        w.setframerate(RATE)
        w.writeframes(data)

def analyze(data):
    x = np.frombuffer(data, np.int16)
    return x, len(x) / RATE, np.mean(np.abs(x)), np.max(np.abs(x))

def transcribe(data, width):
    try:
        r = sr.Recognizer()
        return r.recognize_google(sr.AudioData(data, RATE, width))
    except:
        return "[Could not transcribe]"

def record_test(name, wav, txt):
    data, width = record(name)
    save_wav(wav, data, width)
    x, duration, avg, peak = analyze(data)
    text = transcribe(data, width)
    with open(txt, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"\nDuration: {duration:.2f}s")
    print(f"Average amplitude: {avg:.0f}")
    print(f"Peak amplitude: {peak:.0f}")
    print(f"Transcription: {text}")
    return x, duration, avg, text

def main():
    print("🎤 VOICE ANALYSIS LAB")
    print(f"Rate: {RATE} Hz | Buffer: {BUFFER}")

    x1, d1, a1, t1 = record_test(
        "Recording 1: Speak NORMALLY",
        "speech.wav",
        "speech.txt"
    )

    print("\nChoose Recording 2:")
    print("1. Loud  2. Soft  3. Slow  4. Fast")
    choice = input("> ")
    styles = {"1": "LOUD", "2": "SOFT", "3": "SLOW", "4": "FAST"}
    style = styles.get(choice, "MODIFIED")

    x2, d2, a2, t2 = record_test(
        f"Recording 2: Speak {style}",
        "recording2.wav",
        "recording2.txt"
    )

    print("\n📊 COMPARISON")
    print(f"Duration: {d1:.2f}s vs {d2:.2f}s")
    print(f"Average amplitude: {a1:.0f} vs {a2:.0f}")
    print(f"Transcription 1: {t1}")
    print(f"Transcription 2: {t2}")

    plt.figure(figsize=(10, 6))
    plt.subplot(2, 1, 1)
    plt.plot(np.arange(len(x1)) / RATE, x1)
    plt.title("Recording 1 - Normal")
    plt.ylabel("Amplitude")

    plt.subplot(2, 1, 2)
    plt.plot(np.arange(len(x2)) / RATE, x2, color="red")
    plt.title(f"Recording 2 - {style}")
    plt.xlabel("Time (seconds)")
    plt.ylabel("Amplitude")

    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()