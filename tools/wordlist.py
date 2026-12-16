"""Shared parsing for words.txt (used by build_audio.py and check.py)."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORDS = ROOT / "words.txt"
AUDIO = ROOT / "audio"
FIELDS = ["tier", "word", "pos", "lang", "definition", "sentence", "tip", "say"]
KINDS = ["w", "d", "s", "o"]


def slug(word):
    return re.sub(r"[^a-z]", "", word.lower())


def parse(path=WORDS):
    """Yield (line_number, raw_fields, entry_dict) for each data line."""
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        parts = [p.strip() for p in s.split("|")]
        entry = dict(zip(FIELDS, parts + [""] * (len(FIELDS) - len(parts))))
        yield n, parts, entry


def clip_texts(e):
    """The text spoken in each clip for one entry."""
    word = e["word"]
    spoken = e["say"] or word
    sentence = e["sentence"]
    if e["say"]:
        sentence = re.sub(re.escape(word), e["say"], sentence, flags=re.I)
    lang = e["lang"]
    if lang.lower() == "uncertain":
        origin = "The origin of this word is uncertain."
    else:
        origin = f"The word {spoken} comes from {lang}."
    return {
        "w": spoken,
        "d": f"{spoken}, {e['pos']}. {e['definition'].rstrip('.')}.",
        "s": sentence,
        "o": origin,
    }
