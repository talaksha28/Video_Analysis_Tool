from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import os
import time

# Define the URL of your Flask app
base_url = "http://localhost:5000"

# Define the path to the video file (ensure this file exists)
video_file_path = os.path.abspath("./uploads/vid1.mp4")  # Update this path if necessary

# Browser configurations using Service objects
browsers = {
    "chrome": webdriver.Chrome(service=ChromeService(executable_path="./chromedriver.exe")),
    "edge": webdriver.Edge(service=EdgeService(executable_path="./msedgedriver.exe"))  # Ensure the path is correct
}

def test_upload_video(browser):
    try:
        # Launch the browser and open the app
        browser.get(base_url)

        # Locate the file input field using its name
        file_input = WebDriverWait(browser, 10).until(
            EC.presence_of_element_located((By.NAME, "video"))
        )

        # Upload the video file
        file_input.send_keys(video_file_path)

        # Wait for the submit button to become clickable
        submit_button = WebDriverWait(browser, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//input[@type='submit']"))
        )
        submit_button.click()

        # Wait for the result page to load and the result to be displayed
        time.sleep(5)

        # Verify that the file hash and other metadata are displayed
        # Use a different approach to get the text of the required elements
        file_hash_element = WebDriverWait(browser, 10).until(
            EC.presence_of_element_located((By.XPATH, "//p[strong[contains(text(), 'File Hash (MD5):')]]"))
        )
        file_hash = file_hash_element.text.split(': ')[1]  # Extract the value after the colon

        print(f"Test passed on {browser.name}: File Hash (MD5) result - {file_hash}")

        # Check for other metadata like file name
        file_name_element = WebDriverWait(browser, 10).until(
            EC.presence_of_element_located((By.XPATH, "//p[strong[contains(text(), 'File Name:')]]"))
        )
        file_name = file_name_element.text.split(': ')[1]  # Extract the value after the colon

        print(f"File Name: {file_name}")

    except Exception as e:
        print(f"Test failed on {browser.name}: {str(e)}")

    finally:
        # Close the browser
        browser.quit()

# Run the test on all browsers
for name, browser in browsers.items():
    print(f"Running test on {name}...")
    test_upload_video(browser)
