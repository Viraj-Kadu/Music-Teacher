import os
import json
import numpy as np
import librosa
from scipy.signal import butter, filtfilt

REFERENCE_VOCALS_PATH = "data/raw/stand_by_me_vocals.wav"
STUDENT_TAKE_PATH = "data/student_take.wav"
TARGET_SR = 44100


def highpass_filter(y: np.ndarray, sr: int, cutoff_hz: float = 100.0, order: int = 4) -> np.ndarray:
    """Removes low-frequency room rumble below cutoff_hz."""
    nyquist = 0.5 * sr
    normal_cutoff = cutoff_hz / nyquist
    b, a = butter(order, normal_cutoff, btype="high", analog=False)
    return filtfilt(b, a, y).astype(np.float32)


def extract_f0_cents(y: np.ndarray, sr: int, hop_length: int = 512) -> tuple[np.ndarray, np.ndarray]:
    """Extracts f0 in cents relative to 440 Hz and returns (cents_array, voiced_mask)."""
    f0, voiced_flag, _ = librosa.pyin(
        y,
        fmin=librosa.note_to_hz("C2"),
        fmax=librosa.note_to_hz("C6"),
        sr=sr,
        hop_length=hop_length,
    )
    voiced = (~np.isnan(f0)) & voiced_flag
    cents = np.full_like(f0, np.nan, dtype=np.float64)
    cents[voiced] = 1200.0 * np.log2(f0[voiced] / 440.0)
    return cents, voiced


def analyze_vocal_take(
    reference_path: str = REFERENCE_VOCALS_PATH,
    student_path: str = STUDENT_TAKE_PATH,
    start_sec: float = 15.0,
    duration_sec: float = 20.0,
    sr: int = TARGET_SR,
    tolerance_cents: float = 50.0,
) -> dict:
    """Compares student take pitch against the matching reference vocal segment."""
    if not os.path.exists(reference_path):
        raise FileNotFoundError(f"Reference vocal file not found: {reference_path}")
    if not os.path.exists(student_path):
        raise FileNotFoundError(f"Student take not found: {student_path}")

    ref_full, _ = librosa.load(reference_path, sr=sr, mono=True)
    ref_slice = ref_full[int(start_sec * sr) : int((start_sec + duration_sec) * sr)]

    student_raw, _ = librosa.load(student_path, sr=sr, mono=True)
    student_clean = highpass_filter(student_raw, sr=sr, cutoff_hz=100.0)

    hop_length = 512
    ref_cents, ref_voiced = extract_f0_cents(ref_slice, sr=sr, hop_length=hop_length)
    stu_cents, stu_voiced = extract_f0_cents(student_clean, sr=sr, hop_length=hop_length)

    min_len = min(len(ref_cents), len(stu_cents))
    ref_cents, ref_voiced = ref_cents[:min_len], ref_voiced[:min_len]
    stu_cents, stu_voiced = stu_cents[:min_len], stu_voiced[:min_len]

    both_voiced = ref_voiced & stu_voiced
    if not np.any(both_voiced):
        return {
            "status": "no_overlapping_voiced_frames",
            "pitch_accuracy_pct": 0.0,
            "mean_cents_offset": None,
            "worst_moments": [],
        }

    diffs = stu_cents[both_voiced] - ref_cents[both_voiced]
    abs_diffs = np.abs(diffs)
    times = librosa.frames_to_time(np.arange(min_len), sr=sr, hop_length=hop_length)[both_voiced]

    accuracy_pct = float(np.mean(abs_diffs <= tolerance_cents) * 100.0)
    mean_offset = float(np.mean(diffs))

    # Top 3 largest pitch discrepancies
    worst_idx = np.argsort(abs_diffs)[::-1][:3]
    worst_moments = [
        {
            "clip_sec": round(float(times[i]), 2),
            "song_sec": round(float(start_sec + times[i]), 2),
            "offset_cents": round(float(diffs[i]), 1),
            "direction": "sharp" if diffs[i] > 0 else "flat",
        }
        for i in worst_idx
    ]

    return {
        "status": "ok",
        "segment_sec": [start_sec, round(start_sec + min_len * hop_length / sr, 2)],
        "voiced_frames_compared": int(np.sum(both_voiced)),
        "pitch_accuracy_pct": round(accuracy_pct, 1),
        "mean_cents_offset": round(mean_offset, 1),
        "overall_tendency": "sharp" if mean_offset > 5 else ("flat" if mean_offset < -5 else "centered"),
        "worst_moments": worst_moments,
    }


if __name__ == "__main__":
    report = analyze_vocal_take()
    print(json.dumps(report, indent=2))