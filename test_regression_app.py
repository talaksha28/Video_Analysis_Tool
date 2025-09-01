import requests
import unittest
import webbrowser
import time
import os

BASE_URL = "http://127.0.0.1:5000"  # Flask application URL

class TestVideoForensicRegression(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Open the website in Edge before running tests."""
        edge_path = "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"  # Path to Edge executable
        webbrowser.register('edge', None, webbrowser.BackgroundBrowser(edge_path))
        webbrowser.get('edge').open(BASE_URL)
        
        # Optional delay to ensure the page loads
        time.sleep(2)
        print("Edge browser opened and navigated to the test page.")

    def test_upload_valid_video(self):
        """Test uploading a valid video file."""
        with open('./uploads/vid1.mp4', 'rb') as video_file:
            response = requests.post(f"{BASE_URL}/upload", files={'video': video_file})
            self.assertEqual(response.status_code, 200)
            self.assertIn('file_name', response.text)
            self.assertIn('file_hash_md5', response.text)

    def test_upload_invalid_file_format(self):
        """Test uploading an invalid file format."""
        with open('./uploads/invalid_file.txt', 'rb') as file:
            response = requests.post(f"{BASE_URL}/upload", files={'video': file})
            self.assertEqual(response.status_code, 400)
            self.assertIn('Invalid video format', response.text)

    def test_upload_corrupt_video(self):
        """Test uploading a corrupt video file."""
        with open('./uploads/vid1 (1).mp4', 'rb') as video_file:
            response = requests.post(f"{BASE_URL}/upload", files={'video': video_file})
            self.assertEqual(response.status_code, 400)  # Expecting a bad request for corrupt file

    def test_malicious_content_detection(self):
        """Test malicious content detection in video."""
        with open('./uploads/vid2.mp4', 'rb') as video_file:
            response = requests.post(f"{BASE_URL}/upload", files={'video': video_file})
            self.assertEqual(response.status_code, 200)
            # Check for the actual phrase in the HTML response
            self.assertIn('No Malicious Content Detected', response.text)

if __name__ == "__main__":
    unittest.main()
