# Development Commands

## Backend

To run the FastAPI server:
```powershell
cd "C:\Users\Santhosh Kumar\OneDrive\Desktop\AI-Context-Intelligence-Hub\backend"
.venv\Scripts\activate
python -m uvicorn app.main:app --reload
```

To run backend tests:
```powershell
cd "C:\Users\Santhosh Kumar\OneDrive\Desktop\AI-Context-Intelligence-Hub\backend"
.venv\Scripts\activate
pytest -q
```

To compile backend python files to verify syntax:
```powershell
cd "C:\Users\Santhosh Kumar\OneDrive\Desktop\AI-Context-Intelligence-Hub\backend"
.venv\Scripts\activate
python -m compileall app
```

## Frontend

To run the Next.js development server:
```powershell
cd "C:\Users\Santhosh Kumar\OneDrive\Desktop\AI-Context-Intelligence-Hub\frontend"
npm run dev
```

To build for production:
```powershell
cd "C:\Users\Santhosh Kumar\OneDrive\Desktop\AI-Context-Intelligence-Hub\frontend"
npm run build
```
