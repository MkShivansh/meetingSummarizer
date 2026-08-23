"""
Main Streamlit application for the AI Meeting Summarizer.

This file is responsible for the user interface.

The actual AI processing is kept in the service layer:

    app.py
        ↓
    pipeline.py
        ↓
    Groq Whisper + Gemini
        ↓
    SQLite

Keeping these responsibilities separate makes the application
easier to understand, test, and maintain.
"""

import os
import tempfile

import streamlit as st

def display_action_items(action_items: list) -> None:
    """
    Display meeting action items as a clean table.

    The data comes directly from Gemini's structured output.
    Missing assignees or deadlines are displayed as
    "Not specified" instead of showing Python's None value.
    """

    # If Gemini did not identify any action items, give the user
    # a clear message instead of displaying an empty table.
    if not action_items:
        st.info(
            "No action items were identified in the meeting."
        )
        return


    # Build rows for Streamlit's dataframe/table display.
    rows = []

    for index, action in enumerate(
        action_items,
        start=1,
    ):

        # Read each field safely. This protects the UI if the AI
        # response doesn't contain one of the expected fields.
        task = action.get(
            "task",
            "Task not specified",
        )

        assignee = action.get(
            "assignee"
        )

        deadline = action.get(
            "deadline"
        )


        # Gemini uses null when the transcript does not mention
        # an assignee or deadline. We turn that into a friendly
        # value for the person using the application.
        if not assignee:
            assignee = "Not specified"

        if not deadline:
            deadline = "Not specified"


        rows.append(
            {
                "#": index,
                "Action Item": task,
                "Responsible": assignee,
                "Deadline": deadline,
            }
        )


    # Display the completed list as a clean interactive table.
    st.dataframe(
        rows,
        use_container_width=True,
        hide_index=True,
    )

from services.database import (
    get_all_meetings,
    get_meeting,
    initialize_database,
)
from services.pipeline import process_meeting


# -------------------------------------------------------------
# Page configuration
# -------------------------------------------------------------
#
# This controls the browser tab title, icon, and general layout.
# The wide layout gives the generated meeting information enough
# room to be displayed comfortably.
# -------------------------------------------------------------

st.set_page_config(
    page_title="AI Meeting Summarizer",
    page_icon="🎙️",
    layout="wide",
)


# -------------------------------------------------------------
# Initialize the database
# -------------------------------------------------------------
#
# This is safe to run every time Streamlit starts because the
# database service checks whether the table already exists.
# -------------------------------------------------------------

initialize_database()


# -------------------------------------------------------------
# Application header
# -------------------------------------------------------------

st.title("🎙️ AI Meeting Summarizer")

st.write(
    "Upload a meeting recording to generate a transcript, "
    "summary, key decisions, and action items."
)


# -------------------------------------------------------------
# Meeting name input
# -------------------------------------------------------------
#
# This is optional.
#
# If the user leaves it empty, process_meeting() automatically
# uses the uploaded audio filename as the meeting name.
# -------------------------------------------------------------

meeting_name = st.text_input(
    "Meeting Name (optional)",
    placeholder="Example: Project Review Meeting",
)


# -------------------------------------------------------------
# Audio upload
# -------------------------------------------------------------
#
# These are common audio formats that our transcription API can
# process.
# -------------------------------------------------------------

uploaded_file = st.file_uploader(
    "Upload Meeting Audio",
    type=[
        "mp3",
        "mp4",
        "m4a",
        "wav",
        "ogg",
        "webm",
    ],
    help="Upload a meeting recording for transcription and analysis.",
)


# -------------------------------------------------------------
# Process button
# -------------------------------------------------------------
#
# The button is disabled until an audio file is selected.
# -------------------------------------------------------------

process_button = st.button(
    "🚀 Process Meeting",
    type="primary",
    disabled=uploaded_file is None,
)


if process_button and uploaded_file is not None:

    # ---------------------------------------------------------
    # Save the uploaded file temporarily.
    #
    # Streamlit gives us an UploadedFile object. Our existing
    # transcription service expects a normal file path.
    #
    # Therefore, we create a temporary file and pass its path
    # to the backend pipeline.
    # ---------------------------------------------------------

    temporary_file_path = None

    try:

        # Get the original file extension.
        # For example:
        #
        # meeting.m4a → .m4a
        # meeting.wav → .wav
        #
        # Keeping the extension helps the transcription service
        # correctly identify the uploaded audio format.
        file_extension = os.path.splitext(
            uploaded_file.name
        )[1]

        # Create a temporary file on the user's machine.
        #
        # delete=False is used because the file needs to remain
        # available while the separate processing functions use it.
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=file_extension,
        ) as temporary_file:

            # Write the uploaded audio bytes into the temporary file.
            temporary_file.write(
                uploaded_file.getbuffer()
            )

            temporary_file_path = temporary_file.name


        # -----------------------------------------------------
        # Start the actual AI processing.
        #
        # The pipeline now performs:
        #
        # Audio
        #   ↓
        # Groq Whisper
        #   ↓
        # Transcript
        #   ↓
        # Gemini
        #   ↓
        # Summary / Decisions / Actions
        #   ↓
        # SQLite
        # -----------------------------------------------------

        with st.spinner(
            "Processing the meeting... "
            "This may take a little while."
        ):

            result = process_meeting(
                audio_path=temporary_file_path,
                meeting_name=meeting_name,
            )


        # -----------------------------------------------------
        # Processing completed successfully.
        # -----------------------------------------------------

        st.success(
            f"Meeting processed successfully! "
            f"Meeting ID: {result['meeting_id']}"
        )


        # -----------------------------------------------------
        # Display the generated summary.
        # -----------------------------------------------------

        st.subheader("📝 Meeting Summary")

        st.write(
            result["summary"]
        )


        # -----------------------------------------------------
        # Display key decisions.
        # -----------------------------------------------------

        st.subheader("🎯 Key Decisions")

        decisions = result["key_decisions"]

        if decisions:

            for decision in decisions:
                st.markdown(
                    f"- {decision}"
                )

        else:

            st.info(
                "No clear decisions were identified in the meeting."
            )


        # -----------------------------------------------------
        # Display action items.
        # -----------------------------------------------------

        st.subheader("✅ Action Items")

        display_action_items(
            result["action_items"]
        )


        # -----------------------------------------------------
        # Display the original transcript.
        #
        # This is kept inside an expander so the generated results
        # remain the main focus of the interface.
        # -----------------------------------------------------

        with st.expander("📄 View Full Transcript"):

            st.write(
                result["transcript"]
            )


    except FileNotFoundError as error:

        # This normally indicates that the temporary uploaded file
        # could not be found. It is kept separate so the message is
        # specific instead of looking like an API failure.
        st.error(
            "The uploaded audio file could not be found."
        )

        st.info(
            str(error)
        )


    except ValueError as error:

        # ValueError is used by our validation layer for things such as
        # unsupported formats, empty files, or files larger than the
        # configured size limit.
        st.error(
            "The audio file cannot be processed."
        )

        st.info(
            str(error)
        )


    except RuntimeError as error:

        # RuntimeError is used by the Groq/Gemini service layers when
        # an external API request fails.
        st.error(
            "The AI service could not complete the request."
        )

        st.info(
            str(error)
        )


    except Exception as error:

        # This is the final safety net for unexpected problems.
        #
        # We still show a short message rather than exposing a full
        # Python traceback to the normal application user.
        st.error(
            "Something unexpected happened while processing "
            "the meeting."
        )

        st.info(
            f"Details: {error}"
        )

# -------------------------------------------------------------
# Meeting History
# -------------------------------------------------------------
#
# Every successfully processed meeting is already stored in
# SQLite. This section allows the user to browse those meetings
# without having to process the audio again.
#
# This is also a practical demonstration that our SQLite database
# is actually being used by the application.
# -------------------------------------------------------------

st.divider()

st.header("📚 Meeting History")


# Retrieve all previously saved meetings from SQLite.
meetings = get_all_meetings()


if not meetings:

    # This is shown when the application has not processed
    # any meetings yet.
    st.info(
        "No meetings have been saved yet. "
        "Process a meeting above to create your first history entry."
    )

else:

    # Show the newest meeting first.
    st.write(
        f"{len(meetings)} meeting(s) saved."
    )


    # Create a simple selector instead of displaying every full
    # transcript on the page at the same time.
    meeting_options = {
        (
            f"{meeting['meeting_name']} "
            f"— {meeting['created_at']}"
        ): meeting["id"]
        for meeting in meetings
    }


    selected_label = st.selectbox(
        "Select a meeting to view",
        options=list(meeting_options.keys()),
    )


    # Get the database ID belonging to the selected meeting.
    selected_meeting_id = meeting_options[selected_label]


    # Retrieve the complete meeting from SQLite.
    selected_meeting = get_meeting(
        selected_meeting_id
    )


    if selected_meeting:

        # -----------------------------------------------------
        # Saved summary
        # -----------------------------------------------------

        st.subheader("📝 Summary")

        st.write(
            selected_meeting["summary"]
        )


        # -----------------------------------------------------
        # Saved decisions
        # -----------------------------------------------------

        st.subheader("🎯 Key Decisions")

        decisions = selected_meeting["key_decisions"]

        if decisions:

            for decision in decisions:
                st.markdown(
                    f"- {decision}"
                )

        else:

            st.info(
                "No clear decisions were identified."
            )


        # -----------------------------------------------------
        # Saved action items
        # -----------------------------------------------------

        st.subheader("✅ Action Items")

        display_action_items(
            selected_meeting["action_items"]
        )

        # -----------------------------------------------------
        # Saved transcript
        # -----------------------------------------------------
        #
        # We keep the transcript inside an expander because it
        # can be considerably longer than the summary.
        # -----------------------------------------------------

        with st.expander("📄 View Full Transcript"):

            st.write(
                selected_meeting["transcript"]
            )