# board-designer

Turns a set of reference images plus a prompt into one HTML/CSS screen that follows the board's taste.

Work in progress.

## Model

`gemini-helium`, picked on 2026-12-25 over `gemini-3.5-flash-lite` for its more detailed style descriptions. It was much slower (144 s against 8 s, one run each). `gemini-3.8-flash` was unavailable during testing.

Feedback changes use `gemini-3.5-flash-lite` (decided 2026-12-27): on a test screen it took 36 s, while `gemini-helium` had not finished after 9 minutes.

## Versions

Checked on 2026-12-23.

| Tool | Version |
| --- | --- |
| Python | 3.14.11 |
| Node.js | 26.14.0 |

**Backend (Python)**

| Package | Version |
| --- | --- |
| fastapi | 0.168.4 |
| uvicorn | 0.58.0 |
| google-genai (Google Gen AI SDK) | 3.12.0 |
| pydantic | 2.14.4 |
| pillow | 13.0.0 |
| python-multipart | 0.0.37 |
| python-dotenv | 1.2.4 |

**Frontend (TypeScript)**

| Package | Version |
| --- | --- |
| react, react-dom | 19.3.1 |
| vite | 8.4.5 |
| @vitejs/plugin-react | 6.4.0 |
| typescript | 7.1.2 |
