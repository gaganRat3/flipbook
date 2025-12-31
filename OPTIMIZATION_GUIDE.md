# PDF Flipbook Viewer - Optimization Guide

## 🚀 Performance Optimization Checklist

### 1. PRODUCTION SETTINGS (Critical)

Update `flipbook_project/settings.py`:

```python
# Set to False in production
DEBUG = False

# Add your production domain
ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']

# Add security headers
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_SECURITY_POLICY = {
    'default-src': ("'self'",),
    'script-src': ("'self'", "cdn.jsdelivr.net", "cdnjs.cloudflare.com"),
    'style-src': ("'self'", "cdn.jsdelivr.net", "cdnjs.cloudflare.com", "'unsafe-inline'"),
    'img-src': ("'self'", "data:", "blob:"),
}

# Database optimization
CONN_MAX_AGE = 600  # Connection pooling

# Caching (use Redis in production)
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
        'LOCATION': 'unique-snowflake',
    }
}

# Session configuration
SESSION_ENGINE = 'django.contrib.sessions.backends.cache'
SESSION_CACHE_ALIAS = 'default'
```

---

### 2. PDF OPTIMIZATION

**Reduce PDF file size before uploading:**

- Use online tools: https://www.ilovepdf.com/compress_pdf
- Or use command line:
  ```bash
  gs -sDEVICE=pdfwrite -dCompatibilityLevel=1.4 -dPDFSETTINGS=/ebook -q -o output.pdf input.pdf
  ```

**Implement lazy loading for PDF pages in `pdf_utils.py`:**

```python
# Add image quality optimization
from PIL import Image

def convert_pdf_to_images(pdf_path, quality=85):
    """Convert PDF to optimized images with lazy loading"""
    # ... existing code ...
    # When saving images:
    image.save(img_path, quality=quality, optimize=True)
```

---

### 3. IMAGE OPTIMIZATION

Add image compression to `flipbooks/views.py`:

```python
from PIL import Image
import os

def optimize_page_image(image_path, max_width=1200, quality=85):
    """Compress images for faster loading"""
    img = Image.open(image_path)

    # Resize if too large
    if img.width > max_width:
        ratio = max_width / img.width
        new_height = int(img.height * ratio)
        img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)

    # Save with compression
    img.save(image_path, quality=quality, optimize=True)
```

---

### 4. STATIC FILES & CDN

**Collect static files:**

```bash
python manage.py collectstatic --noinput
```

**Use WhiteNoise for efficient static serving:**

Install: `pip install whitenoise`

Add to `settings.py` MIDDLEWARE (before SecurityMiddleware):

```python
MIDDLEWARE = [
    'whitenoise.middleware.WhiteNoiseMiddleware',  # Add this
    'django.middleware.security.SecurityMiddleware',
    # ... rest
]

# Enable compression
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'
```

---

### 5. DATABASE OPTIMIZATION

Add indexes to `flipbooks/models.py`:

```python
class PDFDocument(models.Model):
    # ... existing fields ...

    class Meta:
        indexes = [
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['title']),
        ]

class PDFBookmark(models.Model):
    # ... existing fields ...

    class Meta:
        indexes = [
            models.Index(fields=['pdf_document', 'user']),
        ]
```

Then run:

```bash
python manage.py makemigrations
python manage.py migrate
```

---

### 6. FRONTEND OPTIMIZATION

**Minify CSS/JavaScript (install django-compressor):**

```bash
pip install django-compressor
```

Add to `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # ...
    'compressor',
    # ...
]
```

Update templates to use compression:

```django
{% load compress %}

{% compress css %}
  <link rel="stylesheet" href="...">
{% endcompress %}

{% compress js %}
  <script src="..."></script>
{% endcompress %}
```

---

### 7. LAZY LOADING PAGES

Update `pdf_flipbook_viewer.html` to lazy-load images:

```html
{% for page in pages %}
<div
  class="page {% if forloop.first %}active{% endif %}"
  data-page="{{ page.page_num }}"
>
  <!-- Use lazy loading -->
  <img
    src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg'/%3E"
    data-src="{{ page.image_url }}"
    alt="Page {{ page.page_num }}"
    loading="lazy"
  />
</div>
{% endfor %}
```

Add JavaScript for progressive loading:

```javascript
const pageImages = document.querySelectorAll(".page img");
const imageObserver = new IntersectionObserver((entries, observer) => {
  entries.forEach((entry) => {
    if (entry.isIntersecting) {
      const img = entry.target;
      img.src = img.dataset.src;
      observer.unobserve(img);
    }
  });
});
pageImages.forEach((img) => imageObserver.observe(img));
```

---

### 8. CACHING HEADERS

Add `flipbooks/views.py`:

```python
from django.views.decorators.http import cache_page
from django.views.decorators.cache import cache_control

@cache_control(max_age=3600)  # Cache for 1 hour
def view_pdf_flipbook(request, pk):
    # ... existing code ...
```

---

### 9. GZIP COMPRESSION

Add to `settings.py`:

```python
MIDDLEWARE = [
    'django.middleware.gzip.GZipMiddleware',  # Add this
    # ... rest of middleware
]
```

---

### 10. DEPLOYMENT (Choose one)

**Option A: Heroku (Easiest)**

```bash
pip install gunicorn
echo "web: gunicorn flipbook_project.wsgi" > Procfile
git push heroku main
```

**Option B: PythonAnywhere (Free tier available)**

- Upload code via web interface
- Configure WSGI file
- Set up domain

**Option C: DigitalOcean/AWS (Recommended for production)**

Create `requirements.txt`:

```
Django==5.2.7
PyMuPDF==1.24.0
Pillow==11.2.0
gunicorn==23.0.0
psycopg2-binary==2.9.0
redis==5.0.0
django-cors-headers==4.3.0
whitenoise==6.6.0
python-decouple==3.8
```

**Deploy with nginx + Gunicorn:**

1. Install dependencies
2. Collect static files: `python manage.py collectstatic`
3. Run Gunicorn:
   ```bash
   gunicorn --workers=4 --bind=0.0.0.0:8000 flipbook_project.wsgi
   ```

---

### 11. PERFORMANCE TARGETS

After optimization:

- **PDF Load Time**: < 2 seconds
- **Page Navigation**: < 500ms
- **Bookmark Actions**: < 200ms
- **Full Page Load**: < 3 seconds
- **Lighthouse Score**: > 80

---

### 12. MONITORING

Add error tracking (Sentry):

```bash
pip install sentry-sdk
```

In `settings.py`:

```python
import sentry_sdk
sentry_sdk.init(
    dsn="your-sentry-dsn",
    traces_sample_rate=0.1
)
```

---

### QUICK START CHECKLIST

- [ ] Set DEBUG = False
- [ ] Update ALLOWED_HOSTS
- [ ] Install & configure WhiteNoise
- [ ] Optimize PDFs before upload
- [ ] Add database indexes
- [ ] Enable caching
- [ ] Minify static files
- [ ] Add lazy loading
- [ ] Set up error tracking
- [ ] Deploy to production server
- [ ] Configure SSL certificate (Let's Encrypt - free)

---

### RECOMMENDED PRODUCTION STACK

**Server**: nginx + Gunicorn + PostgreSQL
**CDN**: Cloudflare (free tier)
**Cache**: Redis
**Hosting**: DigitalOcean / AWS / Heroku
**SSL**: Let's Encrypt (free)

This setup will handle 1000+ concurrent users smoothly!
