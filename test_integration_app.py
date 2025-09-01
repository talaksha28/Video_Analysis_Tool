import requests
import os
import pytest
from bs4 import BeautifulSoup
import webbrowser
import time

BASE_URL = "http://127.0.0.1:5000"

@pytest.fixture(scope="module", autouse=True)
def setup_uploads_dir():
    uploads_dir = './uploads'
    os.makedirs(uploads_dir, exist_ok=True)

@pytest.fixture(scope="module", autouse=True)
def open_website_in_edge():
    """Open the website in Edge at the start of tests."""
    edge_path = "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"  # Path to Edge executable
    webbrowser.register('edge', None, webbrowser.BackgroundBrowser(edge_path))
    webbrowser.get('edge').open(BASE_URL)
    
    # Optional delay to ensure the page loads
    time.sleep(2)  # Adjust based on your system speed

    print("Edge browser opened and navigated to the test page.")

def write_response(test_name, response):
    """Extract relevant data from HTML and write it to the response.txt file."""
    if response.status_code == 200:
        soup = BeautifulSoup(response.text, 'html.parser')
        file_name = soup.find('strong', text='file_name:').next_sibling.strip()
        file_hash_md5 = soup.find('strong', text='file_hash_md5:').next_sibling.strip()
        malicious_content = soup.find('strong', text='malicious_content:').next_sibling.strip()

        result = f"Response for {test_name}: {response.status_code}, " \
                 f"File Name: {file_name}, Hash MD5: {file_hash_md5}, " \
                 f"Malicious Content: {malicious_content}\n"
    else:
        result = f"Response for {test_name}: {response.status_code}, Content: {response.text}\n"
    return result

def test_upload_valid_video():
    """Test uploading a valid video file."""
    with open('./uploads/vid1.mp4', 'rb') as video_file:
        response = requests.post(f"{BASE_URL}/upload", files={'video': video_file})
        result = write_response("test_upload_valid_video", response)
        print(result)
        assert response.status_code == 200
        assert 'file_hash_md5' in response.text

def test_upload_invalid_video():
    """Test uploading an invalid video file."""
    with open('./uploads/invalid_file.txt', 'rb') as video_file:
        response = requests.post(f"{BASE_URL}/upload", files={'video': video_file})
        result = write_response("test_upload_invalid_video", response)
        print(result)
        assert response.status_code == 400

def test_upload_corrupt_video():
    """Test uploading a corrupt video file."""
    with open('./uploads/vid1 (1).mp4', 'rb') as video_file:  # Use an actual corrupt video
        response = requests.post(f"{BASE_URL}/upload", files={'video': video_file})
        assert response.status_code == 400  # This should fail if not correctly handled

def test_malicious_content_detection():
    """Test if the system can detect suspicious content."""
    with open('./uploads/vid2.mp4', 'rb') as video_file:
        response = requests.post(f"{BASE_URL}/upload", files={'video': video_file})
        result = write_response("test_malicious_content_detection", response)
        print(result)
        assert response.status_code == 200
        assert 'malicious_content' in response.text
