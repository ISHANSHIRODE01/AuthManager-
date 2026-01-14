import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import logging

try:
    from config import SCOPES, CREDENTIALS_FILE, TOKEN_FILE
except ImportError:
    # If run from inside src without path setup
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from config import SCOPES, CREDENTIALS_FILE, TOKEN_FILE

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GoogleAuthManager:
    """
    Singleton-like class to handle Google OAuth 2.0 authentication.
    Follows IDEMPOTENT principles: repurposes valid tokens, refreshes expired ones.
    """
    
    def __init__(self):
        self.creds = None

    def authenticate(self):
        """
        Authenticate the user and return valid credentials.
        On first run, opens browser for Installed App Flow.
        On subsequent runs, reuses saved token.json.
        """
        if os.path.exists(TOKEN_FILE):
            try:
                self.creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
            except Exception as e:
                logger.error(f"Error loading token file: {e}. Re-authenticating.")
                self.creds = None

        # If there are no (valid) credentials available, let the user log in.
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                try:
                    logger.info("Token expired, refreshing...")
                    self.creds.refresh(Request())
                except Exception as e:
                    logger.error(f"Error refreshing token: {e}")
                    self.creds = None
            
            if not self.creds:
                if not os.path.exists(CREDENTIALS_FILE):
                    raise FileNotFoundError(
                        f"credentials.json not found at {CREDENTIALS_FILE}. "
                        "Please download it from Google Cloud Console."
                    )
                
                logger.info("Starting Installed App Flow...")
                flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
                self.creds = flow.run_local_server(port=0)

            # Save the credentials for the next run
            with open(TOKEN_FILE, 'w') as token:
                token.write(self.creds.to_json())
                logger.info("Token saved to token.json")

        return self.creds

    def get_service(self, service_name, version):
        """
        Returns an authenticated service resource.
        """
        if not self.creds:
            self.authenticate()
        
        try:
            service = build(service_name, version, credentials=self.creds)
            return service
        except Exception as e:
            logger.error(f"Failed to build service {service_name}: {e}")
            raise
