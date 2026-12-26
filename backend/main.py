"""The backend server. Run from the backend folder:

    .venv\\Scripts\\python -m uvicorn main:app --reload
"""

from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def hello():
    return {"message": "hello"}
