# Quick Start Guide - Capstone Django Project

## Getting Started in 5 Minutes

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run Migrations
```bash
python manage.py migrate
```

### 3. Create Admin Account (If not already created)
```bash
python manage.py createsuperuser
```

### 4. Start Development Server
```bash
python manage.py runserver
```

The server will start at: `http://127.0.0.1:8000`

## Quick Access Links

- **Home Page**: http://127.0.0.1:8000/
- **Register**: http://127.0.0.1:8000/register/
- **Login**: http://127.0.0.1:8000/login/
- **Admin Panel**: http://127.0.0.1:8000/admin/

## Admin Credentials
- **Username**: admin
- **Email**: admin@capstone.com
- **Password**: (Set when creating superuser)

## Using VS Code Tasks

In VS Code, you can run Django commands using the Tasks menu (Ctrl+Shift+B):

1. **Django: Run Server** - Start the development server
2. **Django: Make Migrations** - Create migration files
3. **Django: Migrate** - Apply migrations to database
4. **Django: Create Superuser** - Create a new superuser
5. **Django: Collect Static** - Collect static files
6. **Django: Run Tests** - Run project tests

## Key Features

### User Registration
- Navigate to `/register/`
- Fill in username, email, password
- Optional: Add first name and last name
- Account is automatically activated

### User Login
- Navigate to `/login/`
- Enter username/email and password
- Get redirected to home page on success

### User Profile
- Navigate to `/profile/` (requires login)
- View and edit your profile information
- Update email, first name, and last name

### View Other Profiles
- Navigate to `/user/<username>/`
- View public profile information
- See when user was created and last login

## Database

Default database: **SQLite** (db.sqlite3)

To switch to PostgreSQL, see the README.md file for configuration instructions.

## Project Structure

```
├── manage.py          # Django CLI
├── db.sqlite3         # Database file
├── requirements.txt   # Dependencies
├── Capstone/          # Main project configuration
├── users/             # User authentication app
└── templates/         # HTML templates
    └── users/
        ├── base.html              # Navigation and layout
        ├── home.html              # Home page
        ├── register.html          # Registration form
        ├── login.html             # Login form
        ├── profile.html           # Edit profile
        └── user_detail.html       # View user profile
```

## Common Commands

### Create a new app
```bash
python manage.py startapp app_name
```

### Check for errors
```bash
python manage.py check
```

### Open Django shell
```bash
python manage.py shell
```

### Change admin password
```bash
python manage.py changepassword admin
```

### Export data
```bash
python manage.py dumpdata > backup.json
```

### Import data
```bash
python manage.py loaddata backup.json
```

## Troubleshooting

### Port 8000 is already in use
```bash
python manage.py runserver 8001
```

### Need to reset database
```bash
# Delete db.sqlite3 file
# Run migrations again
python manage.py migrate
```

### Static files not loading in production
```bash
python manage.py collectstatic
```

## Next Steps

1. **Customize Templates**: Edit files in `templates/users/` to match your branding
2. **Add More Features**: Create new apps and models as needed
3. **Set Up Email**: Configure email settings in `Capstone/settings.py`
4. **Deploy**: Follow Django deployment guide for production setup
5. **Add Tests**: Create test files in `users/tests.py`

## Need Help?

- Django Documentation: https://docs.djangoproject.com/
- Django Tutorial: https://docs.djangoproject.com/en/stable/intro/tutorial01/
- Bootstrap Documentation: https://getbootstrap.com/docs/5.3/

---

Happy coding! 🚀
