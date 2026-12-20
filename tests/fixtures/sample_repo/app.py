import os
API_KEY = os.getenv("STRIPE_API_KEY")
DB_URL = os.environ["DATABASE_URL"]
DEBUG = os.getenv("DEBUG_MODE", "false")
