# Deployment & Production Setup Guide

## Step 1: Install Production Dependencies

```bash
pip install gunicorn whitenoise redis django-cors-headers
```

## Step 2: Update Requirements

```bash
pip freeze > requirements.txt
```

## Step 3: Create Gunicorn Configuration (`gunicorn_config.py`)

```python
import multiprocessing

bind = "0.0.0.0:8000"
workers = multiprocessing.cpu_count() * 2 + 1
worker_class = "sync"
worker_connections = 1000
timeout = 30
keepalive = 2
max_requests = 1000
max_requests_jitter = 50
preload_app = True
```

## Step 4: Create Nginx Configuration (`nginx.conf`)

```nginx
upstream django_app {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name yourdomain.com;
    client_max_body_size 100M;

    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;
    client_max_body_size 100M;

    # SSL certificate paths (use Let's Encrypt)
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    # Performance settings
    gzip on;
    gzip_vary on;
    gzip_types text/plain text/css text/xml text/javascript
               application/x-javascript application/xml+rss
               application/javascript application/json;
    gzip_min_length 1000;
    gzip_disable "msie6";

    # Cache static files
    location /static/ {
        alias /path/to/project/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # Cache media files
    location /media/ {
        alias /path/to/project/media/;
        expires 7d;
    }

    # Django application
    location / {
        proxy_pass http://django_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
        proxy_buffering off;
        proxy_request_buffering off;
    }
}
```

## Step 5: Create Systemd Service (`/etc/systemd/system/flipbook.service`)

```ini
[Unit]
Description=Django Flipbook Application
After=network.target

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/path/to/project
Environment="PATH=/path/to/project/venv/bin"
ExecStart=/path/to/project/venv/bin/gunicorn \
    --config /path/to/project/gunicorn_config.py \
    flipbook_project.wsgi:application
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

## Step 6: Enable SSL with Let's Encrypt

```bash
# Install Certbot
sudo apt-get install certbot python3-certbot-nginx

# Get certificate
sudo certbot certonly --nginx -d yourdomain.com

# Auto-renewal
sudo systemctl enable certbot.timer
```

## Step 7: Deployment Commands

```bash
# 1. SSH into your server
ssh user@your_server_ip

# 2. Clone repository
git clone your-repo-url
cd flip\ page

# 3. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Collect static files
python manage.py collectstatic --noinput

# 6. Run migrations
python manage.py migrate

# 7. Create superuser (if needed)
python manage.py createsuperuser

# 8. Start Gunicorn service
sudo systemctl start flipbook
sudo systemctl enable flipbook

# 9. Reload Nginx
sudo systemctl restart nginx
```

## Step 8: Performance Monitoring

```bash
# Monitor Gunicorn
ps aux | grep gunicorn

# Check Nginx
sudo systemctl status nginx

# View logs
tail -f /var/log/syslog  # System logs
tail -f /path/to/project/logs/django.log  # Django logs
```

## DigitalOcean 1-Click Deploy Option

**Easiest way - Use App Platform:**

1. Connect GitHub repository
2. Select Python (Django)
3. Set build/run commands
4. Deploy automatically

## Performance Results Expected

After optimization:

- **Median Load Time**: 1-2 seconds
- **P95 Load Time**: < 5 seconds
- **Concurrent Users**: 500-1000+
- **Cost**: ~$5-10/month on DigitalOcean

## Monitoring Setup (Optional)

```bash
# Install PM2 for process management
npm install -g pm2

# Create ecosystem.config.js
pm2 start "gunicorn --workers=4 flipbook_project.wsgi" --name "flipbook"
pm2 save
pm2 startup
```

## Database Optimization for Production

Switch from SQLite to PostgreSQL:

```python
# In settings.py
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'flipbook_db',
        'USER': 'flipbook_user',
        'PASSWORD': 'secure_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## CDN Setup (Cloudflare - Free)

1. Create Cloudflare account
2. Add your domain
3. Update nameservers
4. Enable:
   - Page caching (Cache Everything)
   - Minify CSS/JS
   - Gzip compression (already enabled)
   - Browser cache 30 days

## Security Checklist

- ✅ DEBUG = False
- ✅ Update ALLOWED_HOSTS
- ✅ Use strong SECRET_KEY
- ✅ Enable SSL/HTTPS
- ✅ Set secure cookies
- ✅ Configure CORS properly
- ✅ Use security headers
- ✅ Regular database backups
- ✅ Monitor error logs
- ✅ Keep dependencies updated
