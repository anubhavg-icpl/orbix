#!/usr/bin/env python3
"""Generate a deterministic 48 kHz stereo Bloodhound Red soundtrack for orbix-motion.json.

Pure standard-library Python synthesis (zero third-party copyrighted samples),
encoded to Ogg Vorbis (48 kHz stereo) via ffmpeg so `nakkash` mixes it natively
into the final MP4's AAC track.
"""

from __future__ import annotations

import math
import os
import struct
import subprocess
import tempfile
import wave
from pathlib import Path

SR = 48000
DUR = 24.5  # 0.5s longer than the 24.0s scene so playback never hits EOF early
N_SAMPLES = int(SR * DUR)

# Beat transition timestamps (seconds) matching orbix-motion.json labels:
# b1=0.0, b2=3.0, b3=6.2, b4=9.4, b5=12.4, b6=15.8, b7=19.2, b8=21.6
BEAT_CUES = [0.0, 3.0, 6.2, 9.4, 12.4, 15.8, 19.2, 21.6]

# Dark D-minor cinematic chord roots (Hz): D, Bb, C, A, D, G, A, D
CHORD_SECTIONS = [
    (0.0, 3.0, (73.42, 146.83, 220.00, 261.63)),   # Dm7
    (3.0, 6.2, (58.27, 116.54, 174.61, 220.00)),   # Bbmaj7
    (6.2, 9.4, (65.41, 130.81, 196.00, 246.94)),   # Cmaj7/9
    (9.4, 12.4, (55.00, 110.00, 164.81, 220.00)),  # A5/sus
    (12.4, 15.8, (73.42, 146.83, 174.61, 220.00)), # Dm
    (15.8, 19.2, (49.00, 146.83, 174.61, 233.08)), # Gm7/D
    (19.2, 21.6, (55.00, 138.59, 164.81, 220.00)), # A7
    (21.6, 24.5, (73.42, 146.83, 220.00, 293.66)), # D5 resolution
]

DROPLET_CUES = [0.18, 0.52, 0.88, 21.72, 22.05]


def env_ad(dt: float, attack: float, decay: float) -> float:
    if dt < 0.0:
        return 0.0
    if dt < attack:
        return dt / max(attack, 1e-6)
    return math.exp(-(dt - attack) / max(decay, 1e-6))


def synth_to_wav(wav_path: Path) -> None:
    buf_l = [0.0] * N_SAMPLES
    buf_r = [0.0] * N_SAMPLES

    # 1. Warm analog Bloodhound pad + sub-bass across all 8 sections
    for start, end, freqs in CHORD_SECTIONS:
        i0 = max(0, int(start * SR))
        i1 = min(N_SAMPLES, int(end * SR))
        sec_dur = end - start
        root = freqs[0]
        for i in range(i0, i1):
            t = i / SR
            lt = t - start
            # Smooth section crossfade envelope
            fade_in = min(1.0, lt / 0.25)
            fade_out = min(1.0, max(0.0, (sec_dur - lt) / 0.30))
            sec_env = fade_in * fade_out

            # Sub-bass heartbeat (120 BPM double pulse every 1.0s)
            beat_phase = t % 1.0
            hb1 = env_ad(beat_phase, 0.012, 0.14)
            hb2 = 0.65 * env_ad(beat_phase - 0.24, 0.012, 0.12)
            sub_mod = 0.35 + 0.65 * (hb1 + hb2)
            sub = math.sin(2.0 * math.pi * root * t) * 0.28 * sub_mod

            # Stereo detuned pad harmonics
            pad_l = 0.0
            pad_r = 0.0
            for idx, f in enumerate(freqs[1:], start=1):
                det = 1.0 + (0.0022 * idx)
                w_l = math.sin(2.0 * math.pi * f * det * t + idx * 0.7)
                w_r = math.sin(2.0 * math.pi * (f / det) * t + idx * 1.3)
                # Subtle 2nd harmonic warmth
                w_l += 0.22 * math.sin(4.0 * math.pi * f * det * t)
                w_r += 0.22 * math.sin(4.0 * math.pi * (f / det) * t)
                gain = 0.075 / (0.8 + 0.25 * idx)
                pad_l += w_l * gain
                pad_r += w_r * gain

            # Slow rhythmic arpeggio pulse on middle beats (3.0s..21.6s)
            arp_l = 0.0
            arp_r = 0.0
            if 3.0 <= t < 21.6:
                step = int((t - 3.0) / 0.25)
                step_dt = (t - 3.0) - step * 0.25
                note_f = freqs[1 + (step % 3)] * (2.0 if (step % 4 == 3) else 1.0)
                a_env = env_ad(step_dt, 0.005, 0.085) * 0.065
                pan = 0.5 + 0.35 * math.sin(step * 1.1)
                sig = math.sin(2.0 * math.pi * note_f * t) * a_env
                arp_l = sig * (1.0 - pan * 0.5)
                arp_r = sig * (0.5 + pan * 0.5)

            buf_l[i] += (sub + pad_l + arp_l) * sec_env
            buf_r[i] += (sub + pad_r + arp_r) * sec_env

    # 2. Beat-synced kinetic impact cues (low boom + crisp crimson chime)
    for idx, cue_t in enumerate(BEAT_CUES):
        i0 = max(0, int(cue_t * SR))
        i1 = min(N_SAMPLES, int((cue_t + 0.9) * SR))
        chime_f = 587.33 if idx in (0, 7) else (440.0 if idx % 2 == 1 else 523.25)
        for i in range(i0, i1):
            dt = i / SR - cue_t
            # Pitch-dropping impact thump (115 Hz -> 42 Hz)
            f_boom = 42.0 + 73.0 * math.exp(-dt / 0.055)
            boom = math.sin(2.0 * math.pi * f_boom * dt) * env_ad(dt, 0.004, 0.16) * 0.24
            # Metallic high transient
            chime = (
                math.sin(2.0 * math.pi * chime_f * dt)
                + 0.35 * math.sin(2.0 * math.pi * chime_f * 1.5 * dt)
            ) * env_ad(dt, 0.003, 0.22) * 0.055
            buf_l[i] += boom + chime * 0.95
            buf_r[i] += boom + chime * 1.05

    # 3. Viscous liquid droplet plucks on opening and end card
    for idx, drop_t in enumerate(DROPLET_CUES):
        i0 = max(0, int(drop_t * SR))
        i1 = min(N_SAMPLES, int((drop_t + 0.28) * SR))
        base_f = 310.0 + idx * 45.0
        for i in range(i0, i1):
            dt = i / SR - drop_t
            # Upward chirp simulates liquid surface tension cavity resonance
            inst_f = base_f * (1.0 + 1.35 * (1.0 - math.exp(-dt / 0.032)))
            amp = env_ad(dt, 0.003, 0.055) * 0.13
            s = math.sin(2.0 * math.pi * inst_f * dt) * amp
            pan_l = 0.72 if idx % 2 == 0 else 0.45
            pan_r = 1.15 - pan_l
            buf_l[i] += s * pan_l
            buf_r[i] += s * pan_r

    # 4. Master fade-in/out & conservative -3.5 dBFS normalization (peak <= 0.66)
    peak = max(1e-6, max(max(abs(x) for x in buf_l), max(abs(x) for x in buf_r)))
    scale = min(1.0, 0.66 / peak)

    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        frames = bytearray(N_SAMPLES * 4)
        for i in range(N_SAMPLES):
            t = i / SR
            m_env = min(1.0, t / 0.06) * min(1.0, max(0.0, (DUR - t) / 0.9))
            sl = max(-0.99, min(0.99, buf_l[i] * scale * m_env))
            sr = max(-0.99, min(0.99, buf_r[i] * scale * m_env))
            struct.pack_into("<hh", frames, i * 4, int(sl * 32767), int(sr * 32767))
        wf.writeframes(frames)


def main() -> None:
    out_dir = Path(__file__).resolve().parent
    out_ogg = out_dir / "score.ogg"
    with tempfile.TemporaryDirectory() as tmp:
        wav_path = Path(tmp) / "score.wav"
        synth_to_wav(wav_path)
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v",
                "error",
                "-i",
                str(wav_path),
                "-c:a",
                "libvorbis",
                "-q:a",
                "5",
                str(out_ogg),
            ],
            check=True,
        )
    size_kb = os.path.getsize(out_ogg) / 1024.0
    print(f"wrote {out_ogg} ({size_kb:.1f} KiB)")


if __name__ == "__main__":
    main()
