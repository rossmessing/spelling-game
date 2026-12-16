# Spelling Bee Practice

A free, static web game for spelling bee practice and vocabulary building, made for a tablet (Kindle Fire / Silk browser). No server code, no accounts: progress is saved in the browser.

- **Spell**: hear a word (plus its definition, a sentence, and its origin on request) and type it. 10 words per round. Missed words come back at the end of the round, and again on later days.
- **Meanings**: see and hear a word, then pick its definition from four choices.

Words are scheduled with Leitner boxes: a word you get right comes back after 1, then 3, then 7 days; a miss sends it back to today. A word counts as *mastered* once it reaches box 3. The level goes up once 80% of a level's words are mastered.

## Run locally

Browsers block loading `words.txt` from a `file://` page, so use a local server:

```sh
python3 -m http.server
# then open http://localhost:8000
```

## Add or edit words

Edit `words.txt`. One word per line:

```
tier|word|pos|lang|definition|sentence|tip|say
```

- `tier` 1-5 (difficulty), `pos` part of speech, `lang` language of origin (or `uncertain`).
- The definition must not contain the word; the sentence must contain it exactly once.
- `tip` (optional) is shown after an attempt. It is never spoken.
- `say` (optional) is a respelling that only changes how the voice pronounces the word, e.g. `gnocchi` → `nohkee`. Write it as one or two plain words without hyphens; hyphenated syllables get choppy, over-stressed speech.

Then generate the audio and validate:

```sh
tools/.venv/bin/python tools/build_audio.py      # only makes clips that don't exist yet
python3 tools/check.py                           # checks the data and that every clip exists
```

Changed a word's `say`, definition, or sentence? Rebuild just that word's clips:

```sh
tools/.venv/bin/python tools/build_audio.py --word gnocchi
```

To check what the voice will say before generating, look at the phonemes (Piper uses espeak-ng for this): `espeak-ng -v en-us -q --ipa "nohkee"`.

## One-time audio setup

```sh
python3 -m venv tools/.venv
tools/.venv/bin/pip install "sherpa-onnx<2" numpy   # 2.x dropped the built-in phonemizer
brew install ffmpeg                                 # needs libmp3lame (included)
mkdir -p tools/models && cd tools/models
curl -LO https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-en_US-lessac-medium.tar.bz2
tar xjf vits-piper-en_US-lessac-medium.tar.bz2 && rm vits-piper-en_US-lessac-medium.tar.bz2
```

The voice is Piper's `en_US-lessac-medium`, run offline. `tools/models/` and `tools/.venv/` are not committed.

## Deploy (GitHub Pages)

Push to GitHub, then Settings → Pages → Deploy from a branch → `main` / root. All paths are relative, so it works under `https://<user>.github.io/<repo>/`.

## Files

```
index.html            the game (HTML, CSS, JS in one file)
words.txt             word data
audio/                <slug>_w|_d|_s|_o.mp3: word, definition, sentence, origin
tools/build_audio.py  words.txt -> audio/*.mp3
tools/check.py        validation
tools/wordlist.py     shared parser
```
