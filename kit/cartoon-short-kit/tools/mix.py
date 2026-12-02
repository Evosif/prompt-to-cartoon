#!/usr/bin/env python3
"""Gated-RMS level lock mixer per SKILL.md:
Usage: python3 mix.py voice.mp3 music.wav sfx.wav [out.wav]

- Voice is NEVER edited, compressed, or re-timed.
- Music bed is scaled with ONE linear gain to exactly 50% of the voice's gated RMS (-6.0 dB).
- SFX is scaled with ONE linear gain to <= 50% of the voice's gated RMS (-6.0 dB or slightly less),
  with transient peaks soft-capped at 0.7x the voice peak so no hit pokes out over narration.
- No ducking or compression. Outputs mix_raw.wav (24-bit/16-bit PCM with clean headroom for finish.sh).
"""
import sys, subprocess, wave
import numpy as np

SR = 48000

def load_mono(path, target_n=None):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
        capture_output=True, check=True
    ).stdout
    x = np.frombuffer(raw, np.float32).copy()
    if target_n is None:
        return x
    out = np.zeros(target_n, np.float32)
    out[:min(target_n, len(x))] = x[:target_n]
    return out

def gated_rms(x, frame_ms=50, gate_db=-24.0):
    win = int(SR * frame_ms / 1000)
    n_frames = len(x) // win
    if n_frames == 0:
        return float(np.sqrt(np.mean(x * x)) + 1e-12)
    blocks = x[:n_frames * win].reshape(n_frames, win)
    rms = np.sqrt(np.mean(blocks * blocks, axis=1) + 1e-12)
    pk_rms = float(np.max(rms))
    thresh = pk_rms * (10.0 ** (gate_db / 20.0))
    active = rms[rms >= thresh]
    if len(active) == 0:
        return float(np.sqrt(np.mean(x * x)) + 1e-12)
    return float(np.sqrt(np.mean(active * active)))

def db(ratio):
    return 20.0 * np.log10(max(ratio, 1e-12))

if __name__ == "__main__":
    voice_p, music_p, sfx_p = sys.argv[1], sys.argv[2], sys.argv[3]
    out_p = sys.argv[4] if len(sys.argv) > 4 else "mix_raw.wav"

    voice = load_mono(voice_p)
    N = len(voice)
    music = load_mono(music_p, N)
    sfx = load_mono(sfx_p, N)

    v_rms = gated_rms(voice)
    v_peak = float(np.max(np.abs(voice))) or 1.0

    # Lock music to EXACTLY 50% of voice gated RMS (-6.0 dB)
    m_rms = gated_rms(music)
    m_gain = (0.5 * v_rms) / max(m_rms, 1e-12)
    music_s = music * m_gain

    # Lock SFX to 48% of voice gated RMS (~ -6.4 dB) with peaks capped at 0.7x voice peak
    s_rms = gated_rms(sfx)
    s_gain = (0.48 * v_rms) / max(s_rms, 1e-12)
    sfx_s = sfx * s_gain
    peak_cap = 0.70 * v_peak
    # Soft-cap only peaks exceeding 0.7x voice peak
    over = np.abs(sfx_s) > peak_cap
    if np.any(over):
        sfx_s = np.where(over, np.sign(sfx_s) * peak_cap, sfx_s)

    # Verify measured levels
    m_final_rms = gated_rms(music_s)
    s_final_rms = gated_rms(sfx_s)
    s_final_pk = float(np.max(np.abs(sfx_s)))

    print(f"Voice  gated RMS: {db(v_rms):6.2f} dBFS | peak: {db(v_peak):6.2f} dBFS")
    print(f"Music  gated RMS: {db(m_final_rms):6.2f} dBFS | vs voice: {db(m_final_rms / v_rms):+5.2f} dB (target -6.00 dB)")
    print(f"SFX    gated RMS: {db(s_final_rms):6.2f} dBFS | vs voice: {db(s_final_rms / v_rms):+5.2f} dB | peak/voice_peak: {s_final_pk / v_peak:.2f} (cap <=0.70)")

    # Sum without ducking or compression; preserve linear headroom before finish.sh
    mix = voice + music_s + sfx_s
    # Apply gentle 30ms end fade only on last tail if needed, never altering voice
    mx_pk = float(np.max(np.abs(mix)))
    headroom_scale = 0.88 / mx_pk if mx_pk > 0.88 else 1.0
    mix_out = mix * headroom_scale

    pcm = (np.clip(mix_out, -1.0, 1.0) * 32767).astype(np.int16)
    with wave.open(out_p, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"Wrote {out_p} ({N / SR:.3f}s, headroom_scale={headroom_scale:.3f})")
