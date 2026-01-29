# SFTP Writer

A **web-based tool** that allows users to submit text via browser and store it securely on a remote **SFTP server**.  
Built with **FastAPI (Python)** for the backend and **HTML/JS** for the frontend.

---

## Overview

- Users type text in a browser and send it to the backend.
- Backend connects securely to a remote SFTP server and writes the text to a JSON file.
- Frontend provides real-time feedback: sending, success, or error.

---

## Features

### Frontend
- Simple text input and **Send** button.
- AJAX `POST` request via JavaScript.
- Displays status messages:
  - Sending...
  - Successfully sent
  - Error (e.g., empty text, server issue)

### Backend
- FastAPI serves HTML and static files (CSS/JS).
- `/write` endpoint receives text via **form data**.
- Connects to SFTP using credentials stored in `.env`.
- Writes `web_data.json` safely:
  - Removes old file if exists.
  - Writes to absolute path in writable directory.
- Error handling and server-side logging.

---

## Security

- **No API keys in frontend** — credentials remain on the server.
- Only server communicates with SFTP.
- Input validation ensures text is not empty.
- Uses absolute paths to prevent write errors.

---

## Improvements Made

| Issue | Improvement |
|-------|------------|
| Requests failing with 422 | Endpoint now accepts form data from the browser. |
| API key exposed in JS | Removed from frontend; handled server-side only. |
| SFTP rename caused `Failure` | Writes directly to final file, removing old file first. |
| Relative path errors | Switched to absolute, writable path on SFTP. |
| Generic error messages | Server logs detailed SFTP errors for debugging. |

---

## Deployment Instructions

1. **Install dependencies**:

```bash
pip install fastapi uvicorn paramiko python-dotenv
Create .env file in the project root:

SFTP_HOST=your.sftp.server.com
SFTP_PORT=22
SFTP_USER=username
SFTP_PASS=password
Run the server:

uvicorn backend:app --reload
Open in browser:

http://127.0.0.1:8000

