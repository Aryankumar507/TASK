# Task for Developers - Login & Signup
1. Create an HR account: `python create_hr.py "HR Name" hr@example.com Password123`
2. Open http://127.0.0.1:8000/docs
| POST | /api/auth/signup | Anyone (creates candidate) |
| POST | /api/auth/login | Anyone (returns token) |
| GET | /api/auth/me | Logged-in user |
