# Backend

FastAPI app in `main.py`.

From the repository root, after installing dependencies:

```powershell
uvicorn backend.main:app --reload
```

Open `http://127.0.0.1:8000/health` and `http://127.0.0.1:8000/docs`.

`POST /predict` responds with HTTP 503. That is expected in this phase: no checkpoint has been trained.
