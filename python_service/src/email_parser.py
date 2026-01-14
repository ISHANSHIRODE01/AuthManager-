import base64
import logging
from email.utils import parsedate_to_datetime
import re

logger = logging.getLogger(__name__)

def parse_email_message(message_payload):
    """
    Parses a Gmail API message payload to extract key information.
    
    :param message_payload: Dictionary containing 'payload', 'id', 'snippet', etc.
                            Expected to be the full resource returned by users.messages.get.
    :return: Dictionary with keys: id, from, subject, date, body.
             Returns None if parsing fails critically.
    """
    try:
        msg_id = message_payload.get('id')
        payload = message_payload.get('payload', {})
        headers = payload.get('headers', [])

        # 1. Extract Headers
        def get_header(name):
            return next((h['value'] for h in headers if h['name'].lower() == name.lower()), 'Unknown')

        sender = get_header('From')
        subject = get_header('Subject')
        date_str = get_header('Date')

        # 2. Parse Date
        clean_date = _parse_date(date_str)

        # 3. Extract Body
        body = _extract_body(payload)

        return {
            "id": msg_id,
            "sender": sender,
            "subject": subject,
            "date": clean_date,
            "body": body
        }

    except Exception as e:
        logger.error(f"Error parsing message {message_payload.get('id', 'unknown')}: {e}")
        return None


def _parse_date(date_str):
    """
    Converts email date string to human-readable format YYYY-MM-DD HH:MM:SS.
    Fallbacks to original string if parsing fails.
    """
    try:
        if not date_str or date_str == 'Unknown':
            return 'Unknown Date'
        
        dt = parsedate_to_datetime(date_str)
        # Convert to local time or keep UTC? Let's stick to standard ISO-like format string.
        # Removing timezone info for cleaner Sheet output, or keep it if needed.
        # For simplicity/readability:
        return dt.strftime('%Y-%m-%d %H:%M:%S') 
    except Exception:
        return date_str


def _extract_body(payload):
    """
    Recursively searches for the best text body (plain > html).
    """
    body = ""
    
    # If the message has parts (multipart), iterate to find text/plain
    if 'parts' in payload:
        # Strategy: Look for text/plain first
        for part in payload['parts']:
            if part.get('mimeType') == 'text/plain':
                data = part.get('body', {}).get('data')
                if data:
                    return _decode_base64url(data)
        
        # If no text/plain found, try to find text/html and strip tags? 
        # Or look for nested parts (multipart/alternative)
        for part in payload['parts']:
            if part.get('mimeType') == 'multipart/alternative':
                return _extract_body(part) # Recurse
            
            # Fallback: if we only found HTML earlier and no plain text, 
            # we might want to decode that. For now, strict preference for plain.
            if part.get('mimeType') == 'text/html':
                data = part.get('body', {}).get('data')
                if data:
                    html_content = _decode_base64url(data)
                    return _strip_html_tags(html_content)

    else:
        # Not multipart, body is directly in payload
        data = payload.get('body', {}).get('data')
        if data:
            content = _decode_base64url(data)
            if payload.get('mimeType') == 'text/html':
                return _strip_html_tags(content)
            return content

    return "(No readable body found)"


def _decode_base64url(data):
    """
    Decodes Base64Url encoded strings used by Gmail API.
    """
    try:
        # Add padding if necessary
        missing_padding = len(data) % 4
        if missing_padding:
            data += '=' * (4 - missing_padding)
        return base64.urlsafe_b64decode(data).decode('utf-8')
    except Exception as e:
        logger.warning(f"Failed to decode base64 body: {e}")
        return "[Error decoding body]"


def _strip_html_tags(text):
    """
    Simple regex-based HTML tag stripper.
    """
    clean = re.compile('<.*?>')
    return re.sub(clean, '', text).strip()
