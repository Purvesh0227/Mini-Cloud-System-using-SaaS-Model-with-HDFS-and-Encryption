import requests
import os

SERVER_URL = "http://localhost:5000"

# -------- UPLOAD FUNCTION --------
def upload_file(file_path):
    if not os.path.exists(file_path):
        print("File not found!")
        return

    with open(file_path, "rb") as f:
        files = {'file': f}
        response = requests.post(SERVER_URL + "/upload", files=files)

    print(response.json())

# -------- DOWNLOAD FUNCTION --------
def download_file(filename):
    url = SERVER_URL + f"/download/{filename}"

    response = requests.get(url)

    if response.status_code == 200:
        with open("downloaded_" + filename, "wb") as f:
            f.write(response.content)
        print("File downloaded successfully")
    else:
        print("Error:", response.text)

# -------- RUN --------
upload_file("test.txt")
download_file("test.txt")