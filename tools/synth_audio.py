#!/usr/bin/env python3
"""Fulcrum Fuel audio: fully synthesized with numpy only, deterministic.
Highland pentatonic (tizita-flavoured D minor pentatonic) krar-like
plucks, kebero-style drum thumps and shakers for the two loops;
workshop sounds for the pivot deck: a weld clank, deck creaks and a
tipping groan, a launch bell, coin clinks. No downloads, no sampled
or AI audio; every waveform comes from oscillators and seeded
filtered noise.

Outputs sounds/wav/<name>.wav (22050 Hz 16-bit mono),
sounds/<name>.sound and sounds/sounds.go.
Run: python3 tools/synth_audio.py
"""
import math
import os
import wave

import numpy as np

SR = 22050
HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
WAV_DIR = os.path.join(PROJ, "sounds", "wav")
SOUND_DIR = os.path.join(PROJ, "sounds")
os.makedirs(WAV_DIR, exist_ok=True)
rng = np.random.default_rng(30)


def t_axis(dur):
    return np.arange(int(round(dur * SR)), dtype=np.float64) / SR


def midi(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def env(n, attack=0.005, decay=None):
    e = np.ones(n)
    a = min(n, int(attack * SR))
    if a > 0:
        e[:a] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(a) / a)
    if decay:
        e *= np.exp(-np.arange(n) / (decay * SR))
    return e


def tone(freq, dur, decay=0.15, harmonics=(1.0, 0.4, 0.15)):
    t = t_axis(dur)
    x = np.zeros_like(t)
    for i, amp in enumerate(harmonics):
        x += amp * np.sin(2 * np.pi * freq * (i + 1) * t)
    return x * env(len(t), decay=decay)


def pluck(freq, dur, decay=0.28):
    """Krar-like pluck: bright attack, quick harmonic falloff."""
    t = t_axis(dur)
    x = (np.sin(2 * np.pi * freq * t)
         + 0.55 * np.exp(-t / 0.06) * np.sin(2 * np.pi * freq * 2 * t)
         + 0.30 * np.exp(-t / 0.03) * np.sin(2 * np.pi * freq * 3 * t)
         + 0.12 * np.exp(-t / 0.015) * np.sin(2 * np.pi * freq * 5 * t))
    return x * env(len(t), attack=0.002, decay=decay)


def noise(dur, decay=0.1, lowpass=0.2):
    x = rng.standard_normal(int(round(dur * SR)))
    y = np.zeros_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += lowpass * (v - acc)
        y[i] = acc
    return y * env(len(y), decay=decay)


def sweep(f0, f1, dur, decay=0.2):
    t = t_axis(dur)
    phase = 2 * np.pi * (f0 * t + (f1 - f0) * t ** 2 / (2 * dur))
    return np.sin(phase) * env(len(t), decay=decay)


def mix(*parts):
    n = max(len(p) for p in parts)
    out = np.zeros(n)
    for p in parts:
        out[:len(p)] += p
    return out


def place(buf, sig, start):
    i = int(round(start * SR))
    if i >= len(buf):
        return buf
    end = min(len(buf), i + len(sig))
    buf[i:end] += sig[:end - i]
    return buf


def place_wrap(buf, sig, start):
    """Add sig at start seconds, wrapping past the end (loop-safe)."""
    i = int(round(start * SR)) % len(buf)
    idx = (i + np.arange(len(sig))) % len(buf)
    np.add.at(buf, idx, sig)
    return buf


def normalize(x, peak=0.8):
    m = np.max(np.abs(x))
    return x * (peak / m) if m > 0 else x


def write_wav(name, x, peak=0.8):
    x = normalize(np.asarray(x, dtype=np.float64), peak)
    frames = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    path = os.path.join(WAV_DIR, name + ".wav")
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(frames.tobytes())
    print(name, "%.2fs" % (len(x) / SR), os.path.getsize(path), "bytes")


def melody(notes, beat, decay=0.3):
    """notes: list of (midi or None, beats), krar plucks."""
    total = sum(b for _, b in notes) * beat
    buf = np.zeros(int(round(total * SR)) + SR // 2)
    at = 0.0
    for m, b in notes:
        if m is not None:
            place(buf, pluck(midi(m), b * beat + 0.3, decay), at)
        at += b * beat
    return buf


def drum_thump(dur=0.28):
    """Kebero low stroke: pitch-dropping sine + skin noise."""
    t = t_axis(dur)
    f = 130 * np.exp(-t / 0.09) + 58
    phase = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(phase) + 0.25 * noise(dur, decay=0.05, lowpass=0.25)) \
        * env(len(t), attack=0.002, decay=0.11)


def drum_slap(dur=0.12):
    return noise(dur, decay=0.035, lowpass=0.55) \
        + 0.4 * tone(320, dur, decay=0.03, harmonics=(1.0, 0.3))


def creak(dur, f_lo, f_hi, bends=3):
    """Wooden deck creak/groan: low saw-ish tone whose pitch bends
    under strain, amplitude wobbling, plus dark wood noise."""
    t = t_axis(dur)
    bend = 0.5 - 0.5 * np.cos(2 * np.pi * bends * t / dur)
    f = f_lo + (f_hi - f_lo) * bend
    phase = 2 * np.pi * np.cumsum(f) / SR
    x = (np.sin(phase) + 0.6 * np.sin(2 * phase + 0.4)
         + 0.35 * np.sin(3 * phase + 1.1) + 0.18 * np.sin(5 * phase))
    wobble = 0.55 + 0.45 * np.sin(2 * np.pi * (bends * 2.3) * t / dur + 0.7)
    swell = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 1.2
    return x * wobble * swell + 0.35 * noise(dur, decay=dur, lowpass=0.06) * swell


def bell_strike(freq, dur=0.7):
    """Struck bell: inharmonic partials, long decay."""
    t = t_axis(dur)
    x = np.zeros_like(t)
    for ratio, amp, dec in [(1.0, 1.0, 0.35), (2.02, 0.6, 0.22),
                            (2.74, 0.45, 0.14), (3.76, 0.3, 0.09),
                            (5.4, 0.15, 0.05)]:
        x += amp * np.sin(2 * np.pi * freq * ratio * t) * np.exp(-t / dec)
    return x * env(len(t), attack=0.001)


def metal_clank(dur=0.4):
    """Welded counterweight landing: inharmonic steel partials."""
    t = t_axis(dur)
    x = np.zeros_like(t)
    for freq, amp, dec in [(523, 0.7, 0.16), (1244, 0.9, 0.10),
                           (1875, 0.7, 0.07), (2630, 0.5, 0.045),
                           (3520, 0.3, 0.03), (210, 0.8, 0.09)]:
        x += amp * np.sin(2 * np.pi * freq * t + freq) * np.exp(-t / dec)
    return x * env(len(t), attack=0.001)


def weld_crackle(dur=0.32):
    """Short random spark bursts, bright (differenced noise)."""
    x = np.zeros(int(round(dur * SR)))
    for _ in range(26):
        i = int(rng.uniform(0, len(x) - 300))
        seg = np.diff(rng.standard_normal(240)) * rng.uniform(0.3, 1.0)
        seg *= np.exp(-np.arange(len(seg)) / 60.0)
        x[i:i + len(seg)] += seg
    return x * env(len(x), attack=0.002, decay=0.16)


def music_loop(bpm, bars_melody, bass_notes, drum_pattern):
    """Exact bar-length loop; every part wraps so the seam is clean.
    drum_pattern: list of (beat_offset_in_bar, 'thump'|'slap'|'shake')."""
    beat = 60.0 / bpm
    total_beats = sum(b for _, b in bars_melody)
    dur = total_beats * beat
    buf = np.zeros(int(round(dur * SR)))
    at = 0.0
    for m, b in bars_melody:
        if m is not None:
            place_wrap(buf, pluck(midi(m), b * beat + 0.35) * 0.55, at)
            # soft octave-down shadow note, masenqo-ish drone colour
            place_wrap(buf, tone(midi(m - 12), b * beat + 0.2, decay=0.3,
                                 harmonics=(1.0, 0.25)) * 0.10, at)
        at += b * beat
    for i in range(int(total_beats)):
        m = bass_notes[i % len(bass_notes)]
        place_wrap(buf, tone(midi(m), beat, decay=0.2,
                             harmonics=(1.0, 0.2)) * 0.38, i * beat)
    bars = int(total_beats // 4)
    for bar in range(bars):
        for off, kind in drum_pattern:
            at = (bar * 4 + off) * beat
            if kind == "thump":
                place_wrap(buf, drum_thump() * 0.55, at)
            elif kind == "slap":
                place_wrap(buf, drum_slap() * 0.30, at)
            else:
                place_wrap(buf, noise(0.06, decay=0.025, lowpass=0.75) * 0.12, at)
    return buf


# Tizita-flavoured minor pentatonic on D: D F G A C (D5 = 74)
P = [62, 65, 67, 69, 72, 74, 77, 79, 81]

# Menu: slow, spacious, call-and-answer phrases (28 beats @ 84bpm = 20.0s)
MENU_MELODY = [(P[5], 1), (None, 0.5), (P[4], 0.5), (P[3], 1), (P[2], 1),
               (P[3], 1.5), (None, 0.5), (P[1], 1), (P[2], 1),
               (P[3], 1), (None, 0.5), (P[4], 0.5), (P[5], 1), (P[6], 1),
               (P[5], 1.5), (P[4], 0.5), (P[3], 1), (P[2], 1),
               (P[5], 1), (None, 0.5), (P[4], 0.5), (P[3], 1), (P[1], 1),
               (P[2], 1.5), (None, 0.5), (P[3], 1), (P[2], 1),
               (P[1], 1), (P[0], 1), (P[2], 2)]
# Game: brisker, driving eighth-note figure (28 beats @ 112bpm = 15.0s)
GAME_MELODY = [(P[3], 0.5), (P[3], 0.5), (P[5], 0.5), (P[4], 0.5),
               (P[3], 0.5), (P[2], 0.5), (P[3], 1),
               (P[3], 0.5), (P[3], 0.5), (P[6], 0.5), (P[5], 0.5),
               (P[4], 0.5), (P[3], 0.5), (P[2], 1),
               (P[1], 0.5), (P[2], 0.5), (P[3], 0.5), (P[4], 0.5),
               (P[5], 0.5), (P[4], 0.5), (P[3], 1),
               (P[4], 0.5), (P[5], 0.5), (P[7], 0.5), (P[6], 0.5),
               (P[5], 0.5), (P[4], 0.5), (P[3], 0.5), (P[2], 0.5),
               (P[3], 0.5), (P[3], 0.5), (P[5], 0.5), (P[4], 0.5),
               (P[3], 0.5), (P[2], 0.5), (P[3], 1),
               (P[2], 0.5), (P[1], 0.5), (P[2], 0.5), (P[3], 0.5),
               (P[1], 1), (P[0], 1),
               (P[3], 0.5), (P[4], 0.5), (P[5], 0.5), (P[4], 0.5),
               (P[3], 1), (P[2], 1)]


def main():
    # UI tick: short wooden knock
    write_wav("sfx_click", mix(tone(740, 0.09, decay=0.025,
                                    harmonics=(1.0, 0.5, 0.2)),
                               noise(0.03, decay=0.012, lowpass=0.4) * 0.5), 0.5)
    # weld a counterweight on: steel clank + spark crackle + deck thud
    fit = np.zeros(int(0.55 * SR))
    place(fit, metal_clank(), 0.0)
    place(fit, weld_crackle() * 0.7, 0.02)
    place(fit, tone(96, 0.3, decay=0.08, harmonics=(1.0, 0.5)), 0.0)
    write_wav("sfx_fit", fit, 0.85)
    # refused placement: two low buzzes
    refuse = np.zeros(int(0.42 * SR))
    place(refuse, sweep(196, 147, 0.16, decay=0.12), 0.0)
    place(refuse, sweep(185, 131, 0.2, decay=0.15), 0.19)
    write_wav("sfx_refuse", refuse, 0.65)
    # launch bell: three strikes, last one bigger
    bell = np.zeros(int(1.5 * SR))
    place(bell, bell_strike(1318, 0.6) * 0.7, 0.0)
    place(bell, bell_strike(1318, 0.6) * 0.8, 0.34)
    place(bell, bell_strike(1046, 1.0), 0.68)
    write_wav("sfx_bell", bell, 0.8)
    # deck creak as the beam settles/rolls under load
    write_wav("sfx_roll", creak(0.85, 62, 118, bends=3), 0.7)
    # deck tipping groan: longer, pitch sagging, ends in a thud
    spin = np.zeros(int(1.25 * SR))
    place(spin, creak(1.0, 132, 54, bends=2), 0.0)
    place(spin, drum_thump(0.35) * 0.9, 0.92)
    write_wav("sfx_spin", spin, 0.8)
    write_wav("sfx_win", melody([(P[3], 0.5), (P[5], 0.5), (P[6], 0.5),
                                 (P[7], 0.5), (P[8], 1.5)], 0.17), 0.85)
    write_wav("sfx_lose", melody([(P[4], 1), (P[3], 1), (P[2], 1),
                                  (P[1] - 12, 2)], 0.24), 0.7)
    # coin: two bright clinks
    coin = np.zeros(int(0.4 * SR))
    place(coin, bell_strike(2093, 0.25) * 0.8, 0.0)
    place(coin, bell_strike(2637, 0.3) * 0.9, 0.08)
    write_wav("sfx_coin", coin, 0.6)
    write_wav("sfx_pause", pluck(midi(P[2]), 0.35, decay=0.12), 0.5)
    # star sparkle: rising pentatonic glints
    star = np.zeros(int(0.65 * SR))
    for i, m in enumerate([P[5], P[6], P[7], P[8]]):
        place(star, bell_strike(midi(m) * 2, 0.35) * 0.55, i * 0.09)
    write_wav("sfx_star", star, 0.65)

    write_wav("bgm_menu", music_loop(
        84, MENU_MELODY, [38, 38, 41, 36],
        [(0, "thump"), (1.5, "shake"), (2, "slap"), (3, "thump"),
         (3.5, "shake")]), 0.7)
    write_wav("bgm_game", music_loop(
        112, GAME_MELODY, [38, 38, 43, 41],
        [(0, "thump"), (0.5, "shake"), (1, "slap"), (1.5, "shake"),
         (2, "thump"), (2.5, "shake"), (3, "slap"), (3.5, "slap")]), 0.7)

    sounds = [
        ("sfx_click", "sfx", 0.55, 0), ("sfx_fit", "sfx", 0.8, 0),
        ("sfx_refuse", "sfx", 0.7, 0), ("sfx_bell", "sfx", 0.75, 0),
        ("sfx_roll", "sfx", 0.6, 0), ("sfx_spin", "sfx", 0.8, 0),
        ("sfx_win", "sfx", 0.85, 0), ("sfx_lose", "sfx", 0.8, 0),
        ("sfx_coin", "sfx", 0.6, 0), ("sfx_pause", "sfx", 0.5, 0),
        ("sfx_star", "sfx", 0.65, 0),
        ("bgm_menu", "music", 0.42, 1), ("bgm_game", "music", 0.42, 1),
    ]
    for name, group, gain, looping in sounds:
        with open(os.path.join(SOUND_DIR, name + ".sound"), "w") as f:
            f.write('sound: "/sounds/wav/%s.wav"\nlooping: %d\ngroup: "%s"\n'
                    'gain: %.2f\npan: 0.0\nspeed: 1.0\n'
                    % (name, looping, group, gain))
    lines = ["components {", '  id: "audio_manager"',
             '  component: "/audio/audio.script"', "}"]
    for name, _, _, _ in sounds:
        lines += ["components {", '  id: "%s"' % name,
                  '  component: "/sounds/%s.sound"' % name, "}"]
    with open(os.path.join(SOUND_DIR, "sounds.go"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("sounds.go + .sound files:", len(sounds))


if __name__ == "__main__":
    main()
