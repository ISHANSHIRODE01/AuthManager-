import json
import os
import logging

logger = logging.getLogger(__name__)

STATE_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'processed_state.json')

class StateManager:
    def __init__(self, filepath=STATE_FILE):
        self.filepath = filepath
        self.processed_ids = self._load_state()

    def _load_state(self):
        """
        Loads the set of processed IDs from disk.
        """
        if not os.path.exists(self.filepath):
            return set()
        
        try:
            with open(self.filepath, 'r') as f:
                data = json.load(f)
                return set(data.get('processed_ids', []))
        except (json.JSONDecodeError, IOError) as e:
            logger.error(f"Failed to load state file: {e}. Starting with empty state.")
            return set()

    def is_processed(self, msg_id):
        """
        Checks if an ID has already been processed.
        """
        return msg_id in self.processed_ids

    def mark_processed(self, msg_id):
        """
        Adds an ID to the in-memory set. 
        Does NOT immediately save to disk (call save_state for that).
        """
        self.processed_ids.add(msg_id)

    def save_state(self):
        """
        Persists the current set of IDs to disk atomically (write-then-rename).
        """
        try:
            # Prepare data
            data = {'processed_ids': list(self.processed_ids)}
            
            # Write to temp file first to prevent corruption on crash
            temp_path = self.filepath + '.tmp'
            with open(temp_path, 'w') as f:
                json.dump(data, f, indent=2)
            
            # Atomic rename
            if os.path.exists(self.filepath):
                os.remove(self.filepath)
            os.rename(temp_path, self.filepath)
            
            logger.info(f"State saved. Total processed count: {len(self.processed_ids)}")
        except IOError as e:
            logger.error(f"Failed to save state: {e}")

    def get_processed_count(self):
        return len(self.processed_ids)
