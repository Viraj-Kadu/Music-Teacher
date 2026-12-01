import os
import json

try:
    from google import genai
    from google.genai import types
    HAS_GENAI = True
except ImportError:
    HAS_GENAI = False


def _fallback_coaching(metrics: dict) -> str:
    """Deterministic fallback feedback if the Gemini API is unavailable or errors."""
    if metrics.get("status") != "ok":
        return (
            "No overlapping vocal frames were detected against the reference track. "
            "Check your microphone input volume and make sure you sing during the 20s window."
        )

    acc = metrics["pitch_accuracy_pct"]
    offset = metrics["mean_cents_offset"]
    tendency = metrics["overall_tendency"]
    worst = metrics.get("worst_moments", [])

    lines = [
        f"Pitch Accuracy: {acc}% (Overall tendency: {tendency}, {offset:+} cents).",
    ]
    if tendency == "flat":
        lines.append("1. Breath Support: Engage your diaphragm before phrase starts to prevent sagging under the pitch.")
    elif tendency == "sharp":
        lines.append("1. Jaw & Throat Release: Relax neck tension on higher notes so you don't push sharp.")
    else:
        lines.append("1. Pitch Center: Your pitch center is well-balanced; focus on sustaining steady tone.")

    if worst:
        top = worst[0]
        lines.append(
            f"2. Spot Check ({top['clip_sec']}s into clip / {top['song_sec']}s in song): "
            f"You drifted {abs(top['offset_cents'])} cents {top['direction']}. Loop that phrase slowly."
        )

    lines.append("3. Next Take: Hum the melody once without lyrics to lock in vowel placement, then re-record.")
    return "\n".join(lines)


def generate_coaching_feedback(metrics: dict, song_title: str = "Stand By Me") -> str:
    """Generates plain-English vocal coaching feedback from pitch analysis metrics."""
    if metrics.get("status") != "ok":
        return _fallback_coaching(metrics)

    if not HAS_GENAI:
        return f"{_fallback_coaching(metrics)}\n\n[Note: google-genai package not installed; used local coaching.]"

    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return f"{_fallback_coaching(metrics)}\n\n[Note: GEMINI_API_KEY not set; used local coaching.]"

    prompt = f"""
You are a practical, encouraging vocal coach giving feedback on a student's 20-second practice take of "{song_title}".
Translate these pitch tracking metrics into plain English without DSP jargon:

{json.dumps(metrics, indent=2)}

Provide:
1. A 1-sentence overall takeaway on their pitch accuracy and tendency (sharp/flat/centered).
2. Specific, practical adjustments for the timestamps where they drifted most.
3. One concrete vocal exercise to try before their next take.
Keep it concise, grounded, and actionable.
""".strip()

    client = genai.Client(api_key=api_key)
    last_error = None

    for model_name in ("gemini-3.8-flash", "gemini-2.5-flash"):
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0.4),
            )
            if response and response.text:
                return response.text.strip()
        except Exception as exc:
            last_error = f"{model_name}: {exc}"

    return f"{_fallback_coaching(metrics)}\n\n[LLM fallback triggered — {last_error}]"