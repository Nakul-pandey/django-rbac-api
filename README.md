# RBAC API System — Django REST Framework

A Role-Based Access Control API with JWT authentication built with Django REST Framework.

## Roles
- **Admin** — full access
- **Professor** — create and manage courses
- **Student** — browse and enroll in courses

## Setup

1. Clone the repo
   git clone https://github.com/Nakul-pandey/your-repo-name.git
   cd your-repo-name

2. Create virtual environment
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # Mac/Linux

3. Install dependencies
   pip install -r requirements.txt

4. Set up environment variables
   Copy .env.example to .env and fill in your own secret keys

5. Run migrations
   python manage.py migrate

6. Start the server
   python manage.py runserver

## API Endpoints

| Method | Endpoint | Access |
|--------|----------|--------|
| POST | /register/ | Public |
| POST | /login/ | Public |
| GET | /user/ | Authenticated |
| POST | /logout/ | Authenticated |
| GET | /api/courses/ | Authenticated |
| POST | /api/courses/ | Professor only |
| GET | /api/courses/my_courses/ | Professor only |
| POST | /api/courses/{id}/enroll/ | Student only |