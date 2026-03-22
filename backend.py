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


# ── helpers ──────────────────────────────────────────────────────────────────

def _get_sftp():
    """Open and return (transport, sftp) – caller must close both."""
    transport = paramiko.Transport((HOST, PORT))
    transport.connect(username=USERNAME, password=PASSWORD)
    sftp = paramiko.SFTPClient.from_transport(transport)
    return transport, sftp


def _read_store(sftp) -> dict:
    """Read the remote JSON file and return it as a dict. Returns {} if missing."""
    try:
        with sftp.open(REMOTE_FILE, "r") as f:
            return json.load(f)
    except IOError:
        return {}


def _write_store(sftp, data: dict):
    """Write *data* to the remote JSON file.
    Writes directly with 'wb' to avoid rename-over-existing failures,
    which most SFTP servers (including OpenSSH) reject with a bare 'Failure'.
    """
    with sftp.open(REMOTE_FILE, "wb") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8"))


# ── routes ────────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
def home():
    with open("static/index.html", "r", encoding="utf-8") as f:
        return f.read()


@app.get("/read")
def read_all():
    """Return the entire key-value store."""
    try:
        transport, sftp = _get_sftp()
        data = _read_store(sftp)
        sftp.close()
        transport.close()
        return {"status": "ok", "data": data}
    except Exception as e:
        print("SFTPError:", e)
        raise HTTPException(status_code=500, detail=f"SFTP Error: {str(e)}")


@app.post("/create")
def create_entry(key: str = Form(...), value: str = Form(...)):
    """Add a new key-value pair. Rejects duplicate keys."""
    key = key.strip()
    value = value.strip()
    if not key or not value:
        raise HTTPException(status_code=400, detail="Key and value cannot be empty")

    try:
        transport, sftp = _get_sftp()
        store = _read_store(sftp)

        if key in store:
            sftp.close()
            transport.close()
            raise HTTPException(status_code=409, detail=f"Key '{key}' already exists")

        store[key] = value
        _write_store(sftp, store)
        sftp.close()
        transport.close()
        return {"status": "ok", "key": key, "value": value}
    except HTTPException:
        raise
    except Exception as e:
        print("SFTPError:", e)
        raise HTTPException(status_code=500, detail=f"SFTP Error: {str(e)}")


@app.put("/update/{key}")
def update_entry(key: str, value: str = Form(...)):
    """Update the value for an existing key."""
    value = value.strip()
    if not value:
        raise HTTPException(status_code=400, detail="Value cannot be empty")

    try:
        transport, sftp = _get_sftp()
        store = _read_store(sftp)

        if key not in store:
            sftp.close()
            transport.close()
            raise HTTPException(status_code=404, detail=f"Key '{key}' not found")

        store[key] = value
        _write_store(sftp, store)
        sftp.close()
        transport.close()
        return {"status": "ok", "key": key, "value": value}
    except HTTPException:
        raise
    except Exception as e:
        print("SFTPError:", e)
        raise HTTPException(status_code=500, detail=f"SFTP Error: {str(e)}")


@app.delete("/delete/{key}")
def delete_entry(key: str):
    """Remove a key-value pair by key."""
    try:
        transport, sftp = _get_sftp()
        store = _read_store(sftp)

        if key not in store:
            sftp.close()
            transport.close()
            raise HTTPException(status_code=404, detail=f"Key '{key}' not found")

        del store[key]
        _write_store(sftp, store)
        sftp.close()
        transport.close()
        return {"status": "ok", "deleted": key}
    except HTTPException:
        raise
    except Exception as e:
        print("SFTPError:", e)
        raise HTTPException(status_code=500, detail=f"SFTP Error: {str(e)}")
