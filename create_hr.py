"""Create an HR account (HR cannot sign up from the API).

Usage:  python create_hr.py "HR Name" hr@example.com Password123
"""
import sys

from app import crud
from app.database import SessionLocal
from app.schemas import RoleName, UserCreate

name, email, password = sys.argv[1:4]
data = UserCreate(full_name=name, email=email, password=password)

with SessionLocal() as db:
    crud.create_default_roles(db)
    if crud.get_user_by_email(db, data.email):
        print("This email already exists.")
    else:
        crud.create_user(db, data, RoleName.HR)
        print(f"HR account created: {data.email}")
