"""
One-time setup for VoiceType.
Run: python setup.py
"""

import subprocess
import sys


def pip(*packages):
    subprocess.check_call([sys.executable, "-m", "pip", "install", *packages])


def main():
    print("[setup] Installing SpeechRecognition and pynput...")
    pip("SpeechRecognition", "pynput")

    print("[setup] Installing pyaudio...")
    try:
        pip("pyaudio")
        print("[setup] pyaudio installed.")
    except subprocess.CalledProcessError:
        print("[setup] pyaudio pip install failed — trying pipwin...")
        try:
            pip("pipwin")
            subprocess.check_call([sys.executable, "-m", "pipwin", "install", "pyaudio"])
            print("[setup] pyaudio installed via pipwin.")
        except Exception as e:
            print(f"[setup] pipwin also failed: {e}")
            print()
            print("  Manual fix: download the correct .whl from")
            print("  https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio")
            print("  then: pip install PyAudio‑0.2.xx‑cpXX‑cpXX‑win_amd64.whl")
            sys.exit(1)

    print()
    print("[setup] Done. Run: python voice_typer.py")
    print()
    print("  Requires internet connection (uses Google STT, same as speechtexter.com)")
    print("  No API key needed.")


if __name__ == "__main__":
    main()
