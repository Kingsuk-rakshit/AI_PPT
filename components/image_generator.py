import os
import requests
from dotenv import load_dotenv


# Load environment variables
load_dotenv()


# Get Pexels API key from environment
pexels_api_key = os.getenv("PEXELS_API_KEY")


def generate_image(prompt):
    if not pexels_api_key:
        print("Error: PEXELS_API_KEY not found in environment variables.")
        return None


    print(f"Searching Pexels for: '{prompt}'...")
    try:
        headers = {
            'Authorization': pexels_api_key,
            'User-Agent': 'PPTCreator/1.0'
        }
        params = {
            'query': prompt,
            'per_page': 1,
            'orientation': 'landscape',
            'size': 'large'
        }
        response = requests.get('https://api.pexels.com/v1/search', headers=headers, params=params, timeout=10)
       
        if response.status_code == 200:
            data = response.json()
            if data.get('photos'):
                image_url = data['photos'][0]['src']['landscape']
                print(f"Image found: {image_url}")
                return image_url
            else:
                print(f"No images found on Pexels for: '{prompt}'")
                return None
        else:
            print(f"Pexels API Error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"Error searching Pexels: {e}")
        return None
