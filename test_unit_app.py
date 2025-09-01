import unittest 
import HtmlTestRunner
import webbrowser
from app import calculate_file_hash, extract_basic_metadata, extract_detailed_metadata, is_valid_video_format

BASE_URL = "http://127.0.0.1:5000"  # Replace with your Flask app's actual URL

class TestVideoForensicFunctions(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        # Open the website before tests start
        webbrowser.open(BASE_URL)

    def setUp(self):
        self.test_file_path = './uploads/vid1.mp4'  # Ensure this file exists
        self.invalid_file_path = './uploads/invalid_file.txt'  # A non-video file for testing invalid formats

    def test_calculate_file_hash(self):
        expected_hash = 'b0eb297cc583038f2aaca6833eceec40'  # Expected hash for the test video
        actual_hash = calculate_file_hash(self.test_file_path)
        self.assertEqual(expected_hash, actual_hash, "Hash calculation is incorrect")
        self.assertIsInstance(actual_hash, str, "Hash should be a string")
        self.assertEqual(len(actual_hash), 32, "MD5 hash length should be 32 characters")

    def test_extract_basic_metadata(self):
        metadata, _ = extract_basic_metadata(self.test_file_path)
        self.assertIn('frame_count', metadata, "Frame count should be present")
        self.assertGreater(metadata['fps'], 0, "FPS should be greater than 0")
        self.assertGreater(metadata['width'], 0, "Width should be greater than 0")
        self.assertGreater(metadata['height'], 0, "Height should be greater than 0")

    def test_extract_detailed_metadata(self):
        metadata = extract_detailed_metadata(self.test_file_path)
        self.assertIn('video_format', metadata, "Video format should be present")
        frame_rate = float(metadata['frame_rate']) if metadata['frame_rate'] else 0.0
        self.assertGreater(frame_rate, 0, "Frame rate should be greater than 0")
        self.assertGreater(metadata['duration'], 0, "Duration should be greater than 0")

    def test_is_valid_video_format(self):
        valid_video = './uploads/video.mp4'
        invalid_video = self.invalid_file_path
        self.assertTrue(is_valid_video_format(valid_video), "MP4 is a valid video format")
        self.assertFalse(is_valid_video_format(invalid_video), "TXT is not a valid video format")

if __name__ == '__main__':
    unittest.main(testRunner=HtmlTestRunner.HTMLTestRunner(output='test_reports'))
