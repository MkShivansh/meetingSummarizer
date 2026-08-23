"""
Meeting audio transcription service.

This module has one responsibility:

    Audio file → Text transcript

Groq's Whisper model automatically handles the spoken language,
so we do not force the meeting to use English or any other language.

The API key is loaded from the local .env file and is never
written directly into this source code.
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
from groq import APIError


# Load environment variables from the local .env file.
# This keeps the API key separate from the source code.
load_dotenv()


# Read the Groq API key from the environment.
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY was not found. "
        "Please add your Groq API key to the local .env file."
    )


# Create the Groq client using the API key.
client = Groq(api_key=GROQ_API_KEY)


# Free-tier multilingual Whisper model selected for the project.
TRANSCRIPTION_MODEL = "whisper-large-v3-turbo"

# Audio formats accepted by the application.
#
# Keeping this list in one place means we can update supported
# formats later without changing the transcription function.
SUPPORTED_AUDIO_FORMATS = {
    ".mp3",
    ".mp4",
    ".m4a",
    ".wav",
    ".ogg",
    ".webm",
}


# Maximum audio file size accepted by our application.
#
# 25 MB keeps accidental huge uploads away from the API while
# still being generous for normal meeting recordings.
MAX_AUDIO_SIZE_MB = 25

MAX_AUDIO_SIZE_BYTES = (
    MAX_AUDIO_SIZE_MB * 1024 * 1024
)

def validate_audio_file(audio_path: str) -> None:
    """
    Validate a meeting audio file before sending it to Groq.

    This function raises a clear error when the file is not suitable
    for processing.

    Parameters
    ----------
    audio_path : str
        Path to the audio file.
    """

    # Convert the supplied path into a Path object.
    file_path = Path(audio_path)


    # Check whether the file actually exists.
    if not file_path.exists():
        raise FileNotFoundError(
            f"Audio file was not found: {file_path}"
        )


    # Check whether the file has a supported audio extension.
    #
    # suffix.lower() ensures that files such as .MP3 and .mp3
    # are treated the same way.
    if file_path.suffix.lower() not in SUPPORTED_AUDIO_FORMATS:

        supported_formats = ", ".join(
            sorted(SUPPORTED_AUDIO_FORMATS)
        )

        raise ValueError(
            f"Unsupported audio format: {file_path.suffix}. "
            f"Supported formats are: {supported_formats}"
        )


    # Check the actual file size.
    file_size = file_path.stat().st_size


    # An empty file cannot contain a useful meeting recording.
    if file_size == 0:
        raise ValueError(
            "The uploaded audio file is empty."
        )


    # Prevent unnecessarily large uploads from reaching the API.
    if file_size > MAX_AUDIO_SIZE_BYTES:

        raise ValueError(
            f"The audio file is too large. "
            f"The maximum allowed size is "
            f"{MAX_AUDIO_SIZE_MB} MB."
        )


def transcribe_audio(audio_path: str) -> str:
    """
    Convert a meeting audio file into a text transcript.

    """

    # Run all local validation checks before contacting the API.
    validate_audio_file(audio_path)

    file_path = Path(audio_path)

    try:

        # Open the recording in binary mode because the Groq API expects the actual audio file data.
        with open(file_path, "rb") as audio_file:

            # Send the recording to Whisper.
            # We don't specify a language, allowing Whisper to handle multilingual meeting audio automatically.
            transcription = client.audio.transcriptions.create(
                file=audio_file,
                model=TRANSCRIPTION_MODEL,
            )

    except APIError as error:

        # Convert the provider-specific API error into a simpler application-level error. The Streamlit interface can then display this without exposing a long technical traceback.
        raise RuntimeError(
            "The transcription service could not process the audio. "
            "Please check your Groq API key, internet connection, "
            "or free-tier usage limit."
        ) from error


    # Return only the actual transcript text.
    return transcription.text