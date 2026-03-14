"""
Pytest configuration. Sets Django settings before any tests run.
"""
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
