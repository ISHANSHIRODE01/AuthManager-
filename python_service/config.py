import os

# Scopes required for the application
# We use readonly for Gmail to be safe, and spreadsheets for Sheets.
# Modify as needed based on specific write requirements for Gmail.
SCOPES = [
    'https://www.googleapis.com/auth/gmail.modify',
    'https://www.googleapis.com/auth/spreadsheets'
]

# File paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CREDENTIALS_FILE = os.path.join(BASE_DIR, 'credentials', 'credentials.json')
TOKEN_FILE = os.path.join(BASE_DIR, 'credentials', 'token.json')

# Configuration
SPREADSHEET_ID = '12Brk-2xB1qFUa0nWCpL9IDnVeTNNyEdkvyn5AkkZlPw'
