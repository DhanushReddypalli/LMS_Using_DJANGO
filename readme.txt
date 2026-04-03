# Project Requirements Document

Authentication (Login Module)
• Create a login API.
• Generate a token after successful login.
• Store user_name, user_id, and role in HTTP-only cookies.
• Implement Role-Based Access (RBA) for page authorization.
Admin Module
Admin Home Page
• Create an API based on the frontend UI.
• Fetch profile data.
• Fetch dashboard card data.
Trainer Management
• Fetch all trainer details.
• Edit trainer details (Name, Domain, Email, Contact).
• Add new trainer.
Student Management
• Fetch all student details.
• Update student details.
• Add new student.
Course Management
• Fetch all courses.
• Add new courses.
Other Pages
• Analytics Page
• Material Page
• Video Page
• About Page
• Contact Page
• Notification Page
• Settings Page
Trainer Module
Trainer Home Page
• Create Trainer Home Page.
Student Details
• Fetch student details with course progress.
Materials
• Upload materials using Database and AWS S3.
• Fetch materials from Database and S3.
Videos
• Upload videos (MP4) using Database and AWS S3.
• Fetch videos from Database and S3.
Assignments
• Upload assignments.
• Fetch assignments.
• Manage assignments using Database and S3.
Session Management
• Create new sessions.
• Implement session security.
Student Module
Student Home Page
• Create Student Home Page.
My Trainers
• Fetch trainers based on domain.
Materials
• Fetch materials from S3 based on course/domain.
Videos
• Fetch videos from S3 based on course/domain.
Assignments
• Fetch assignments from S3.
Database Design
Users Table
• user_id INT (Primary Key)
• user_name VARCHAR(50)
• password VARCHAR(255)
• role VARCHAR(15) NOT NULL
Trainer Table
• user_id INT (Foreign Key)
• name VARCHAR(255)
• email VARCHAR(255)
• mobile INT
• domain VARCHAR(15)
Student Table
• user_id INT (Foreign Key)
• name VARCHAR(255)
• email VARCHAR(255)
• mobile INT
• domain VARCHAR(15)
Backend Optimization
• Use common utility files for DB, AWS, authorization, token verification, and payload
initialization.
• Organize APIs into admin-api.js, trainer-api.js, and student-api.js inside routes folder.


#execution steps


1. Open a terminal in the project folder
Terminal → New Terminal, then:

cd c:\Users\patne\OneDrive\Desktop\lms_using_django
2. Use the project’s virtual environment (.venv)
You already have a .venv folder. In PowerShell:

.\.venv\Scripts\Activate.ps1
If you get an execution policy error, either run once:

Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
or skip activation and prefix commands with .\.venv\Scripts\python.exe (below).

3. Install dependencies (first time / after requirements.txt changes)
python -m pip install -r requirements.txt
(If you didn’t activate the venv, use .\.venv\Scripts\python.exe -m pip install -r requirements.txt.)

4. Apply database migrations
python manage.py migrate
This updates db.sqlite3 so tables exist.

5. (Optional) Create an admin user for /admin/django/
python manage.py createsuperuser
Use user_name when it asks for username. Choose role admin in Django admin if you edit the user there.

6. Start the development server
python manage.py runserver
Default URL: http://127.0.0.1:8000/

API examples:
POST http://127.0.0.1:8000/api/auth/login/
Django admin (if you created superuser):
http://127.0.0.1:8000/admin/django/
Stop the server: Ctrl+C in the terminal.