import os

import paramiko

# ====== CONFIG ======
HOST = os.getenv("SFTP_HOST")
PORT = int(os.getenv("SFTP_PORT", 22))
USERNAME = os.getenv("SFTP_USER")
PASSWORD = os.getenv("SFTP_PASS")
REMOTE_PATH = os.getenv("SFTP_REMOTE_PATH", "/upload/text.txt")
# ====================

# ask user for input
text = input("Enter the text you want to save: ")

# connect
transport = paramiko.Transport((HOST, PORT))
transport.connect(username=USERNAME, password=PASSWORD)

sftp = paramiko.SFTPClient.from_transport(transport)

# write file
with sftp.open(REMOTE_PATH, "w") as remote_file:
    remote_file.write(text)

# close connection
sftp.close()
transport.close()

print("✅ Text saved successfully on the SFTP server!")
