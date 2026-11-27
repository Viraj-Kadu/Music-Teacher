import os
import time
import numpy as np
import sounddevice as sd
import soundfile as sf
import librosa

INSTRUMENTAL_PATH = "data/raw/stand_by_me_instruments.wav"
STUDENT_TAKE_PATH = "data/student_take.wav"
TARGET_SR = 44100


def record_synced_take(
    instrumental_path: str = INSTRUMENTAL_PATH,
    output_path: str = STUDENT_TAKE_PATH,
    start_sec: float = 15.0,
    duration_sec: float = 20.0,
    sr: int = TARGET_SR,
) -> str:
    """Plays a slice of the backing track and records mic input simultaneously."""
    if not os.path.exists(instrumental_path):
        raise FileNotFoundError(
            f"Backing track not found at '{instrumental_path}'. "
            "Check your path from 01d_vocal_isolation.py."
        )

    # Load backing track at consistent sample rate (stereo if available, else mono)
    backing, _ = librosa.load(instrumental_path, sr=sr, mono=False)
    if backing.ndim == 1:
        playback_audio = backing[:, np.newaxis]
    else:
        playback_audio = backing.T  # shape: (samples, channels)

    start_sample = int(start_sec * sr)
    end_sample = min(start_sample + int(duration_sec * sr), len(playback_audio))
    clip = playback_audio[start_sample:end_sample]

    if len(clip) == 0:
        raise ValueError("Selected start_sec exceeds audio duration.")

    print(f"Loaded {len(clip) / sr:.1f}s backing clip ({start_sec}s to {end_sample / sr:.1f}s).")
    print("Put on headphones so the mic only captures your voice.")
    for count in [3, 2, 1]:
        print(f"Starting in {count}...")
        time.sleep(1)

    print(">>> SING NOW <<<")
    recorded = sd.playrec(
        clip,
        samplerate=sr,
        channels=1,
        dtype="float32",
    )
    sd.wait()
    print("Recording complete.")

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    sf.write(output_path, recorded.flatten(), sr)
    print(f"Saved synchronized vocal take to {output_path}")
    return output_path


if __name__ == "__main__":
    record_synced_take()