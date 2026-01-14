# AuthManager

A robust full-stack application and automation suite for email management.

## Components

### 1. Python Service (`/python_service`)
An idempotent pipeline that syncs **Gmail unread messages** to **Google Sheets**.
- **Run**: `python main.py`
- **Features**: OAuth2 (No Service Account), Crash-safe state tracking, Deduplication.

### 2. Backend API (`/server`)
Node.js Express API.
- **Run**: `npm run dev`

### 3. Frontend (`/client`)
React (Vite) Application.
- **Run**: `npm run dev`

## Quick Start (Python Service)
1. Place `credentials.json` in `python_service/`.
2. Update `python_service/src/config.py` with your Sheet ID.
3. Run `python python_service/main.py`.
