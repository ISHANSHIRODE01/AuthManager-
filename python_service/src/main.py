import sys
import os

# Add parent directory to path to allow importing config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging
from src.auth import GoogleAuthManager
from src.gmail_service import GmailService
from src.sheets_service import SheetsService
from src.email_parser import parse_email_message
from src.state_manager import StateManager
from config import SPREADSHEET_ID

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

def run_sync():
    """
    Orchestrates the sync process.
    Returns: Dict with status summary.
    """
    logger.info("Starting Email-to-Sheets Sync Process...")

    # 1. Authenticate Services
    try:
        auth_manager = GoogleAuthManager()
        # authenticate() might launch a browser, which is tricky for a headless API, 
        # but since we assume 'Installed App Flow' configured locally, it works if token exists.
        if not auth_manager.authenticate():
            logger.critical("Authentication failed.")
            return {"status": "error", "message": "Authentication failed"}
            
        gmail_service = GmailService(auth_manager.get_service('gmail', 'v1'))
        sheets_service = SheetsService(auth_manager.get_service('sheets', 'v4'))
    except Exception as e:
        logger.critical(f"Critical error during initialization: {e}")
        return {"status": "error", "message": str(e)}

    # 2. Load State
    state_manager = StateManager()
    logger.info(f"Loaded state with {state_manager.get_processed_count()} processed IDs.")

    # 3. Fetch Unread Email IDs
    logger.info("Fetching unread messages from Inbox...")
    unread_ids = gmail_service.list_unread_ids(max_results=20)
    
    if not unread_ids:
        logger.info("No unread messages found.")
        return {"status": "success", "processed": 0, "message": "No unread messages"}

    # 4. Filter & Parse
    rows_to_append = []
    ids_to_ack = []
    new_ids_processed = []

    logger.info(f"Processing include {len(unread_ids)} unread messages...")

    for msg_details in gmail_service.fetch_messages(unread_ids):
        msg_id = msg_details['id']

        if state_manager.is_processed(msg_id):
            logger.info(f"Skipping duplicate ID {msg_id}")
            ids_to_ack.append(msg_id)
            continue
            
        # Optional: Add Label extraction here if needed (as per previous turn)
        # Using base logic for now
        row = [
            msg_details['id'],
            msg_details.get('date', ''),
            msg_details.get('sender', ''),
            msg_details.get('subject', ''),
            msg_details.get('snippet', '')
        ]
        
        rows_to_append.append(row)
        ids_to_ack.append(msg_id)
        new_ids_processed.append(msg_id)

    # 5. Write to Sheets
    if rows_to_append:
        if SPREADSHEET_ID == 'YOUR_SPREADSHEET_ID_HERE':
            return {"status": "error", "message": "SPREADSHEET_ID not configured"}

        # NEW: Clear previous data to start fresh
        logger.info("Clearing previous sheet data...")
        if not sheets_service.clear_data(SPREADSHEET_ID):
             logger.warning("Failed to clear sheet, but attempting to append anyway.")

        # NEW: Add headers since we cleared the sheet
        headers = ['Message ID', 'Date', 'Sender', 'Subject', 'Snippet']
        rows_to_append.insert(0, headers)

        logger.info(f"Appending {len(rows_to_append)} rows (including headers)...")
        result = sheets_service.append_data(SPREADSHEET_ID, "Sheet1!A1", rows_to_append)
        
        if result:
            for new_id in new_ids_processed:
                state_manager.mark_processed(new_id)
            state_manager.save_state()
        else:
            return {"status": "error", "message": "Failed to write to Sheets"}
    
    # 6. Ack (Mark Read)
    if ids_to_ack:
        try:
            gmail_service.service.users().messages().batchModify(
                userId='me',
                body={'ids': ids_to_ack, 'removeLabelIds': ['UNREAD']}
            ).execute()
        except Exception as e:
            logger.error(f"Failed to ack messages: {e}")
            # We don't fail the whole run if Ack fails, as state is saved.
            return {
                "status": "warning", 
                "message": "Synced but failed to Ack in Gmail", 
                "data": rows_to_append
            }

    return {
        "status": "success", 
        "processed": len(rows_to_append) - 1 if rows_to_append else 0, # Subtract header
        "acked": len(ids_to_ack),
        "data": rows_to_append
    }

def main():
    result = run_sync()
    print(result)
