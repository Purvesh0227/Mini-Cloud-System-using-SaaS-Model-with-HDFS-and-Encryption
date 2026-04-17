from flask import Flask, request, send_file
import os
import json
from cryptography.fernet import Fernet

app = Flask(__name__)

# -------- CONFIG --------
BLOCK_SIZE = 1024
STORAGE_PATH = "storage/blocks/"
METADATA_FILE = "storage/metadata.json"
KEY_FILE = "storage/key.key"

# -------- CREATE FOLDERS --------
os.makedirs(STORAGE_PATH, exist_ok=True)

# -------- KEY MANAGEMENT --------
if os.path.exists(KEY_FILE):
    with open(KEY_FILE, "rb") as f:
        key = f.read()
else:
    key = Fernet.generate_key()
    with open(KEY_FILE, "wb") as f:
        f.write(key)

cipher = Fernet(key)

# -------- LOAD METADATA --------
if os.path.exists(METADATA_FILE):
    with open(METADATA_FILE, "r") as f:
        try:
            metadata = json.load(f)
        except:
            metadata = {}
else:
    metadata = {}

# -------- HOME --------
@app.route('/')
def home():
    return "Cloud Server Running"

# -------- UPLOAD API --------
@app.route('/upload', methods=['POST'])
def upload():
    file = request.files['file']
    filename = file.filename

    data = file.read()

    blocks = [data[i:i+BLOCK_SIZE] for i in range(0, len(data), BLOCK_SIZE)]

    block_names = []

    for i, block in enumerate(blocks):
        encrypted_block = cipher.encrypt(block)

        block_name = f"{filename}_block_{i}"
        block_path = os.path.join(STORAGE_PATH, block_name)

        with open(block_path, "wb") as f:
            f.write(encrypted_block)

        block_names.append(block_name)

    metadata[filename] = block_names

    with open(METADATA_FILE, "w") as f:
        json.dump(metadata, f)

    return {"message": "File uploaded successfully", "blocks": len(blocks)}

# -------- DOWNLOAD API --------
@app.route('/download/<filename>', methods=['GET'])
def download(filename):
    if filename not in metadata:
        return {"error": "File not found"}, 404

    block_names = metadata[filename]
    final_data = b''

    for block_name in block_names:
        block_path = os.path.join(STORAGE_PATH, block_name)

        with open(block_path, "rb") as f:
            encrypted_data = f.read()
            decrypted_data = cipher.decrypt(encrypted_data)
            final_data += decrypted_data

    output_file = "temp_" + filename

    with open(output_file, "wb") as f:
        f.write(final_data)

    return send_file(output_file, as_attachment=True)

# -------- RUN SERVER --------
if __name__ == '__main__':
    app.run(debug=True)