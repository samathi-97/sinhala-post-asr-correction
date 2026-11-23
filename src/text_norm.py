"""Text normalisation for Sinhala ASR scoring and evaluation-set filtering.

normalise(): used on references, ASR output and corrected output before every metric.
is_sinhala_only(): used to keep evaluation utterances that contain only Sinhala words.
"""
import unicodedata


def normalise(text: str) -> str:
    """NFC; drop format/control chars (ZWJ, ZWNJ, ZWSP, stray bytes);
    punctuation and symbols -> space; lowercase; single spaces."""
    out = []
    for ch in unicodedata.normalize("NFC", text):
        cat = unicodedata.category(ch)
        if cat in ("Cf", "Cc"):          # ZWJ U+200D, ZWNJ U+200C, ZWSP U+200B, \x94 ...
            continue
        out.append(" " if cat[0] in "PS" else ch)  # . , ? ! " ' “ ” – / ~ + % & @ » ...
    return " ".join("".join(out).lower().split())


def is_sinhala_only(text: str) -> bool:
    """True if, after normalisation, every character is Sinhala (U+0D80-U+0DFF) or a space.
    Excludes English words, digits and garbled characters such as ª or µ."""
    n = normalise(text)
    return bool(n) and all(c == " " or 0x0D80 <= ord(c) <= 0x0DFF for c in n)
