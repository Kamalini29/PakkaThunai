# Pakkathunai (பக்கத்துணை)

A warm reading companion that helps you absorb a page and remember it. Upload a PDF or page image, record a short voice note, or paste a passage. Pakkathunai creates a short spoken recap, a memorable one-sentence hook, and three active-recall questions. You can answer aloud or type your answer to get supportive recall feedback.

Built for the Sarvam AI Year-End Hackathon, Resolution 01: Read More Books.

## Features

- Extract printed text from PDFs and page images with Sarvam Document AI.
- Fall back to pasted or typed text if extraction is unavailable.
- Transcribe a short recorded passage with Saaras.
- Generate a strict-JSON recap and three passage-grounded questions with Sarvam 105B.
- Read the recap aloud with Bulbul text-to-speech.
- Transcribe an optional spoken answer with Saaras and compare it with the passage.
- Work with English, Tamil, Tanglish, Hindi, Malayalam, and Telugu.

## Run locally

Requires Python 3.10+ and a Sarvam API key.

```powershell
cd PakkaThunai
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
# Edit .env and set SARVAM_API_KEY to your key
streamlit run app.py
```

Alternatively, set the key in PowerShell before running Streamlit:

```powershell
$env:SARVAM_API_KEY = "your_key"
streamlit run app.py
```

On Streamlit Community Cloud, add `SARVAM_API_KEY` in **App settings → Secrets**.

## Tests

```powershell
python -m unittest
```

The app makes Sarvam requests only after a user submits content. API-dependent features require a valid API key and available account credits. Voice recording requires browser microphone permission; if it is unavailable, type the answer instead.

## Notes

- Document AI parses up to 20 pages per job. OCR quality depends on page clarity and print quality.
- Recall feedback is model-generated; use the original passage as the source of truth.
- This MVP keeps study content in the current Streamlit session and does not persist a review history.

## Author

Kamalini Vaithyanathan ([@Kamalini29](https://github.com/Kamalini29))
