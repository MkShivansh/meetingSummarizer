# Meeting Summarizer

An AI-powered meeting summarization application that converts meeting recordings into useful, structured information.

The application uses Groq Whisper for speech-to-text transcription and Google Gemini for meeting analysis. Processed meetings are stored locally using SQLite and can be viewed later through the Meeting History section.

---

## Features

- Upload meeting audio recordings
- Support for multilingual meeting audio
- Automatic speech-to-text transcription
- AI-generated meeting summaries
- Key decision extraction
- Action-item extraction
- Responsible person identification
- Deadline identification
- Local SQLite meeting history
- View previously processed meetings
- API keys stored securely using `.env`
- Simple Streamlit web interface
- No local AI model download required

---

## How It Works

The application follows this pipeline:

```text
Meeting Audio
     |
     v
Groq Whisper
     |
     v
Transcript
     |
     v
Google Gemini
     |
     +-- Meeting Summary
     +-- Key Decisions
     +-- Action Items
              |
              +-- Task
              +-- Responsible Person
              +-- Deadline
     |
     v
SQLite Database
     |
     v
Streamlit Interface
```

### 1. Audio Upload

The user uploads a meeting recording through the Streamlit interface.

### 2. Transcription

The audio is sent to Groq's Whisper model:

```text
whisper-large-v3-turbo
```

The model converts the spoken conversation into text and can handle multilingual meeting recordings without requiring the user to manually select a language.

### 3. Meeting Analysis

The generated transcript is sent to Google Gemini.

Gemini extracts:

- A concise meeting summary
- Key decisions
- Action items
- Responsible people
- Deadlines

The prompt instructs Gemini to use only information supported by the transcript and to avoid inventing missing information.

### 4. Database Storage

The processed meeting is stored locally in SQLite.

The database contains:

- Meeting ID
- Meeting name
- Date/time
- Transcript
- Summary
- Key decisions
- Action items

### 5. Meeting History

Previously processed meetings can be selected from the Meeting History section and viewed again without re-running the AI APIs.

---

## Demo Video

[Watch the AI Meeting Summarizer Demo](https://github.com/MkShivansh/meetingSummarizer/releases/tag/v1.0.0)

---

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Web interface |
| Groq Whisper | Speech-to-text transcription |
| Google Gemini | Meeting analysis |
| SQLite | Local meeting storage |
| python-dotenv | Secure API-key configuration |
| Git / GitHub | Version control |

---

## Project Structure

```text
meetingSummarizer/
|
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
|
├── data/
|   └── .gitkeep
|
└── services/
    ├── __init__.py
    ├── database.py
    ├── pipeline.py
    ├── summarization.py
    └── transcriptions.py
```

### Main Files

#### `app.py`

Contains the Streamlit user interface and connects the UI to the processing pipeline.

#### `services/transcriptions.py`

Handles audio validation and Groq Whisper transcription.

#### `services/summarization.py`

Sends the transcript to Gemini and extracts structured meeting information.

#### `services/pipeline.py`

Connects transcription, summarization, and database storage into one processing pipeline.

#### `services/database.py`

Creates and manages the local SQLite database.

#### `data/`

Stores the locally generated SQLite database.

The database itself is ignored by Git.

---

## Requirements

Before running the application, make sure you have:

- Python 3.14 or a compatible Python version
- Git
- A Groq API key
- A Google Gemini API key

No local AI model needs to be downloaded.

---

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/MkShivansh/meetingSummarizer.git
cd meetingSummarizer
```

### 2. Create a Virtual Environment

#### Windows

```powershell
python -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\Activate.ps1
```

#### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

---

## API Key Configuration

Create a local `.env` file in the project root.

You can use `.env.example` as a template:

```text
GROQ_API_KEY=your_groq_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here
```

Replace the placeholder values with your own API keys.

### Important

Never commit your `.env` file to GitHub.

The project already includes `.env` in `.gitignore`.

---

## Running the Application

Start Streamlit:

```bash
streamlit run app.py
```

Alternatively, you can run:

```bash
python -m streamlit run app.py
```

The application will open in your browser.

### Basic Workflow

1. Enter an optional meeting name.
2. Upload a meeting recording.
3. Click **Process Meeting**.
4. Wait for transcription and AI analysis.
5. View:
   - Meeting summary
   - Key decisions
   - Action items
   - Responsible people
   - Deadlines
   - Full transcript
6. Open Meeting History to view previously processed meetings.

If no meeting name is entered, the application automatically uses the uploaded filename as the meeting name.

---

## Supported Audio Formats

The application accepts:

```text
.mp3
.mp4
.m4a
.wav
.ogg
.webm
```

The current application limits uploaded audio files to 25 MB.

---

## Multilingual Support

The transcription layer does not require the user to manually select a language.

Groq Whisper processes the uploaded recording and generates the corresponding transcript.

The project has been tested with both:

- English meeting audio
- Hindi meeting audio

The generated meeting analysis is currently presented in English.

---

## Data Storage

Meeting information is stored locally using SQLite.

The database is automatically created at:

```text
data/meetings.db
```

The database is intentionally excluded from Git because it contains locally generated meeting information.

A fresh clone of the repository automatically creates the required database when the application runs.

---

## Security

API keys are loaded from environment variables using `python-dotenv`.

The following files are intentionally excluded from Git:

```text
.env
.venv/
*.db
*.sqlite
*.sqlite3
```

Local meeting recordings are also excluded from Git.

Do not share your API keys publicly or commit them to source control.

---

## API Usage

The project does not require a paid local software stack or local AI model installation.

It uses external Groq and Google Gemini APIs. Availability, rate limits, quotas, and free-tier policies are controlled by the respective API providers and may change over time.

Users should check the current provider terms and usage limits when creating their own API keys.

---

## Testing

The project was tested using:

- English meeting audio
- Hindi meeting audio
- Audio validation
- Gemini meeting analysis
- SQLite persistence
- Meeting History retrieval
- Streamlit UI processing

The complete processing pipeline was tested as:

```text
Audio -> Transcription -> AI Analysis -> SQLite -> UI
```

---

## Future Improvements

Possible future improvements include:

- Speaker identification
- Speaker-wise transcripts
- Automatic timestamps
- Search across meeting history
- Export summaries as PDF or DOCX
- Calendar/task integration
- More advanced meeting analytics
- User-selectable output languages

---

## Project

**AI Meeting Summarizer**

Built using Python, Streamlit, Groq Whisper, Google Gemini, and SQLite.
