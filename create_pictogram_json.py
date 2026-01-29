import requests
import json
import os

def generate_pictogram_json(limit=100, resolution="500"):
    api_url = "https://api.arasaac.org/v1/pictograms/all/en"
    output_dir = "./output"
    output_file = os.path.join(output_dir, "pictograms.json")
    
    # Create the output directory if it doesn't exist
    if not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
        print(f"Created directory: {output_dir}")

    # Word type mapping
    type_labels = {
        1: "Proper Noun",
        2: "Noun",
        3: "Verb",
        4: "Adjective",
        5: "Expressions", 
        6: "Functional", 
    }
    
    print(f"Fetching pictogram metadata from ARASAAC API...")
    
    try:
        response = requests.get(api_url)
        response.raise_for_status()
        data = response.json()
        
        pictograms_subset = data[:limit]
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
            
            # Add to list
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

        # Save to JSON (This creates/overwrites the file)
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(formatted_data, f, ensure_ascii=False, indent=4)
            
        print(f"Success! {len(formatted_data)} enriched entries saved to {output_file}.")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    generate_pictogram_json()