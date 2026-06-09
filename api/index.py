import sys
import os

# Vercel runs from api/ — add project root to path so we can import app
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app

# Vercel serverless handler — exports the Flask app as a WSGI callable
# The variable MUST be named 'app' for Vercel to detect it
