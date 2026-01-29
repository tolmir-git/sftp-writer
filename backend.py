from fastapi import FastAPI, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import paramiko
import json
import os
from dotenv import load_dotenv

# Load .env variables
load_dotenv()

app = FastAPI()

# ====== CONFIG ======
HOST = os.getenv("SFTP_HOST")
PORT = int(os.getenv("SFTP_PORT", 22))
USERNAME = os.getenv("SFTP_USER")
PASSWORD = os.getenv("SFTP_PASS")
REMOTE_FILE = "/home/server_1/web_data.json"
# =======================

# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", response_class=HTMLResponse)
def home():
    # Return the HTML page
    with open("static/index.html", "r", encoding="utf-8") as f:
        return f.read()


@app.post("/write")
def write_data(text: str = Form(...)):
    """
    Receives text from the form and writes it to SFTP.
    No API key exposed to the front-end.
    """
    if not text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    
    try:
        # Connect to SFTP
        transport = paramiko.Transport((HOST, PORT))
        transport.connect(username=USERNAME, password=PASSWORD)
        sftp = paramiko.SFTPClient.from_transport(transport)

        data = {"text": text}

        # Write data safely
        tmp_file = REMOTE_FILE + ".tmp"
        try:
            sftp.remove(REMOTE_FILE)
        except IOError:
            pass  # Ignore if temp file does not exist
        with sftp.open(tmp_file, "w") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        sftp.rename(tmp_file, REMOTE_FILE)

        # Close connections
        sftp.close()
        transport.close()

        return {"status": "ok"}

    except Exception as e:
        print("SFTPError:", str(e))
        raise HTTPException(status_code=500, detail=f"SFTP Error: {str(e)}")
