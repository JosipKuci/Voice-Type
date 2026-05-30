# VoiceType

Speech-to-keypress accessibility tool. Say words out loud — they get typed or trigger key actions on your OS. Uses Google Web Speech API (free, no API key, requires internet). Designed for Croatian/Serbian speakers.

---

## Setup

```bash
pip install -r requirements.txt
```

> **If `pyaudio` fails on Windows:**
> ```bash
> pip install pipwin
> pipwin install pyaudio
> ```
> Or run `python setup.py` which handles this automatically.

---

## Run

```bash
python voice_typer.py
```

The program calibrates your microphone for ~1.5 seconds on startup, then starts listening.

---

## How it works

Everything you say gets typed as-is — including Croatian diacritics (č, ć, š, ž, đ). Special trigger phrases are intercepted before typing and perform key actions instead.

---

## Commands

### Program control

| Say | Action |
|-----|--------|
| `Zaustavi program` | **Hibernate** — stops typing anything, but keeps listening for "Pokreni program" |
| `Pokreni program` | **Resume** — starts typing again after hibernation |

---

### Keyboard actions

| Say | Key pressed |
|-----|-------------|
| `enter` | Enter |
| `space` | Space |
| `backspace` | Backspace |
| `brisanje` | Backspace |
| `delete` | Delete |
| `izbriši` | Delete |
| `tabulator` / `tab` | Tab |
| `escape` / `izlaz` | Escape |
| `gore` | Arrow Up |
| `dolje` | Arrow Down |

---

### Single letter

| Say | Action |
|-----|--------|
| `Slovo A` | Types only the letter after "slovo" — useful when you want one character without any surrounding text |

Example: saying `Slovo b` types `b`.

---

### Hold key down

Holds a key until you say **stop** or **pusti slovo**. While held, the key repeats automatically (like physically holding it on a keyboard).

| Say | Action |
|-----|--------|
| `Drži slovo A` | Holds down the letter A |
| `pusti slovo` | Releases the currently held key |
| `stop` | Releases the currently held key |

Example: `Drži slovo j` holds `j`, which in most games/apps keeps moving right. Say `stop` to release.

---

### Movement (WASD) — for games or apps using WASD controls

Each command holds the corresponding key down until you say `stop` or `pusti slovo`.

| Say | Holds key | Notes |
|-----|-----------|-------|
| `naprijed` / `napred` / `forward` | **W** | Croatian / Serbian / English |
| `nazad` / `dolje` / `dole` / `backward` / `back` | **S** | Croatian / Serbian / English |
| `lijevo` / `levo` / `left` | **A** | Croatian / Serbian / English |
| `desno` / `right` | **D** | Croatian / English |
| `stop` / `pusti slovo` | — | Releases whichever key is currently held |

---

## Tuning

Edit these values at the top of `voice_typer.py`:

| Variable | Default | Effect |
|----------|---------|--------|
| `PAUSE_THRESHOLD` | `0.5` | Seconds of silence before sending audio to STT. Lower = faster response but may cut sentences short. Raise if it cuts you off mid-sentence. |
| `NON_SPEAKING_DURATION` | `0.4` | Silence kept at end of phrase. |
| `ENERGY_THRESHOLD` | `300` | Mic sensitivity. Lower = picks up quieter speech, also more background noise. |
| `KEY_REPEAT_INITIAL` | `0.5` | Delay before hold-key repeat starts (seconds). |
| `KEY_REPEAT_RATE` | `0.03` | Interval between repeated keypresses while holding (~30/sec). |

---

## Notes

- Requires an internet connection (Google STT).
- No API key needed — uses the same free backend as [speechtexter.com](https://www.speechtexter.com).
- Croatian diacritics (č, ć, š, ž, đ) are typed correctly via Unicode input.
- Only one key can be held at a time. Holding a new key automatically releases the previous one.
