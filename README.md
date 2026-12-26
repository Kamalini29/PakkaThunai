# Pakkathunai (பக்கத்துணை): read it, say it back, remember it

A reading companion for Tamil and English pages. Photograph a page, hear it explained, then recall it aloud and find out what you missed.

Built solo for the Sarvam AI Year-End Hackathon (Read More Books track).

> **Status:** in development.

## The problem
Finishing a page is not the same as remembering it, especially with dense or older Tamil writing.

## How it works
1. **Capture:** upload a photo of a page. Sarvam Document AI extracts the text.
2. **Understand:** Sarvam 105B explains it in simple Tamil or English.
3. **Listen:** Bulbul reads the explanation aloud.
4. **Recall:** say what you remember. Saaras transcribes it.
5. **Feedback:** Sarvam 105B compares your recall with the page and lists what you got, missed or mixed up.
6. **Revisit:** weak passages come back tomorrow, strong ones in 3 days.

```
page photo → Document AI → Sarvam 105B → Bulbul
                              ↑
              your voice → Saaras → feedback → review list
```

## Setup
Requires Python 3.10+ and a Sarvam API key.

```bash
git clone https://github.com/Kamalini29/pakkathunai.git
cd pakkathunai
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export SARVAM_API_KEY="your_key"   # PowerShell: $env:SARVAM_API_KEY="your_key"
streamlit run app.py
```

## Limitations
- OCR quality depends on the photo and the print.
- Feedback is model-generated and can be wrong; check it against the page.

## Roadmap
- [ ] Page to text
- [ ] Explanation and audio
- [ ] Voice recall and feedback
- [ ] Review list
- [ ] Live demo and video

## Author
Kamalini Vaithyanathan ([@Kamalini29](https://github.com/Kamalini29))
