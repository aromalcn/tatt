---
description: Run the Tattoo Studio Django project
---

1. Activate variable environment:

   ```bash
   source .venv/bin/activate
   ```

2. Install dependencies (if not already installed):

   ```bash
   pip install -r requirements.txt
   ```

3. Run database migrations:

   ```bash
   python manage.py migrate
   ```

4. Run the development server:
   ```bash
   // turbo
   python manage.py runserver
   ```
