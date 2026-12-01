import json
from src.audio_io import record_synced_take
from src.analyzer import analyze_vocal_take
from src.feedback import generate_coaching_feedback


def run_session(start_sec: float = 15.0, duration_sec: float = 20.0) -> None:
    print("=== THE MUSIC TEACHER (MVP) ===\n")

    # 1. Record synchronized take
    student_wav = record_synced_take(start_sec=start_sec, duration_sec=duration_sec)

    # 2. Analyze pitch against reference vocals
    print("\nAnalyzing vocal pitch...")
    metrics = analyze_vocal_take(
        student_path=student_wav,
        start_sec=start_sec,
        duration_sec=duration_sec,
    )
    print("\n--- PITCH METRICS ---")
    print(json.dumps(metrics, indent=2))

    # 3. Generate coaching feedback
    print("\n--- VOCAL COACH FEEDBACK ---")
    coaching = generate_coaching_feedback(metrics, song_title="Stand By Me")
    print(coaching)


if __name__ == "__main__":
    run_session()