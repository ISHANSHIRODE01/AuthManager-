import logging
from googleapiclient.errors import HttpError

logger = logging.getLogger(__name__)

class SheetsService:
    def __init__(self, service):
        self.service = service

    def append_data(self, spreadsheet_id, range_name, values):
        """
        Appends data to the end of a table in a Google Sheet.
        
        Args:
            spreadsheet_id (str): The ID of the Google Sheet.
            range_name (str): The A1 notation of the table range (e.g., 'Sheet1!A1'). 
                              The API will search for existing data and append after the last row.
            values (list): A list of lists, where each inner list represents a row of data.
                           Example: [['123', 'John Doe', 'Subject']]

        Returns:
            dict: The API response containing 'updates' (e.g., updatedCells count), or None on failure.
        """
        if not values:
            logger.warning("No values provided to append_data.")
            return None

        try:
            body = {
                'values': values
            }
            # valueInputOption="USER_ENTERED" parses data (dates, numbers) as if typed by a user.
            # insertDataOption="INSERT_ROWS" (default) ensures we don't overwrite if the range is tight, though append usually handles this.
            result = self.service.spreadsheets().values().append(
                spreadsheetId=spreadsheet_id, 
                range=range_name,
                valueInputOption="USER_ENTERED",
                insertDataOption="INSERT_ROWS",
                body=body
            ).execute()
            
            updates = result.get('updates', {})
            logger.info(f"Successfully appended {updates.get('updatedRows')} rows to {range_name}.")
            return result
            
        except HttpError as error:
            logger.error(f"Failed to append data to Sheet [{spreadsheet_id}]: {error}")
            return None

    def read_data(self, spreadsheet_id, range_name):
        """
        Reads data from a range. Useful for idempotency checks (fetching IDs).
        """
        try:
            result = self.service.spreadsheets().values().get(
                spreadsheetId=spreadsheet_id, range=range_name
            ).execute()
            rows = result.get('values', [])
            return rows
        except HttpError as error:
            logger.error(f"An error occurred reading Sheets data: {error}")
            return []

    def clear_data(self, spreadsheet_id, range_name="Sheet1!A:Z"):
        """
        Clears all data in the specified range.
        """
        try:
            self.service.spreadsheets().values().clear(
                spreadsheetId=spreadsheet_id, 
                range=range_name
            ).execute()
            logger.info(f"Cleared data in range {range_name}.")
            return True
        except HttpError as error:
            logger.error(f"Failed to clear data: {error}")
            return False
