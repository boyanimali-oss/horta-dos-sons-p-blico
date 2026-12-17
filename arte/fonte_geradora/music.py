"""Trilha original da Fazenda dos Fonemas (chiptune, loop contínuo) + efeitos sonoros."""
import os
import subprocess
import wave
import numpy as np

SR = 44100
BPM = 116
E8 = 60 / BPM / 2          # duração de uma colcheia
BAR = E8 * 8
NOTE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(n):
    if n == "-":
        return None
    name, octv = n[:-1], int(n[-1])
    acc = 1 if "#" in name else -1 if (len(name) > 1 and name[1] == "b") else 0
    return 12 * (octv + 1) + NOTE[name[0]] + acc


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env(n, a=0.005, d=0.06, s=0.6, r=0.04):
    t = np.arange(n) / SR
    e = np.ones(n) * s
    ai, di = int(a * SR), int(d * SR)
    e[:ai] = np.linspace(0, 1, max(1, ai))[:len(e[:ai])]
    e[ai:ai + di] = np.linspace(1, s, max(1, di))[:len(e[ai:ai + di])]
    ri = min(int(r * SR), n)
    e[n - ri:] *= np.linspace(1, 0, ri)
    return e


def square(f, n, duty=0.5, vib=0.0):
    t = np.arange(n) / SR
    ph = f * t + (vib * np.sin(2 * np.pi * 5.5 * t) * np.clip(t - 0.15, 0, None) * 2)
    return np.where((ph % 1) < duty, 1.0, -1.0)


def triangle(f, n):
    t = np.arange(n) / SR
    ph = (f * t) % 1
    return 4 * np.abs(ph - 0.5) - 1


def place(buf, start, sig):
    s = int(round(start * SR))
    end = s + len(sig)
    L = len(buf)
    if end <= L:
        buf[s:end] += sig
    else:  # dá a volta no fim do loop
        k = L - s
        buf[s:] += sig[:k]
        buf[:end - L] += sig[k:]


# ------------------------------------------------------------ COMPOSIÇÃO (original)
MELODY = [  # (nota, colcheias) — 16 compassos
    [("E5", 1), ("G5", 1), ("C6", 2), ("B5", 1), ("A5", 1), ("G5", 2)],
    [("A5", 2), ("E5", 1), ("C5", 1), ("E5", 2), ("A5", 2)],
    [("F5", 1), ("A5", 1), ("C6", 2), ("A5", 1), ("F5", 1), ("A5", 2)],
    [("G5", 3), ("F5", 1), ("E5", 2), ("D5", 2)],
    [("E5", 1), ("G5", 1), ("C6", 2), ("D6", 1), ("C6", 1), ("B5", 1), ("A5", 1)],
    [("C6", 1), ("B5", 1), ("A5", 2), ("E5", 2), ("G5", 2)],
    [("A5", 2), ("F5", 2), ("G5", 2), ("B5", 2)],
    [("C6", 4), ("-", 2), ("G5", 1), ("A5", 1)],
    [("A5", 2), ("C6", 1), ("A5", 1), ("F5", 2), ("A5", 2)],
    [("B5", 2), ("D6", 1), ("B5", 1), ("G5", 2), ("B5", 2)],
    [("G5", 1), ("B5", 1), ("E6", 2), ("D6", 1), ("B5", 1), ("G5", 2)],
    [("A5", 3), ("G5", 1), ("E5", 2), ("C5", 2)],
    [("F5", 1), ("G5", 1), ("A5", 2), ("C6", 2), ("A5", 2)],
    [("B5", 1), ("A5", 1), ("G5", 2), ("D5", 2), ("G5", 2)],
    [("E5", 1), ("G5", 1), ("C6", 1), ("E6", 1), ("D6", 2), ("C6", 2)],
    [("B5", 2), ("A5", 1), ("G5", 1), ("F5", 2), ("D5", 2)],
]
CHORDS = ["C", "Am", "F", "G", "C", "Am", "F|G", "C",
          "F", "G", "Em", "Am", "F", "G", "C", "G"]
CH = {"C": ("C", [0, 4, 7]), "Am": ("A", [0, 3, 7]), "F": ("F", [0, 4, 7]), "G": ("G", [0, 4, 7]),
      "Em": ("E", [0, 3, 7])}


def render_theme():
    total = int(round(BAR * 16 * SR))
    lead = np.zeros(total)
    bass = np.zeros(total)
    arp = np.zeros(total)
    drums = np.zeros(total)
    rng = np.random.default_rng(7)
    # melodia
    t = 0.0
    for bar in MELODY:
        for n, dur in bar:
            m = midi(n)
            ln = dur * E8
            if m is not None:
                k = int(ln * SR * 0.92)
                sig = square(hz(m), k, 0.25, vib=0.004 * hz(m) if dur >= 3 else 0) * env(k, d=0.08, s=0.55)
                sig += 0.35 * square(hz(m) * 1.003, k, 0.5) * env(k, d=0.05, s=0.3)  # leve chorus
                place(lead, t, sig)
            t += ln
    # baixo e arpejo
    for b, c in enumerate(CHORDS):
        parts = c.split("|")
        for pi, cname in enumerate(parts):
            root, iv = CH[cname]
            r = midi(root + "2")
            span = 8 // len(parts)
            pattern = [0, 7, 12, 7] if span == 8 else [0, 12]
            step = span // len(pattern)
            for i, off in enumerate(pattern):
                st = b * BAR + (pi * span + i * step) * E8
                k = int(step * E8 * SR * 0.9)
                place(bass, st, triangle(hz(r + off), k) * env(k, d=0.1, s=0.8))
            for i in range(span):
                st = b * BAR + (pi * span + i) * E8
                note = midi(root + "4") + iv[i % 3]
                k = int(E8 * SR * 0.5)
                place(arp, st, square(hz(note), k, 0.125) * env(k, d=0.04, s=0.25, r=0.02))
    # bateria
    kick_n = int(0.18 * SR)
    tk = np.arange(kick_n) / SR
    kick = np.sin(2 * np.pi * (55 + 90 * np.exp(-tk * 30)) * tk) * np.exp(-tk * 14)
    sn_n = int(0.14 * SR)
    snare = rng.uniform(-1, 1, sn_n) * np.exp(-np.arange(sn_n) / SR * 26)
    hh_n = int(0.04 * SR)
    hat = np.diff(rng.uniform(-1, 1, hh_n + 1)) * np.exp(-np.arange(hh_n) / SR * 90)
    for b in range(16):
        for beat in range(4):
            st = b * BAR + beat * 2 * E8
            if beat in (0, 2):
                place(drums, st, kick * 0.9)
            else:
                place(drums, st, snare * 0.35)
            place(drums, st + E8, hat * 0.25)
            place(drums, st, hat * 0.18)
    mix = lead * 0.22 + bass * 0.30 + arp * 0.07 + drums * 0.45
    return mix


def sfx():
    out = {}
    # moeda: dois bipes subindo
    a = square(hz(midi("B5")), int(0.07 * SR), 0.5) * env(int(0.07 * SR), d=0.02, s=0.7, r=0.01)
    b = square(hz(midi("E6")), int(0.22 * SR), 0.5) * env(int(0.22 * SR), d=0.05, s=0.5, r=0.12)
    out["moeda"] = np.concatenate([a, b]) * 0.35
    # pegar item: arpejo rápido
    parts = []
    for n in ("C5", "E5", "G5", "C6"):
        k = int(0.06 * SR)
        parts.append(square(hz(midi(n)), k, 0.25) * env(k, d=0.02, s=0.6, r=0.01))
    out["pegar_item"] = np.concatenate(parts) * 0.35
    # acerto (fanfarrinha)
    seq = [("C5", 0.1), ("E5", 0.1), ("G5", 0.1), ("C6", 0.35)]
    out["acerto"] = np.concatenate(
        [square(hz(midi(n)), int(d * SR), 0.5) * env(int(d * SR), d=0.05, s=0.6, r=0.05) for n, d in seq]) * 0.33
    # tentar de novo (suave, sem ser punitivo)
    seq = [("E5", 0.12), ("C5", 0.25)]
    out["tentar_de_novo"] = np.concatenate(
        [triangle(hz(midi(n)), int(d * SR)) * env(int(d * SR), d=0.05, s=0.6, r=0.08) for n, d in seq]) * 0.5
    # diálogo (bipe de letra)
    k = int(0.03 * SR)
    out["texto_letra"] = square(hz(midi("A5")), k, 0.5) * env(k, d=0.01, s=0.5, r=0.01) * 0.15
    return out


def write_wav(path, x):
    x = np.clip(x, -1, 1)
    data = (x * 32767).astype(np.int16)
    stereo = np.stack([data, data], axis=1)
    with wave.open(path, "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes(stereo.tobytes())


def build(out_dir):
    os.makedirs(os.path.join(out_dir, "efeitos"), exist_ok=True)
    theme = render_theme()
    theme = theme / np.max(np.abs(theme)) * 0.85
    wav = os.path.join(out_dir, "trilha_fazenda_loop.wav")
    write_wav(wav, theme)
    for ext, args in (("ogg", ["-c:a", "libvorbis", "-q:a", "5"]), ("mp3", ["-c:a", "libmp3lame", "-b:a", "192k"])):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, *args,
                        os.path.join(out_dir, f"trilha_fazenda_loop.{ext}")], check=False)
    # prévia de 2 voltas para ouvir o loop
    write_wav(os.path.join(out_dir, "previa_2_voltas.wav"), np.concatenate([theme, theme]))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(out_dir, "previa_2_voltas.wav"),
                    "-c:a", "libmp3lame", "-b:a", "192k", os.path.join(out_dir, "previa_2_voltas.mp3")], check=False)
    os.remove(os.path.join(out_dir, "previa_2_voltas.wav"))
    for name, s in sfx().items():
        write_wav(os.path.join(out_dir, "efeitos", f"{name}.wav"), s)
    return len(theme) / SR


if __name__ == "__main__":
    print(build(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "audio_tmp")))
