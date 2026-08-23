"""
Complete meeting processing pipeline.

This module connects the application's main processing stages:

    Audio file -> Groq Whisper -> Transcript -> Gemini ->  Summary / Decisions / Action Items -> SQLite

The meeting itself is never hardcoded.

The function receives an audio file supplied by the user and
processes that file dynamically.
"""

from pathlib import Path

from services.database import save_meeting
from services.summarization import analyze_meeting
from services.transcriptions import transcribe_audio


def process_meeting(
    audio_path: str,
    meeting_name: str | None = None,
) -> dict:
    """
    Process and save one complete meeting.

    Parameters
    ----------
    audio_path : str
        Path to the uploaded meeting audio file.

    meeting_name : str | None
        Optional name entered by the user.

        If the user does not provide a name, we automatically use
        the uploaded audio filename without its extension.

    Returns
    -------
    dict
        The transcript, AI analysis, and database ID of the
        processed meeting.
    """

    # STEP 1: Determine the meeting name.
    # If the user supplied a name, we use it.
    # Otherwise, we fall back to the audio filename.

    # Example:
    #
    # "Client Project Review.m4a"
    #              ↓
    # "Client Project Review"

    if meeting_name and meeting_name.strip():
        final_meeting_name = meeting_name.strip()
    else:
        final_meeting_name = Path(audio_path).stem

    # STEP 2: Convert the uploaded audio into text.
    # Groq Whisper handles the actual speech recognition.
    # No meeting content is hardcoded here.

    transcript = transcribe_audio(audio_path)

    # STEP 3: Send the actual transcript to Gemini.
    # Gemini analyzes whatever was spoken in the uploaded meeting and extracts the required information.

    analysis = analyze_meeting(transcript)

    # STEP 4: Save the processed meeting in SQLite.
    # The database receives the dynamically generated transcript summary, decisions, and action items.

    meeting_id = save_meeting(
        meeting_name=final_meeting_name,
        transcript=transcript,
        summary=analysis.get("summary", ""),
        key_decisions=analysis.get("key_decisions", []),
        action_items=analysis.get("action_items", []),
    )

    # STEP 5: Return everything the application needs.
    # Returning the database ID is useful because Streamlit can tell the user that the meeting was successfully saved and can later use that ID to retrieve it.

    return {
        "meeting_id": meeting_id,
        "meeting_name": final_meeting_name,
        "transcript": transcript,
        "summary": analysis.get("summary", ""),
        "key_decisions": analysis.get("key_decisions", []),
        "action_items": analysis.get("action_items", []),
    }