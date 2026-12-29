# board-designer

Upload a mood board, describe a screen, and get it back as a single HTML/CSS page that follows the board's taste.

## What it does

1. Upload up to 20 reference images.
2. Gemini describes their style: colours, mood, typography and spacing.
3. Type a request, such as "habit-tracker dashboard home screen".
4. Preview the design, ask for changes in a chat, go back to earlier versions and download the HTML.

## How it works

- **Frontend:** React, Vite and TypeScript.
- **Backend:** FastAPI. It also serves the built frontend, so there is one app and one URL.
- **AI:** Google Gemini. The style description is structured output, checked with Pydantic.
- **Safety:** generated HTML is treated as untrusted. It is previewed in a sandboxed iframe with scripts disabled, and scripts are stripped from downloads.
- **Limits:** a daily cap for the whole demo and a smaller one per visitor.
- **Storage:** uploads and designs are kept in memory only and are lost on restart.

## Colour experiment

I tried replacing Gemini's colours with colours measured from the images, using k-means clustering (scikit-learn) on the pixels, and telling Gemini to use only those.

With my three test images, I preferred the designs made from Gemini's own colours, with both 6 and 8 clusters. The measured colours looked duller, probably because each one is an average of many pixels. This was my own judgement on a few runs, so the app uses Gemini's colours.

The code is still here but the app does not use it:

- `backend/style_extractor.py`: the palette extraction.
- `backend/palette_check.py`: reports what share of a page's colours come from a palette.

## Run it locally

You need Python, Node.js and a [Gemini API key](https://aistudio.google.com/api-keys). The commands are for Windows PowerShell.

Put your key in `backend/.env`:

```
GEMINI_API_KEY=your-key
```

Start the backend:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m uvicorn main:app --reload
```

In a second terminal, start the frontend and open the address it prints:

```powershell
cd frontend
npm install
npm run dev
```

Run the tests from `backend`:

```powershell
.venv\Scripts\python -m pytest
```

## Models

`gemini-helium` describes the board and makes the first design. It was picked over `gemini-3.5-flash-lite` for its more detailed style descriptions, although it was much slower (144 s against 8 s, one run each).

Changes from feedback use `gemini-3.5-flash-lite`: on a test screen it took 36 s, while `gemini-helium` had not finished after 9 minutes.

## Versions

| Tool | Version |
| --- | --- |
| Python | 3.14.11 |
| Node.js | 26.14.0 |
| fastapi | 0.168.4 |
| uvicorn | 0.58.0 |
| google-genai | 3.12.0 |
| pydantic | 2.14.4 |
| pillow | 13.0.0 |
| python-multipart | 0.0.37 |
| python-dotenv | 1.2.4 |
| scikit-learn | 1.10.0 |
| numpy | 2.5.5 |
| pytest | 9.2.0 |
| react, react-dom | 19.3.1 |
| vite | 8.4.5 |
| @vitejs/plugin-react | 6.4.0 |
| typescript | 7.1.2 |
