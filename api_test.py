import requests
import json

def fetch_arasaac_data():
    api_url = "https://api.arasaac.org/v1/pictograms/all/en"
    output_file = "test_output.json"
    
    print(f"Connecting to {api_url}...")
    
    try:
        # Sending the GET request
        response = requests.get(api_url)
        
        # Raise an exception if the request was unsuccessful
        response.raise_for_status()
        
        # Parse the JSON data
        data = response.json()
        
        # Store the raw output in test_output.json
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
            
        print(f"Success! Data saved to {output_file}")
        print(f"Total pictograms fetched: {len(data)}")

    except requests.exceptions.RequestException as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    fetch_arasaac_data()