# Capstone - Django User Authentication & Registration

A comprehensive Django project for user registration, authentication, and profile management.

## Features

- **User Registration**: Create new user accounts with email verification
- **User Authentication**: Secure login and logout functionality
- **User Profiles**: View and edit user profile information
- **Public Profiles**: View other users' public profiles
- **Session Management**: Secure session handling with Django's built-in system
- **Password Management**: Secure password hashing and validation
- **Bootstrap UI**: Responsive and modern user interface
- **Admin Panel**: Django admin interface for managing users and content

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

## Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd c:\Users\sigri\Documents\IPT
   ```

2. **Create and activate a virtual environment (optional but recommended):**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install required packages:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations:**
   ```bash
   python manage.py migrate
   ```

5. **Create a superuser account (if not already created):**
   ```bash
   python manage.py createsuperuser
   ```

## Running the Development Server

Start the Django development server:

```bash
python manage.py runserver
```

The server will start at `http://127.0.0.1:8000/`

Access the application:
- Home page: `http://127.0.0.1:8000/`
- Registration: `http://127.0.0.1:8000/register/`
- Login: `http://127.0.0.1:8000/login/`
- Admin panel: `http://127.0.0.1:8000/admin/`

## Admin Credentials

- **Username**: admin
- **Email**: admin@capstone.com
- **Password**: (Set during superuser creation or use `python manage.py changepassword admin`)

## Project Structure

```
Capstone/
├── manage.py                 # Django management script
├── db.sqlite3               # SQLite database
├── requirements.txt         # Project dependencies
├── Capstone/               # Main project configuration
│   ├── settings.py         # Project settings
│   ├── urls.py            # Main URL configuration
│   ├── wsgi.py            # WSGI configuration
│   └── asgi.py            # ASGI configuration
├── users/                 # Users app
│   ├── models.py          # User models (uses Django's built-in User model)
│   ├── views.py           # User views (registration, login, profile)
│   ├── forms.py           # User forms
│   ├── urls.py            # App URL patterns
│   ├── admin.py           # Admin configuration
│   └── migrations/        # Database migrations
└── templates/             # HTML templates
    └── users/
        ├── base.html      # Base template with navigation
        ├── home.html      # Home page
        ├── register.html  # Registration page
        ├── login.html     # Login page
        ├── profile.html   # User profile page
        └── user_detail.html # Public user profile
```

## API Endpoints

### Authentication Routes

| Route | Method | Description |
|-------|--------|-------------|
| `/` | GET | Home page |
| `/register/` | GET, POST | User registration |
| `/login/` | GET, POST | User login |
| `/logout/` | GET | User logout (logout and redirect to home) |
| `/profile/` | GET, POST | View and edit user profile |
| `/user/<username>/` | GET | View public user profile |

## Views and Functionality

### `register` view
- **URL**: `/register/`
- **Methods**: GET, POST
- **Description**: Handles user registration with form validation
- **Features**:
  - Email validation and uniqueness check
  - Username uniqueness check
  - Password strength validation
  - Auto-login after registration

### `user_login` view
- **URL**: `/login/`
- **Methods**: GET, POST
- **Description**: Handles user login with authentication
- **Features**:
  - Username/email authentication
  - Session management
  - Redirect to home on success

### `user_logout` view
- **URL**: `/logout/`
- **Methods**: GET
- **Description**: Logs out the current user
- **Features**:
  - Destroys user session
  - Redirects to home page
  - Login required

### `user_profile` view
- **URL**: `/profile/`
- **Methods**: GET, POST
- **Description**: Display and edit user profile
- **Features**:
  - Edit first name, last name, and email
  - Email uniqueness validation
  - Login required
  - Success message on update

### `user_detail` view
- **URL**: `/user/<username>/`
- **Methods**: GET
- **Description**: View public user profile
- **Features**:
  - Display user information
  - Show member since date
  - Show last login time
  - Edit button only for own profile

### `home` view
- **URL**: `/`
- **Methods**: GET
- **Description**: Home page with user statistics
- **Features**:
  - Display total registered users
  - Conditional content for authenticated/unauthenticated users
  - Quick access to registration and login

## Forms

### UserRegistrationForm
Custom registration form extending Django's UserCreationForm
- Fields: username, email, first_name (optional), last_name (optional), password1, password2
- Validations: Email uniqueness, username uniqueness, password strength

### UserLoginForm
Custom login form extending Django's AuthenticationForm
- Styled for Bootstrap integration
- Simple username and password fields

### UserProfileForm
User profile update form
- Fields: first_name, last_name, email
- Validations: Email uniqueness (excluding current user)

## Security Features

- CSRF protection enabled
- CORS headers configured
- Session-based authentication
- Password hashing with Django's secure algorithms
- SQL injection prevention through ORM
- XFrame protection enabled

## Customization

### Changing Database

To use PostgreSQL instead of SQLite, update `settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'capstone_db',
        'USER': 'your_db_user',
        'PASSWORD': 'your_db_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

### Modifying Email Configuration

To enable email functionality, add to `settings.py`:

```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'your-smtp-server.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@example.com'
EMAIL_HOST_PASSWORD = 'your-password'
DEFAULT_FROM_EMAIL = 'noreply@capstone.com'
```

## Troubleshooting

### ModuleNotFoundError: No module named 'users'
- Ensure the `users` app is added to `INSTALLED_APPS` in `settings.py`
- Verify the `users` directory exists in the project root

### Static files not loading
- Run `python manage.py collectstatic` to collect static files
- Check `STATIC_URL` and `STATIC_ROOT` in `settings.py`

### Database migration errors
- Run `python manage.py makemigrations` to create migrations
- Run `python manage.py migrate` to apply migrations

### Admin changes not appearing
- Clear browser cache
- Make sure migrations are applied
- Restart the development server

## Development

### Creating fixtures for testing

```bash
python manage.py dumpdata users > fixtures/users.json
```

### Running tests

```bash
python manage.py test
```

### Creating new migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

## Production Deployment

Before deploying to production:

1. Set `DEBUG = False` in `settings.py`
2. Update `ALLOWED_HOSTS` with your domain
3. Generate a new `SECRET_KEY`
4. Use a production database (PostgreSQL recommended)
5. Set up proper static file serving
6. Use a production-grade server (Gunicorn, uWSGI)
7. Enable HTTPS
8. Set up proper logging
9. Configure email backend

## Dependencies

- Django 4.2
- djangorestframework 3.14.0
- django-cors-headers 4.3.0
- python-decouple 3.8

See `requirements.txt` for the full list.

## License

This project is open source and available under the MIT License.

## Support

For issues or questions, please refer to the Django documentation:
- Django Docs: https://docs.djangoproject.com/
- Django REST Framework: https://www.django-rest-framework.org/

## Author

Created as a Capstone project for user authentication and registration.

---

**Happy coding!** 🚀
