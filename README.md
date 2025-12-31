# Flipbook Creator

A Django-based web application that allows users to create interactive flipbooks from PDFs or images, similar to Heyzine.com.

## Features

- User registration and authentication
- Create and manage multiple flipbooks
- Upload PDFs to automatically convert to flipbook pages
- Add individual pages with images and text
- Customize flipbook appearance (page turn effects, colors, etc.)
- Share flipbooks with public links
- Responsive flipbook viewer with page navigation
- Download and embed functionality

## Requirements

- Python 3.8+
- Django 4.2+
- PyMuPDF (for PDF processing)
- Pillow (for image handling)

## Installation

1. Clone the repository
2. Create a virtual environment:
   ```
   python -m venv venv
   ```
3. Activate the virtual environment:
   - On Windows: `venv\Scripts\activate`
   - On macOS/Linux: `source venv/bin/activate`
4. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
5. Run migrations:
   ```
   python manage.py makemigrations
   python manage.py migrate
   ```
6. Create a superuser (optional):
   ```
   python manage.py createsuperuser
   ```
7. Start the development server:
   ```
   python manage.py runserver
   ```

## Usage

1. Register an account or log in
2. Create a new flipbook from the dashboard
3. Add pages by uploading images or PDFs
4. Customize the appearance and settings
5. Share your flipbook using the sharing options

## Project Structure

- `flipbook_project/` - Main Django project settings
- `flipbooks/` - Main application with models, views, and templates
- `templates/` - HTML templates
- `static/` - CSS, JavaScript, and other static files
- `media/` - User uploaded files (images, PDFs)

## Technologies Used

- Backend: Django (Python)
- Frontend: HTML, CSS, JavaScript
- Database: SQLite (default) or any database supported by Django
- PDF Processing: PyMuPDF
- UI Framework: Bootstrap 5
