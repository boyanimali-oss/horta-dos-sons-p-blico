"""Trilha da abertura (original): fanfarra de entrada + loop animado em Sol maior, 138 BPM."""
import os
import subprocess
import numpy as np
from music import SR, square, triangle, env, midi, hz, write_wav

BPM = 138
S16 = 60 / BPM / 4
BAR = S16 * 16

INTRO = [
    [("G4", 2), ("B4", 2), ("D5", 2), ("G5", 6), ("-", 4)],
    [("F#5", 2), ("G5", 2), ("A5", 2), ("B5", 2), ("D6", 8)],
]
INTRO_CH = ["G", "D"]
LOOP = [
    [("B5", 2), ("B5", 2), ("A5", 2), ("G5", 2), ("D5", 4), ("G5", 4)],
    [("A5", 2), ("A5", 2), ("B5", 2), ("A5", 2), ("F#5", 4), ("D5", 4)],
    [("G5", 2), ("A5", 2), ("B5", 4), ("E6", 4), ("D6", 4)],
    [("C6", 2), ("B5", 2), ("A5", 2), ("G5", 2), ("E5", 4), ("G5", 4)],
    [("B5", 2), ("D6", 2), ("B5", 2), ("G5", 2), ("D6", 4), ("B5", 4)],
    [("A5", 2), ("F#5", 2), ("A5", 2), ("D6", 2), ("C6", 4), ("A5", 4)],
    [("G5", 2), ("E5", 2), ("G5", 2), ("C6", 2), ("B5", 2), ("A5", 2), ("G5", 2), ("E5", 2)],
    [("F#5", 4), ("A5", 4), ("D6", 6), ("-", 2)],
    [("E5", 2), ("G5", 2), ("B5", 2), ("E6", 2), ("D6", 4), ("B5", 4)],
    [("C6", 2), ("B5", 2), ("A5", 2), ("G5", 2), ("A5", 4), ("E5", 4)],
    [("D5", 2), ("G5", 2), ("B5", 2), ("D6", 2), ("G6", 4), ("D6", 4)],
    [("F#6", 2), ("E6", 2), ("D6", 2), ("C6", 2), ("A5", 4), ("F#5", 4)],
    [("E5", 2), ("G5", 2), ("C6", 2), ("E6", 2), ("D6", 2), ("C6", 2), ("B5", 2), ("A5", 2)],
    [("A5", 2), ("B5", 2), ("C6", 2), ("D6", 2), ("F#6", 4), ("A6", 4)],
    [("G6", 8), ("D6", 4), ("B5", 4)],
    [("G5", 2), ("A5", 2), ("B5", 2), ("D6", 2), ("B5", 2), ("A5", 2), ("G5", 2), ("D5", 2)],
]
LOOP_CH = ["G", "D", "Em", "C", "G", "D", "C", "D", "Em", "C", "G", "D", "C", "D", "G", "G"]
CH = {"G": ("G", [0, 4, 7]), "D": ("D", [0, 4, 7]), "Em": ("E", [0, 3, 7]), "C": ("C", [0, 4, 7])}


def place(buf, start, sig, wrap):
    s = int(round(start * SR))
    end = s + len(sig)
    if end <= len(buf):
        buf[s:end] += sig
    elif wrap:
        k = len(buf) - s
        buf[s:] += sig[:k]
        buf[:end - len(buf)] += sig[k:]
    else:
        buf[s:] += sig[:len(buf) - s]


def drum_kit(rng):
    kn = int(0.16 * SR)
    t = np.arange(kn) / SR
    kick = np.sin(2 * np.pi * (50 + 110 * np.exp(-t * 35)) * t) * np.exp(-t * 16)
    sn = int(0.13 * SR)
    snare = (rng.uniform(-1, 1, sn) * 0.8 + 0.4 * np.sin(2 * np.pi * 190 * np.arange(sn) / SR)) \
        * np.exp(-np.arange(sn) / SR * 24)
    hn = int(0.035 * SR)
    hat = np.diff(rng.uniform(-1, 1, hn + 1)) * np.exp(-np.arange(hn) / SR * 110)
    cn = int(1.2 * SR)
    crash = np.diff(rng.uniform(-1, 1, cn + 1)) * np.exp(-np.arange(cn) / SR * 3.2)
    return kick, snare, hat, crash


def render(melody, chords, wrap, intro=False, tail=0.0):
    n = int(round((BAR * len(melody) + tail) * SR))
    lead, bass, arp, drums = (np.zeros(n) for _ in range(4))
    rng = np.random.default_rng(3)
    kick, snare, hat, crash = drum_kit(rng)
    t = 0.0
    for bar in melody:
        for note, dur in bar:
            m = midi(note)
            ln = dur * S16
            if m is not None:
                k = int(ln * SR * (0.98 if dur >= 6 else 0.85))
                sig = square(hz(m), k, 0.25, vib=0.005 * hz(m) if dur >= 6 else 0) * env(k, d=0.06, s=0.6, r=0.03)
                sig += 0.4 * square(hz(m) * 1.004, k, 0.5) * env(k, d=0.04, s=0.35)
                place(lead, t, sig, wrap)
                # eco curto (dá brilho)
                place(lead, t + S16 * 1.5, sig * 0.22, wrap)
            t += ln
    for b, c in enumerate(chords):
        root, iv = CH[c]
        r = midi(root + "2")
        for i in range(8):  # baixo em colcheias, oitavando
            k = int(S16 * 2 * SR * 0.85)
            note = r + (12 if i % 2 else 0)
            place(bass, b * BAR + i * 2 * S16, triangle(hz(note), k) * env(k, d=0.08, s=0.8), wrap)
        for i in range(16):  # arpejo em semicolcheias
            note = midi(root + "4") + [iv[0], iv[1], iv[2], iv[1] + 12 if i % 8 > 3 else iv[1]][i % 4]
            k = int(S16 * SR * 0.6)
            place(arp, b * BAR + i * S16, square(hz(note), k, 0.125) * env(k, d=0.03, s=0.3, r=0.015), wrap)
        st = b * BAR
        if intro and b == len(chords) - 1:
            for i in range(16):  # rufada crescendo
                place(drums, st + i * S16, snare * (0.12 + 0.03 * i), wrap)
        else:
            for pos in (0, 6, 8, 11):
                place(drums, st + pos * S16, kick * 0.9, wrap)
            for pos in (4, 12):
                place(drums, st + pos * S16, snare * 0.45, wrap)
            for pos in range(0, 16, 2):
                place(drums, st + pos * S16, hat * (0.28 if pos % 4 == 2 else 0.18), wrap)
            for pos in range(1, 16, 4):
                place(drums, st + pos * S16, hat * 0.1, wrap)
        if b == 0 and not intro:
            place(drums, st, crash * 0.25, wrap)
    if intro:
        place(drums, 0, crash * 0.3, False)
    return lead * 0.22 + bass * 0.30 + arp * 0.08 + drums * 0.42


def build(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    intro = render(INTRO, INTRO_CH, wrap=False, intro=True)
    loop = render(LOOP, LOOP_CH, wrap=True)
    peak = max(np.max(np.abs(intro)), np.max(np.abs(loop)))
    intro, loop = intro / peak * 0.85, loop / peak * 0.85
    files = {"abertura_intro": intro, "abertura_loop": loop,
             "previa_abertura_completa": np.concatenate([intro, loop, loop])}
    for name, x in files.items():
        wav = os.path.join(out_dir, f"{name}.wav")
        write_wav(wav, x)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libvorbis", "-q:a", "5",
                        os.path.join(out_dir, f"{name}.ogg")], check=False)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-c:a", "libmp3lame", "-b:a", "192k",
                        os.path.join(out_dir, f"{name}.mp3")], check=False)
        if name.startswith("previa"):
            os.remove(wav)
    return len(intro) / SR, len(loop) / SR


if __name__ == "__main__":
    print(build("/home/claude/fazenda/out/titulo_tmp"))
