import argparse
import os
import sys
import requests
from urllib.parse import urlparse
import uuid
from tqdm import tqdm

def fetch_image(url: str, save_dir: str = "Fetched_Images"):
    """
    Fetches an image from a given URL and saves it to a specified directory.

    Args:
        url (str): The URL of the image to fetch.
        save_dir (str): The directory to save the image in.
    """
    try:
        # Validate URL format
        if not url.startswith(('http://', 'https://')):
            raise requests.exceptions.MissingSchema("Invalid URL. Please include 'http://' or 'https://'.")

        # Create the save directory if it doesn't exist
        os.makedirs(save_dir, exist_ok=True)

        # Send a GET request with a stream enabled to handle large files
        response = requests.get(url, stream=True, timeout=15)
        response.raise_for_status()

        # Extract filename and validate extension
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        if not filename:
            filename = f"image_{uuid.uuid4().hex}"
        file_ext = os.path.splitext(filename)[1].lower()

        if file_ext not in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.webp']:
            print(f"⚠️ Warning: File extension '{file_ext}' might not be a common image type.")
        
        filepath = os.path.join(save_dir, filename)
        
        # Get the total file size from the content-length header
        total_size = int(response.headers.get('content-length', 0))

        # Write the image to a file with a progress bar
        print(f"⬇️ Downloading image to {filepath}...")
        with open(filepath, "wb") as file, tqdm(
            desc=filename,
            total=total_size if total_size > 0 else None,
            unit='B',
            unit_scale=True,
            unit_divisor=1024,
        ) as bar:
            for data in response.iter_content(chunk_size=4096):
                file.write(data)
                bar.update(len(data))
        
        print(f"✅ Image saved successfully as: {filepath}")

    except requests.exceptions.MissingSchema as e:
        print(f"❌ {e}")
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed. Check your internet connection or the URL.")
    except requests.exceptions.Timeout:
        print("❌ The request timed out. The server took too long to respond.")
    except requests.exceptions.HTTPError as http_err:
        print(f"❌ HTTP error occurred: {http_err}")
    except Exception as e:
        print(f"❌ An unexpected error occurred: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="A script to fetch and save an image from a URL.")
    parser.add_argument("url", nargs="?", help="The URL of the image to download.")
    parser.add_argument("--dir", default="Fetched_Images", help="The directory to save the image. Defaults to 'Fetched_Images'.")

    args = parser.parse_args()

    if args.url:
        fetch_image(args.url, args.dir)
    else:
        # Fallback to interactive mode if no arguments are provided
        print("No URL provided as a command-line argument. Running in interactive mode.")
        url = input("Enter the image URL: ").strip()
        if url:
            fetch_image(url)
        