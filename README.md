# Task for Developers - Login & Signup

1. `python -m venv venv` then activate it, then `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and fill in your MySQL details
3. In MySQL run: `CREATE DATABASE task_for_developers;`
4. `uvicorn app.main:app --reload` (tables are created automatically)
5. Create an HR account: `python create_hr.py "HR Name" hr@example.com Password123`
6. Open http://127.0.0.1:8000/docs

| Method | URL | Who |
|---|---|---|
| POST | /api/auth/signup | Anyone (creates candidate) |
| POST | /api/auth/login | Anyone (returns token) |
| GET | /api/auth/me | Logged-in user |
