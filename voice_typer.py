"""
VoiceType - Croatian speech → keypress for accessibility
Uses Google Web Speech API (free, same engine as speechtexter.com), language hr-HR.

Requirements:
    pip install SpeechRecognition pyaudio pynput

    If pyaudio fails on Windows:
        pip install pipwin && pipwin install pyaudio
"""

import sys
import threading
import time

import speech_recognition as sr
from pynput.keyboard import Controller, Key

# ── Config ─────────────────────────────────────────────────────────────────────

LANGUAGE = "hr-HR"
ENERGY_THRESHOLD = 300
PAUSE_THRESHOLD = 0.5       # seconds of silence before phrase ends
NON_SPEAKING_DURATION = 0.4
PHRASE_LIMIT = None         # no hard time limit

KEY_REPEAT_INITIAL = 0.5    # seconds before key repeat starts (matches Windows default)
KEY_REPEAT_RATE = 0.03      # seconds between repeats (~30 chars/sec)

# ── Special command words → key ────────────────────────────────────────────────
# Everything else gets typed as-is (including spaces between words).

COMMANDS: dict = {
    "space":      " ",
    "enter":      Key.enter,
    "backspace":  Key.backspace,
    "brisanje":   Key.backspace,
    "delete":     Key.delete,
    "izbriši":    Key.delete,
    "tabulator":  Key.tab,
    "tab":        Key.tab,
    "escape":     Key.esc,
    "izlaz":      Key.esc,
    "dolje":      Key.down,   # press once (arrow); overridden to hold-S when used as movement
}

# ── Keyboard ───────────────────────────────────────────────────────────────────

kb = Controller()
_hibernated = False
_held_key: str | None = None
_hold_thread: threading.Thread | None = None
_hold_stop = threading.Event()

def press_key(key):
    try:
        kb.press(key)
        kb.release(key)
    except Exception as e:
        print(f"[error] {e}")

def _repeat_loop(char: str):
    """Background thread: types char repeatedly to simulate OS key-repeat."""
    time.sleep(KEY_REPEAT_INITIAL)
    while not _hold_stop.is_set():
        try:
            kb.type(char)
        except Exception:
            break
        time.sleep(KEY_REPEAT_RATE)

def hold_key(char: str):
    global _held_key, _hold_thread
    release_held()
    _held_key = char
    _hold_stop.clear()
    # Type once immediately, then start repeat thread
    try:
        kb.type(char)
        print(f"[hold]  '{char}' (repeating)")
    except Exception as e:
        print(f"[error] hold failed: {e}")
        return
    _hold_thread = threading.Thread(target=_repeat_loop, args=(char,), daemon=True)
    _hold_thread.start()

def release_held():
    global _held_key, _hold_thread
    if _held_key is not None:
        _hold_stop.set()
        if _hold_thread:
            _hold_thread.join(timeout=0.5)
        print(f"[release] '{_held_key}'")
        _held_key = None
        _hold_thread = None

# ── Speech callback ────────────────────────────────────────────────────────────

def on_speech(recognizer: sr.Recognizer, audio: sr.AudioData):
    try:
        text = recognizer.recognize_google(audio, language=LANGUAGE).strip()
    except sr.UnknownValueError:
        return
    except sr.RequestError as e:
        print(f"[error] Google STT: {e}")
        return

    print(f"[heard] '{text}'")

    lower = text.lower()

    # Wake from hibernation — always checked regardless of state
    if "pokreni program" in lower:
        global _hibernated
        _hibernated = False
        print("[VoiceType] Resumed.")
        return

    # While hibernated, ignore everything except "pokreni program"
    if _hibernated:
        return

    # Hibernate — stop acting on speech until "pokreni program"
    if "zaustavi program" in lower:
        release_held()
        _hibernated = True
        print("[VoiceType] Hibernated. Say 'Pokreni program' to resume.")
        return

    # Movement hold commands (WASD) — Croatian / Serbian / English
    _movement = {
        # W — forward
        "naprijed": "w",   # Croatian
        "napred":   "w",   # Serbian
        "forward":  "w",   # English
        "up":       "w",   # English
        "gore":     "w",   # Croatian/Serbian
        # S — backward
        "nazad":    "s",   # Croatian/Serbian
        "dolje":    "s",   # Croatian
        "dole":     "s",   # Serbian
        "backward": "s",   # English
        "back":     "s",   # English
        # A — left
        "lijevo":   "a",   # Croatian
        "levo":     "a",   # Serbian
        "left":     "a",   # English
        # D — right
        "desno":    "d",   # Croatian/Serbian
        "right":    "d",   # English
    }
    if lower in _movement:
        hold_key(_movement[lower])
        return

    # "stop" or "pusti slovo" — release held key
    if lower in ("stop", "pusti slovo") or lower.startswith("pusti slovo"):
        release_held()
        return

    # "drži slovo X" — hold down key X
    if lower.startswith("drži slovo ") or lower.startswith("drži slovo "):
        letter = text[len("drži slovo "):].strip()
        if letter:
            hold_key(letter[0])  # take first character only
        return

    # "slovo X" — type just the letter part, not the word "slovo"
    if lower.startswith("slovo "):
        letter = text[len("slovo "):].strip()
        if letter:
            try:
                kb.type(letter[0])  # type first character only
                print(f"[type]  '{letter[0]}'")
            except Exception as e:
                print(f"[error] type failed: {e}")
        return

    # Exact command match
    if lower in COMMANDS:
        print(f"[cmd]   {lower}")
        press_key(COMMANDS[lower])
        return

    # Default: type everything verbatim
    try:
        kb.type(text)
        print(f"[type]  '{text}'")
    except Exception as e:
        print(f"[error] type failed: {e}")

# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    r = sr.Recognizer()
    r.energy_threshold = ENERGY_THRESHOLD
    r.pause_threshold = PAUSE_THRESHOLD
    r.non_speaking_duration = NON_SPEAKING_DURATION
    r.dynamic_energy_threshold = True

    mic = sr.Microphone()

    print("[VoiceType] Calibrating microphone...")
    with mic as source:
        r.adjust_for_ambient_noise(source, duration=1.5)
    print(f"[VoiceType] Threshold: {r.energy_threshold:.0f}")
    print("[VoiceType] Listening... (Ctrl+C to stop)")
    print("[VoiceType] Commands: enter / backspace / delete / tab / escape / gore / dolje")
    print("[VoiceType] Movement: naprijed(W) / nazad(S) / lijevo(A) / desno(D)  →  holds key, say 'stop' to release")
    print("[VoiceType] Hold key:   'Drži slovo A'    →  holds A down")
    print("[VoiceType] Release:    'pusti slovo'     →  releases held key")
    print("[VoiceType] One letter: 'Slovo A'         →  types just A")
    print("[VoiceType] Hibernate:  'Zaustavi program' →  stop typing (still listens)")
    print("[VoiceType] Resume:     'Pokreni program'  →  resume typing\n")

    stop_listening = r.listen_in_background(
        mic,
        on_speech,
        phrase_time_limit=PHRASE_LIMIT,
    )

    try:
        while True:
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\n[VoiceType] Stopped.")
        release_held()
        stop_listening(wait_for_stop=False)

if __name__ == "__main__":
    main()
