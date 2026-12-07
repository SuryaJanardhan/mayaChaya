"""Compose a deterministic mono score and captions for Arjuna's test."""

import argparse
from array import array
from math import exp, expm1, pi, sin, tanh
from pathlib import Path
import random
import sys
import wave


RATE = 48_000
DURATION = 60
BEAT = 2 * pi
CAPTIONS = (
    (7.65, 10.60, "Drona: What do you see?"),
    (41.85, 45.10, "Arjuna: Only the bird's eye."),
    (53.45, 57.45, "The lesson was focus."),
)


def add_event(track, start, duration, sound, gain, attack, release):
    """Mix a sound with a tapered boundary and clip to the timeline."""
    beginning = round(start * RATE)
    count = min(round(duration * RATE), len(track) - beginning)
    for relative in range(count):
        t = relative / RATE
        window = min(1.0, t / attack, (count - 1 - relative) / (release * RATE))
        track[beginning + relative] += gain * window * sound(t)


def pluck(frequency):
    """Make a plucked string with a short high-frequency transient."""
    angular = BEAT * frequency

    def sound(t):
        fundamental = sin(angular * t) * exp(-2.25 * t)
        overtone = 0.36 * sin(2.01 * angular * t) * exp(-4.2 * t)
        attack = 0.13 * sin(4.03 * angular * t) * exp(-16 * t)
        return fundamental + overtone + attack

    return sound


def flute(frequency):
    angular = BEAT * frequency

    def sound(t):
        phase = angular * (t + 0.0085 * expm1(-10 * t)) + 0.10 * sin(BEAT * 4.6 * t)
        return (sin(phase) + 0.25 * sin(2 * phase) + 0.055 * sin(3 * phase)) * (
            0.88 + 0.12 * sin(BEAT * 3.2 * t)
        )

    return sound


def drum(frequency):
    angular = BEAT * frequency

    def sound(t):
        phase = angular * (t - 0.012 * expm1(-35 * t))
        return (sin(phase) + 0.17 * sin(1.8 * phase)) * exp(-10 * t)

    return sound


def make_texture(seed, colors):
    """Return a soft band-limited noise texture with independent random state."""
    rng = random.Random(seed)
    slow, fast = 0.0, 0.0
    low, high = colors

    def sound(t):
        nonlocal slow, fast
        excitation = rng.random() * 2 - 1
        slow += low * (excitation - slow)
        fast += high * (excitation - fast)
        return fast - slow

    return sound


def compose():
    track = array("f", [0.0]) * (RATE * DURATION)
    air = make_texture(73, (0.004, 0.017))
    for i in range(len(track)):
        t = i / RATE
        # Keep a sparse, open fifth under the grove ambience. Pull the bed back for the eye reveal.
        hush = max(0.0, min(1.0, (t - 36.5) / 0.8, (49.1 - t) / 0.7))
        reveal = 1.0 - 0.48 * hush
        swell = 0.92 + 0.08 * sin(BEAT * 0.17 * t)
        drone = 0.050 * sin(BEAT * 73.416 * t) + 0.022 * sin(BEAT * 110.0 * t)
        harmonic = 0.012 * sin(BEAT * 146.832 * t + 0.09 * sin(BEAT * 0.31 * t))
        track[i] = swell * (0.29 * air(t) + reveal * (drone + harmonic))

    # Sparse, unresolved motif for the setup, with a resolved return after the eye beat.
    for t, pitch, gain in (
        (0.55, 146.832, 0.11), (2.35, 220.0, 0.08), (4.72, 196.0, 0.08),
        (6.05, 146.832, 0.08), (12.35, 146.832, 0.09), (14.6, 220.0, 0.06),
        (17.18, 146.832, 0.09), (20.08, 174.614, 0.09), (23.86, 196.0, 0.09),
        (26.32, 146.832, 0.11), (28.72, 220.0, 0.09), (31.32, 233.082, 0.076),
        (34.34, 196.0, 0.073), (38.10, 293.665, 0.065),
        (49.64, 146.832, 0.10), (51.56, 220.0, 0.11), (53.73, 261.626, 0.085),
        (55.55, 293.665, 0.10), (57.39, 146.832, 0.09),
    ):
        add_event(track, t, 1.65, pluck(pitch), gain, 0.009, 0.28)
        add_event(track, t + 0.19, 1.55, pluck(pitch), gain * 0.15, 0.05, 0.3)

    for t, pitch, length, gain in (
        (2.16, 293.665, 1.24, 0.060), (4.01, 261.626, 1.16, 0.054),
        (19.1, 220.0, 1.46, 0.050), (22.45, 261.626, 1.33, 0.048),
        (31.1, 293.665, 1.21, 0.053), (35.22, 349.228, 1.08, 0.054),
        (51.8, 349.228, 1.42, 0.071), (53.25, 293.665, 1.65, 0.064),
        (55.6, 261.626, 1.10, 0.054), (56.74, 293.665, 2.02, 0.069),
    ):
        add_event(track, t, length, flute(pitch), gain, 0.20, 0.36)

    for t, pitch, gain in (
        (15.96, 61, 0.10), (18.62, 70, 0.073), (22.43, 65, 0.076),
        (26.18, 61, 0.13), (28.08, 72, 0.085), (29.91, 65, 0.102),
        (31.43, 67, 0.105), (32.95, 62, 0.109), (34.35, 67, 0.113),
        (35.64, 66, 0.097), (36.76, 60, 0.105), (49.55, 57, 0.055),
        (51.08, 61, 0.11), (53.45, 65, 0.073),
    ):
        add_event(track, t, 0.50, drum(pitch), gain, 0.008, 0.13)

    for index, (t, length, gain) in enumerate((
        (1.13, 3.0, 0.12), (5.35, 2.1, 0.09), (16.15, 1.3, 0.13),
        (24.95, 1.7, 0.12), (26.25, 0.84, 0.21), (38.03, 0.70, 0.16),
        (48.68, 2.2, 0.09), (54.06, 3.0, 0.13),
    )):
        add_event(track, t, length, make_texture(200 + index, (0.018, 0.27)),
                  gain, min(0.35, length * 0.2), length * 0.45)

    # Gentle output headroom, with long fades that do not introduce a boundary click.
    pcm = array("h")
    for i, value in enumerate(track):
        t = i / RATE
        fade = min(1.0, t / 0.8, (DURATION - t) / 2.0)
        pcm.append(round(27_500 * tanh(2.4 * value) * fade))
    if sys.byteorder == "big":
        pcm.byteswap()
    return pcm


def timestamp(value):
    milliseconds = round(value * 1000)
    seconds, millis = divmod(milliseconds, 1000)
    minutes, second = divmod(seconds, 60)
    hour, minute = divmod(minutes, 60)
    return f"{hour:02}:{minute:02}:{second:02},{millis:03}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    temp_wav = args.output / ".audio.wav.tmp"
    with wave.open(str(temp_wav), "wb") as wav:
        wav.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        wav.writeframes(compose().tobytes())
    temp_wav.replace(args.output / "audio.wav")

    subtitles = "\n\n".join(
        f"{number}\n{timestamp(start)} --> {timestamp(end)}\n{line}"
        for number, (start, end, line) in enumerate(CAPTIONS, 1)
    )
    (args.output / "captions.srt").write_text(subtitles + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
