# config.py

# This file contains configuration settings for the application.

import os
from dotenv import load_dotenv

load_dotenv()

# Database path for storing the database file.
class Config:
    DB_PATH = os.getenv("DB_PATH", "dir_compliance.sqlite")
    DIR_TARGET_URL = os.getenv("DIR_TARGET_URL", "https://www.dir.ca.gov/databases/das/pwaddrstart.asp")