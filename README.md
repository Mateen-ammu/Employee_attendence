
# Employee Attendance Management System

An Employee Attendance Management System developed using Python, FastAPI, and MySQL. It helps employees manage their daily attendance and allows administrators to view attendance records.

## Features

- Employee registration
- Secure login using JWT authentication
- Employee check-in
- Employee check-out
- View individual attendance records
- Admin access to attendance records

## Technologies Used

- Python
- FastAPI
- MySQL
- JWT Authentication
- Uvicorn

## Project Structure

```text
Employee_Attendance_FastAPI/
│
├── main.py
├── requirements.txt
├── .env.example
└── .gitignore
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Mateen-ammu/Employee_attendence.git
```

### 2. Open the Project Folder

```bash
cd Employee_attendence
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project folder and add the following configuration:

```env
SECRET_KEY=your_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=Employee_attendance_system
```

Replace the placeholder values with your actual configuration.

### 5. Run the Application

```bash
python -m uvicorn main:app --reload
```

### 6. Access API Documentation

Open the following URL in your browser:

http://127.0.0.1:8000/docs

You can view and test the available API endpoints through Swagger UI.

## Security

- Environment variables are used to store sensitive configuration details.
- The `.env` file is excluded from Git using `.gitignore`.
- The `.env.example` file provides a sample configuration.

## Author

**Mateen Ammu**

[GitHub Profile](https://github.com/Mateen-ammu)
