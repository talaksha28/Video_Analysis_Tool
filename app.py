from flask import Flask, render_template, request
import os
import cv2
from pymediainfo import MediaInfo
import hashlib
import time

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads/'

# Ensure the upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# File Integrity: Calculate file hash for integrity checks
def calculate_file_hash(video_path):
    hash_md5 = hashlib.md5()
    with open(video_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()

# Basic Metadata Extraction
def extract_basic_metadata(video_path):
    cap = cv2.VideoCapture(video_path)

    # Check if the video file is corrupt (cannot be opened)
    if not cap.isOpened():
        return None, {"error": "Could not open video file."}

    basic_metadata = {
        "frame_count": int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
        "fps": cap.get(cv2.CAP_PROP_FPS),
        "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
        "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
        "fourcc": int(cap.get(cv2.CAP_PROP_FOURCC)),
        "duration": cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
    }

    fourcc_code = basic_metadata["fourcc"]
    basic_metadata["codec"] = (
        chr((fourcc_code & 0xFF)) +
        chr((fourcc_code >> 8 & 0xFF)) +
        chr((fourcc_code >> 16 & 0xFF)) +
        chr((fourcc_code >> 24 & 0xFF))
    )

    cap.release()
    return basic_metadata, None

# Detailed Metadata Extraction
def extract_detailed_metadata(video_path):
    media_info = MediaInfo.parse(video_path)
    detailed_metadata = {}

    for track in media_info.tracks:
        if track.track_type == 'Video':
            detailed_metadata['video_format'] = track.format
            detailed_metadata['video_codec'] = track.codec
            detailed_metadata['video_bit_rate'] = track.bit_rate
            detailed_metadata['frame_rate'] = track.frame_rate
            detailed_metadata['width'] = track.width
            detailed_metadata['height'] = track.height
            detailed_metadata['duration'] = track.duration / 1000  # Convert to seconds
            detailed_metadata['color_space'] = track.color_space
            detailed_metadata['aspect_ratio'] = f"{track.width}:{track.height}"

        elif track.track_type == 'Audio':
            detailed_metadata['audio_format'] = track.format
            detailed_metadata['audio_codec'] = track.codec
            detailed_metadata['audio_bit_rate'] = track.bit_rate
            detailed_metadata['audio_channels'] = track.channel_s

    return detailed_metadata

# File Structure Validation: Ensure the file is a legitimate video format
def is_valid_video_format(video_path):
    valid_formats = ['mp4', 'avi', 'mkv', 'mov']
    file_extension = video_path.split('.')[-1].lower()
    return file_extension in valid_formats

# Suspicious Content Check (for demonstration, placeholder for actual scanning logic)
def check_for_malicious_content(video_path):
    # A placeholder function to simulate malware detection.
    if "suspicious" in video_path.lower():
        return True
    return False

@app.route('/')
def index():
    return render_template('upload.html')

@app.route('/upload', methods=['POST'])
def upload_video():
    if 'video' not in request.files:
        return "No file part", 400

    file = request.files['video']

    if file.filename == '':
        return "No selected file", 400

    video_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    file.save(video_path)

    # File Integrity Check
    file_hash = calculate_file_hash(video_path)

    # Validate Video Format
    if not is_valid_video_format(video_path):
        return "Invalid video format", 400

    # Basic Metadata Extraction - Check if the video file is playable
    basic_metadata, error = extract_basic_metadata(video_path)
    if error:
        return "Corrupt video file: cannot be opened or played", 400

    # Detailed Metadata Extraction
    detailed_metadata = extract_detailed_metadata(video_path)

    # Malicious Content Detection (for demonstration)
    malicious_flag = check_for_malicious_content(video_path)

    # Combine both metadata dictionaries with additional forensic data
    metadata = {
        "file_name": file.filename,
        "file_size": os.path.getsize(video_path),
        "upload_time": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()),
        "file_hash_md5": file_hash,
        "malicious_content": malicious_flag,
        **basic_metadata,
        **detailed_metadata
    }

    return render_template('result.html', metadata=metadata)

if __name__ == '__main__':
    app.run(debug=True)
