import requests
import json
import os

# --- Configuration ---
OUTPUT_DIR = "./output"
RAW_FILE = os.path.join(OUTPUT_DIR, "raw_data.json")
PROCESSED_FILE = os.path.join(OUTPUT_DIR, "pictograms.json")

def fetch_raw_pictograms():
    """Fetches raw data from the ARASAAC API and saves it to a file."""
    api_url = "https://api.arasaac.org/v1/pictograms/all/en"
    
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    print("Fetching raw metadata from ARASAAC API...")
    try:
        response = requests.get(api_url)
        response.raise_for_status()
        raw_data = response.json()
        
        with open(RAW_FILE, 'w', encoding='utf-8') as f:
            json.dump(raw_data, f, ensure_ascii=False, indent=4)
            
        print(f"Success! Raw data saved to {RAW_FILE}.")
    except Exception as e:
        print(f"An error occurred while fetching: {e}")

def process_raw_pictograms(limit=100, resolution="500"):
    """Reads raw data from disk, processes fields, and saves the formatted JSON."""
    
    if not os.path.exists(RAW_FILE):
        print(f"Error: {RAW_FILE} not found. Please run fetch_raw_pictograms() first.")
        return

    # Word type mapping
    type_labels = {
        1: "Proper Noun",
        2: "Noun",
        3: "Verb",
        4: "Adjective",
        5: "Expression", 
        6: "Functional", 
    }

    print(f"Processing raw data into {PROCESSED_FILE}...")
    
    try:
        with open(RAW_FILE, 'r', encoding='utf-8') as f:
            raw_data = json.load(f)
        
        # Take the subset to process
        pictograms_subset = raw_data[:limit]
        formatted_data = []

        for pic in pictograms_subset:
            pic_id = pic['_id']
            
            # Extract first keyword entry safely
            keyword_data = pic['keywords'][0] if pic.get('keywords') else {}
            keyword = keyword_data.get('keyword', 'unknown')
            
            # Word Type mapping
            type_id = keyword_data.get('type', 0)
            word_type = type_labels.get(type_id, "Unknown")
            
            # Meaning
            meaning = keyword_data.get('meaning', '')

            # Construct URL
            img_url = f"https://static.arasaac.org/pictograms/{pic_id}/{pic_id}_{resolution}.png"
            
            formatted_data.append({
                "id": pic_id,
                "english": keyword,
                "type": word_type,
                "meaning": meaning,
                "categories": pic.get('categories', []),
                "tags": pic.get('tags', []),      
                "synsets": pic.get('synsets', []), 
                "url": img_url
            })

        with open(PROCESSED_FILE, 'w', encoding='utf-8') as f:
            json.dump(formatted_data, f, ensure_ascii=False, indent=4)
            
        print(f"Success! {len(formatted_data)} entries processed and saved.")

    except Exception as e:
        print(f"An error occurred during processing: {e}")

def create_pictograms_from_cate(categories, output_filename="filtered_pictograms.json"):
    input_file = PROCESSED_FILE  # Use the processed file path
    output_path = os.path.join(OUTPUT_DIR, output_filename)
    
    # 1. Load the existing master JSON
    if not os.path.exists(input_file):
        print(f"Error: {input_file} not found. Run process_raw_pictograms() first.")
        return

    with open(input_file, 'r', encoding='utf-8') as f:
        master_data = json.load(f)

    # 2. Normalize input categories to lowercase for reliable matching
    search_set = set(c.lower().strip() for c in categories)

    filtered_data = []

    for item in master_data:
        # Get item categories and convert them all to lowercase
        item_categories = item.get('categories', [])
        item_cats_lower = set(c.lower().strip() for c in item_categories)
        
        # 3. Perform the Strict AND check: 
        # Does the item contain ALL the categories in our search set?
        if search_set.issubset(item_cats_lower):
            filtered_data.append(item)

    # 4. Save the filtered results
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(filtered_data, f, ensure_ascii=False, indent=4)

    print(f"Success! Found {len(filtered_data)} items matching all categories in {categories}.")
    print(f"Saved to {output_path}")

if __name__ == "__main__":
    # generate_pictogram_json()
    fetch_raw_pictograms()
    process_raw_pictograms(limit=100000, resolution="500")
    create_pictograms_from_cate(categories=["core vocabulary-communication"],  output_filename="core_comm_pics.json")