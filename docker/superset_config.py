import os
from flask_appbuilder.security.manager import AUTH_DB

# Basic configuration
SECRET_KEY = os.environ.get('SUPERSET_SECRET_KEY', 'your-secret-key-here-change-in-production')

# Disable CSRF for development
WTF_CSRF_ENABLED = False

# Authentication - simplified for prototype
AUTH_TYPE = AUTH_DB
AUTH_ROLE_ADMIN = 'Admin'
AUTH_ROLE_PUBLIC = 'Public'
PUBLIC_ROLE_LIKE = 'Admin'

# Database
SQLALCHEMY_DATABASE_URI = 'sqlite:////app/superset_home/superset.db'

# Remove CORS configuration for now - we'll handle this differently
# ENABLE_CORS = True

# Basic feature flags
FEATURE_FLAGS = {
    'DASHBOARD_NATIVE_FILTERS': True,
}

# Allow embedding (important for our iframe usage)
HTTP_HEADERS = {
    'X-Frame-Options': 'ALLOWALL'
}

# Public role permissions (for prototype - no authentication)
FAB_ROLES = {
    "Public": [
        ["can_read", "Dashboard"],
        ["can_read", "Chart"],
        ["can_read", "Dataset"],
    ]
}