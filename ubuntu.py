import os
import requests
import sys
from urllib.parse import urlparse

# Define the directory where images will be saved
OUTPUT_DIR = "Fetched_Images"

def download_image(url):
    """
    Downloads an image from a given URL and saves it to the Fetched_Images directory.
    Includes precautions for unknown sources and checks for duplicates.

    Args:
        url (str): The URL of the image to download.
    """
    try:
        # Step 1: Respectfully check the URL and connect to the web community.
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
            
        print(f"\n--- Processing URL: {url} ---")
        
        # Use a stream to handle large files efficiently
        response = requests.get(url, stream=True)
        
        # Raise an HTTPError for bad responses (4xx or 5xx)
        response.raise_for_status()

        # Step 2: Implement precautions by checking important HTTP headers.
        content_type = response.headers.get('Content-Type', '')
        # Check if the content is an image. This is a crucial security precaution.
        if not content_type.startswith('image/'):
            print(f"Warning: The URL does not point to an image. Content-Type is '{content_type}'. Skipping download.")
            return

        # Use ETag and Last-Modified headers to check for duplicates.
        # This is a powerful way to avoid re-downloading the same file.
        etag = response.headers.get('ETag')
        last_modified = response.headers.get('Last-Modified')
        print(f"Header check: Content-Type: {content_type}, ETag: {etag}, Last-Modified: {last_modified}")
        
        # Step 3: Prevent downloading duplicate images.
        # This check is a simple way to prevent re-downloading by name.
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        
        if not filename or '.' not in filename:
            filename = os.path.basename(url)
            # If the URL's path is empty, we can generate a unique filename
            # using a hash of the URL to prevent filename clashes.
            if not filename or '.' not in filename:
                 import hashlib
                 filename = f"image_{hashlib.md5(url.encode()).hexdigest()}.jpg"
                 print("No clear filename found in URL. Generating a unique one.")

        # Create the full path for the output file
        save_path = os.path.join(OUTPUT_DIR, filename)

        # Check if the file already exists locally before downloading
        if os.path.exists(save_path):
            print(f"File '{filename}' already exists locally. Skipping download to prevent duplication.")
            return
            
        # Ensure the directory exists, creating it if necessary
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        
        # Save the image in binary write mode ('wb')
        with open(save_path, 'wb') as file:
            for chunk in response.iter_content(chunk_size=8192):
                file.write(chunk)
                
        print(f"Success! Image saved to: {save_path}")
        
    except requests.exceptions.HTTPError as err_http:
        print(f"Respectfully handling an HTTP error (Status {err_http.response.status_code}): {err_http}")
    except requests.exceptions.ConnectionError as err_conn:
        print(f"A connection error occurred. Please check the URL and your network: {err_conn}")
    except requests.exceptions.Timeout as err_timeout:
        print(f"The request timed out. Please try again later: {err_timeout}")
    except requests.exceptions.RequestException as err:
        print(f"An unexpected error occurred: {err}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    print("Welcome to the Ubuntu Image Downloader. You can download multiple images.")
    user_input = input("Please enter the URLs of the images, separated by a comma: ")
    
    # Split the input string into a list of URLs and strip any whitespace
    urls = [url.strip() for url in user_input.split(',')]
    
    # Loop through each URL and download the image
    for url in urls:
        if url:  # Ensure the URL is not empty
            download_image(url)
        else:
            print("Empty URL provided. Skipping.")