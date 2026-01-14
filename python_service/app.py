from flask import Flask, jsonify
from flask_cors import CORS
import logging

app = Flask(__name__)
CORS(app)
logging.basicConfig(level=logging.INFO)

@app.route('/')
def home():
    return jsonify({"message": "Python Service is running", "endpoints": ["/scan-emails"]})

@app.route('/scan-emails')
def scan_emails():
    """
    Triggers the idempotent sync process.
    """
    try:
        from src.main import run_sync
        result = run_sync()
        
        status_code = 200
        if result.get("status") == "error":
            status_code = 500
            
        return jsonify(result), status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5001, debug=True)
