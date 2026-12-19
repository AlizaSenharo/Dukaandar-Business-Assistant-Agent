def transcribe_audio(audio_path):
    if not audio_path:
        raise ValueError("Audio file path is required.")

    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise RuntimeError(
            "Please install faster-whisper first."
        ) from exc

    model = WhisperModel(
        "small",
        device="cpu",
        compute_type="int8"
    )

    segments, info = model.transcribe(
        audio_path,
        beam_size=5
    )

    transcript = " ".join(
        segment.text.strip()
        for segment in segments
    )

    if not transcript.strip():
        raise ValueError(
            "No speech could be recognized from this audio."
        )

    return transcript.strip()
