
## 2026-11-25 — Phase 2: Microphone Calibration Baseline
- **Status / Phase:** Student Input & Hardware Calibration (`research/02a_mic_calibration.py`)
- **What Was Done:** Ran ambient noise floor and progressive vocal loudness capture; generated `research/analysis_images/mic_calibration_report.png`.
- **Key Metrics & Findings:**
  - Noise Floor RMS: `0.039719` | Vocal Signal RMS: `0.116126`
  - SNR: `9.32 dB` (below `30 dB` target) | Clipping: `0.00%`
  - Observed low-frequency room noise and unused dynamic headroom (peak near `0.25`).
- **Prior Baseline Carryover:** Key `A`, refined tempo `117.45 BPM` via HPSS (fixing `78.30 BPM` alias), tuning `0.22 cents`, `256`-hop HD spectrograms, and initial `01d_vocal_isolation.py` output with instrument bleed.
- **Next Steps:** Increase mic input gain / mic proximity / macOS mic mode check (`Standard`), re-test SNR, and then move toward synchronized vocal capture and pitch/rhythm comparison.

## 2026-11-25 — Phase 2: Microphone Calibration Baseline
- **Status / Phase:** Student Input & Hardware Calibration (`research/02a_mic_calibration.py`)
- **What Was Done:** Ran ambient noise floor and progressive vocal loudness capture; generated `research/analysis_images/mic_calibration_report.png`.
- **Key Metrics & Findings:**
  - Noise Floor RMS: `0.039719` | Vocal Signal RMS: `0.116126`
  - SNR: `9.32 dB` (below `30 dB` target) | Clipping: `0.00%`
  - Observed low-frequency room noise and unused dynamic headroom (peak near `0.25`).
- **Prior Baseline Carryover:** Key `A`, refined tempo `117.45 BPM` via HPSS (fixing `78.30 BPM` alias), tuning `0.22 cents`, `256`-hop HD spectrograms, and initial `01d_vocal_isolation.py` output with instrument bleed.
- **Next Steps:** Increase mic input gain / mic proximity / macOS mic mode check (`Standard`), re-test SNR, and then move toward synchronized vocal capture and pitch/rhythm comparison.
