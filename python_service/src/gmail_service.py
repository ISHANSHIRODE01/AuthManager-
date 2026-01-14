import logging
from googleapiclient.errors import HttpError

logger = logging.getLogger(__name__)

class GmailService:
    def __init__(self, service):
        """
        Initialize the Gmail Service.
        :param service: Authenticated Gmail API service instance.
        """
        self.service = service

    def list_unread_ids(self, max_results=50):
        """
        Retrieves a list of message IDs for UNREAD emails in the INBOX.
        Handles pagination to ensure all matching IDs are retrieved up to max_results.
        
        :param max_results: Maximum number of IDs to fetch (safeguard).
        :return: List of message IDs (strings).
        """
        query = "label:INBOX is:unread"
        message_ids = []
        page_token = None
        
        try:
            while len(message_ids) < max_results:
                # Calculate how many to fetch in this page
                fetch_limit = min(100, max_results - len(message_ids))
                
                results = self.service.users().messages().list(
                    userId='me',
                    q=query,
                    maxResults=fetch_limit,
                    pageToken=page_token
                ).execute()
                
                messages = results.get('messages', [])
                if not messages:
                    break
                    
                ids = [msg['id'] for msg in messages]
                message_ids.extend(ids)
                
                page_token = results.get('nextPageToken')
                if not page_token:
                    break
            
            logger.info(f"Found {len(message_ids)} unread messages.")
            return message_ids

        except HttpError as error:
            logger.error(f"An error occurred listing messages: {error}")
            return []

    def get_message_details(self, msg_id):
        """
        Fetches the full content of a specific message by its ID.
        Extracts Subject, Sender, Date, and Snippet.
        
        :param msg_id: The ID of the message to fetch.
        :return: Dictionary containing parsed email data, or None if failed.
        """
        try:
            # format='full' gets headers and body
            message = self.service.users().messages().get(
                userId='me', id=msg_id, format='full'
            ).execute()
            
            payload = message.get('payload', {})
            headers = payload.get('headers', [])
            
            # Helper to safely extract header value
            def get_header(name):
                return next((h['value'] for h in headers if h['name'].lower() == name.lower()), 'Unknown')

            return {
                "id": msg_id,
                "threadId": message.get('threadId'),
                "snippet": message.get('snippet'),
                "subject": get_header("Subject"),
                "sender": get_header("From"),
                "date": get_header("Date"),
                # We can extract body here if needed later, usually in parts
            }
        except HttpError as error:
            logger.error(f"An error occurred fetching message details for {msg_id}: {error}")
            return None

    def fetch_messages(self, message_ids):
        """
        Generator that yields message details for a list of IDs.
        Allows processing messages one by one to save memory.
        
        :param message_ids: List of message ID strings.
        :yield: Dictionary of message details.
        """
        for msg_id in message_ids:
            details = self.get_message_details(msg_id)
            if details:
                yield details
