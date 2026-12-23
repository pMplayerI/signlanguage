from flask import render_template
import os
import unicodedata

import requests
def Trang_chu():
    return render_template("index.html")

API_URL = "https://api-inference.huggingface.co/models/facebook/mms-tts-vie"
HF_TOKEN = os.environ.get("HF_TOKEN", "")
headers = {"Authorization": f"Bearer {HF_TOKEN}"} if HF_TOKEN else {}
def query(payload):
        response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
        is_audio = response.ok and response.headers.get("content-type", "").startswith("audio/")
        return response.content if is_audio else None
def create_sound(text):
    """Reads the text aloud into static/audio.mp3. Returns False when the speech service gave no audio."""
    text = text.strip()
    if not text:
        return False
    audio = query({"inputs": text})
    if audio is None:
        return False
    with open(os.path.join(os.path.dirname(__file__), "static", "audio.mp3"), "wb") as f:
        f.write(audio)
    return True


# Keys that change the shape of a vowel, and keys that add a tone, as combining Unicode marks.
SHAPES = {"^": ("aeo", "\u0302"), "@": ("a", "\u0306"), ",": ("ou", "\u031b")}
TONES = {"/": "\u0301", "\\": "\u0300", "?": "\u0309", "~": "\u0303", ".": "\u0323"}
VOWELS = "aeiouy"
SECOND_VOWEL_PAIRS = ("oa", "oe", "uy")


def base_letter(letter):
    return unicodedata.normalize("NFD", letter)[0]


def add_mark(letter, mark, replaced):
    """Puts a mark on a letter, taking off any mark of the same kind first."""
    base, *marks = [c for c in unicodedata.normalize("NFD", letter) if c not in replaced]
    # Shape before tone: Unicode only joins them into one character in that order.
    marks = sorted([*marks, mark], key=lambda c: c in TONES.values())
    return unicodedata.normalize("NFC", base + "".join(marks))


def tone_position(syllable):
    """Index of the vowel that carries the tone in Vietnamese spelling, or None without a vowel."""
    plain = "".join(base_letter(c) for c in syllable)
    start = 0
    if plain.startswith("qu") or (plain.startswith("gi") and len(plain) > 2 and plain[2] in VOWELS):
        start = 2
    vowels = [i for i in range(start, len(plain)) if plain[i] in VOWELS]
    if not vowels:
        return None
    shape_marks = {mark for _, mark in SHAPES.values()}
    shaped = [i for i in vowels if shape_marks & set(unicodedata.normalize("NFD", syllable[i]))]
    if shaped:
        return shaped[-1]
    if len(vowels) == 1:
        return vowels[0]
    ends_with_consonant = vowels[-1] < len(plain) - 1
    pair = plain[vowels[0]:vowels[0] + 2]
    if len(vowels) == 3 or ends_with_consonant or pair in SECOND_VOWEL_PAIRS:
        return vowels[1]
    return vowels[0]


def conv_vie(key_word, m):
    """Applies one recognised sign to the text typed so far."""
    if key_word == "space":
        return m + " " if m else m
    if key_word == "ok":
        return m + "_" if m else m
    if key_word == "delete":
        return m[:-1]
    if key_word not in SHAPES and key_word not in TONES:
        return m + key_word

    start = max(m.rfind(" "), m.rfind("_")) + 1
    syllable = m[start:]
    if key_word in TONES:
        position = tone_position(syllable)
        mark, replaced = TONES[key_word], set(TONES.values())
    else:
        letters, mark = SHAPES[key_word]
        position = next((i for i in reversed(range(len(syllable))) if base_letter(syllable[i]) in letters), None)
        replaced = {shape for _, shape in SHAPES.values()}
    if position is None:
        return m
    return m[:start] + syllable[:position] + add_mark(syllable[position], mark, replaced) + syllable[position + 1:]
