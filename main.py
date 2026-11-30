from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from jose import jwt
from jose.exceptions import JWTError
import mysql.connector
import bcrypt
from datetime import datetime, timedelta, timezone
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="Employee Attendance System API",
    version="1.0"
)

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))

connection = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

cursor = connection.cursor(dictionary=True)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


class RegisterUser(BaseModel):
    employee_name: str
    email: str
    password: str


@app.get("/")
def home():
    return {
        "message": "Employee Attendance System API is Running"
    }


@app.post("/register")
def register(user: RegisterUser):

    cursor.execute(
        "SELECT * FROM users WHERE email=%s",
        (user.email,)
    )

    existing_user = cursor.fetchone()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    cursor.execute(
        "SELECT COUNT(*) AS total FROM users"
    )

    count = cursor.fetchone()["total"] + 1

    employee_id = f"EMP{count:03d}"

    hashed_password = bcrypt.hashpw(
        user.password.encode(),
        bcrypt.gensalt()
    ).decode()

    cursor.execute(
        """
        INSERT INTO users
        (
            employee_id,
            employee_name,
            email,
            password,
            role
        )
        VALUES(%s,%s,%s,%s,%s)
        """,
        (
            employee_id,
            user.employee_name,
            user.email,
            hashed_password,
            "EMPLOYEE"
        )
    )

    connection.commit()

    return {
        "message": "Registration Successful",
        "employee_id": employee_id
    }


def create_access_token(user):

    payload = {
        "user_id": user["user_id"],
        "employee_id": user["employee_id"],
        "employee_name": user["employee_name"],
        "role": user["role"],
        "exp": datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return token


def verify_token(token: str = Depends(oauth2_scheme)):

    try:

        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        return payload

    except JWTError:

        raise HTTPException(
            status_code=401,
            detail="Invalid Token"
        )


@app.post("/login")
def login(form_data: OAuth2PasswordRequestForm = Depends()):

    cursor.execute(
        """
        SELECT *
        FROM users
        WHERE email=%s
        """,
        (form_data.username,)
    )

    db_user = cursor.fetchone()

    if db_user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid Email or Password"
        )

    if not bcrypt.checkpw(
        form_data.password.encode(),
        db_user["password"].encode()
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid Email or Password"
        )

    token = create_access_token(db_user)

    return {
        "message": "Login Successful",
        "access_token": token,
        "token_type": "bearer"
    }
@app.post("/check_in")
def check_in(payload=Depends(verify_token)):

    user_id = payload["user_id"]

    today = datetime.now().date()
    current_time = datetime.now(timezone.utc)

    cursor.execute(
        """
        SELECT *
        FROM attendance
        WHERE user_id=%s
        AND attendance_date=%s
        AND check_out_time IS NULL
        """,
        (user_id, today)
    )

    attendance = cursor.fetchone()

    if attendance:
        raise HTTPException(
            status_code=400,
            detail="Already Checked In"
        )

    cursor.execute(
        """
        INSERT INTO attendance
        (
            user_id,
            attendance_date,
            check_in_time
        )
        VALUES(%s,%s,%s)
        """,
        (
            user_id,
            today,
            current_time
        )
    )

    connection.commit()

    return {
        "message": "Check-In Successful"
    }


@app.post("/check_out")
def check_out(payload=Depends(verify_token)):

    user_id = payload["user_id"]

    today = datetime.now().date()
    current_time = datetime.now()

    cursor.execute(
        """
        SELECT attendance_id
        FROM attendance
        WHERE user_id=%s
        AND attendance_date=%s
        AND check_out_time IS NULL
        """,
        (
            user_id,
            today
        )
    )

    attendance = cursor.fetchone()

    if attendance is None:
        raise HTTPException(
            status_code=400,
            detail="Check-In not found"
        )

    cursor.execute(
        """
        UPDATE attendance
        SET check_out_time=%s
        WHERE attendance_id=%s
        """,
        (
            current_time,
            attendance["attendance_id"]
        )
    )

    connection.commit()

    return {
        "message": "Check-Out Successful"
    }


@app.get("/my_attendance")
def my_attendance(payload=Depends(verify_token)):

    user_id = payload["user_id"]

    cursor.execute(
        """
        SELECT
            u.employee_id,
            u.employee_name,
            a.attendance_date,
            a.check_in_time,
            a.check_out_time
        FROM attendance a
        JOIN users u
            ON a.user_id = u.user_id
        WHERE a.user_id=%s
        ORDER BY
            a.attendance_date DESC
        """,
        (user_id,)
    )

    records = cursor.fetchall()

    attendance_list = []

    for record in records:

        attendance_list.append({

            "employee_id": record["employee_id"],
            "employee_name": record["employee_name"],
            "date": str(record["attendance_date"]),
            "check_in": str(record["check_in_time"]),
            "check_out": str(record["check_out_time"])

        })

    return attendance_list


@app.get("/all_attendance")
def all_attendance(payload=Depends(verify_token)):

    if payload["role"] != "ADMIN":
        raise HTTPException(
            status_code=403,
            detail="Access Denied"
        )

    cursor.execute(
        """
        SELECT
            u.employee_id,
            u.employee_name,
            a.attendance_date,
            a.check_in_time,
            a.check_out_time
        FROM attendance a
        JOIN users u
            ON a.user_id = u.user_id
        ORDER BY
            a.attendance_date DESC,
            u.employee_name
        """
    )

    records = cursor.fetchall()

    attendance_list = []

    for record in records:

        attendance_list.append({
            "employee_id": record["employee_id"],
            "employee_name": record["employee_name"],
            "date": str(record["attendance_date"]),
            "check_in": str(record["check_in_time"]),
            "check_out": str(record["check_out_time"])
        })

    return attendance_list