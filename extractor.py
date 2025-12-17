import os
import json
import base64
from pathlib import Path
from dotenv import load_dotenv
import google.generativeai as genai
from PIL import Image

# Load environment variables
load_dotenv()

# Configure Gemini API
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise ValueError("GOOGLE_API_KEY not found in environment variables. Create a .env file.")

genai.configure(api_key=GOOGLE_API_KEY)


def is_valid_product(product: dict) -> bool:
    """Validate iuf a detected item is a real product."""
    
    price = product.get("price")
    unit_price = product.get("unit_price")
    price_label = product.get("price_label")

    
    if isinstance(price, (int, float)):
        return True

    
    if isinstance(unit_price, str) and "$" in unit_price:
        return True

    
    if isinstance(price_label, str) and price_label.strip():
        return True

    return False



def extract_products_from_image(image_path: str) -> list[dict]:
    """
    Extract product information from a single leaflet image using Gemini Vision.
    
    Args:
        image_path: Path to the leaflet image file
        
    Returns:
        List of product dictionaries with structured data
    """
    
    image = Image.open(image_path)
    
    # Create the model 
    model = genai.GenerativeModel('gemini-2.5-flash-lite')
    
    
    prompt = """Analyze this supermarket leaflet image and extract ALL product information visible.

For EACH product, extract the following fields (use null if not visible):
- product_name: Full product name including brand and size/weight
- brand: Brand name only
- price: Main price as a number (e.g., 1.99)
- price_label: Price type label (e.g., "every day", "special", "on sale until...")
- unit_price: Price per unit if shown (e.g., "$2.21 per 100g")
- variants: List of variants/flavors if any (e.g., ["Chocolate", "Strawberry"])
- category: Product category (e.g., "snacks", "beverages", "produce", "meat")
- description: Any additional description or promotional text

Return the data as a JSON array. Example format:
[
  {
    "product_name": "Hillcrest Rice Cake Bars 5pk/90g",
    "brand": "Hillcrest",
    "price": 1.99,
    "price_label": "every day",
    "unit_price": "$2.21 per 100g",
    "variants": ["Chocolate", "Strawberry"],
    "category": "snacks",
    "description": null
  }
]

Extract ONLY products that have a visible price or unit price.
Do NOT include banners, value pack labels, or promotional-only elements without prices.
Return ONLY the JSON array, no other text."""

    # Generate response
    response = model.generate_content([prompt, image])
    
    # Parse the JSON response
    try:
        # Clean the response - remove markdown code blocks if present
        text = response.text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
        
        products = json.loads(text)
        return products
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON response: {e}")
        print(f"Raw response: {response.text}")
        return []


def extract_from_multiple_images(image_folder: str = "images") -> list[dict]:
    """
    Extract products from all images in a folder.
    
    Args:
        image_folder: Path to folder containing leaflet images
        
    Returns:
        Combined list of all products with unique IDs
    """
    all_products = []
    product_id = 1
    
    image_extensions = {'.jpg', '.jpeg', '.png', '.webp', '.gif', '.bmp'}
    image_path = Path(image_folder)
    
    if not image_path.exists():
        print(f"Image folder '{image_folder}' not found. Creating it...")
        image_path.mkdir(parents=True, exist_ok=True)
        return []
    
    image_files = [f for f in image_path.iterdir() 
                   if f.suffix.lower() in image_extensions]
    
    if not image_files:
        print(f"No images found in '{image_folder}'. Please add leaflet images.")
        return []
    
    for image_file in image_files:
        print(f"Processing: {image_file.name}...")
        try:
            products = extract_products_from_image(str(image_file))
            
            # Add ID and source image to each product
            for product in products:
                if not is_valid_product(product):
                    continue    
                product['id'] = product_id
                product['image_source'] = image_file.name
                all_products.append(product)
                product_id += 1
                
            print(f"  → Extracted {len(products)} products")
            
        except Exception as e:
            print(f"  → Error processing {image_file.name}: {e}")
    
    return all_products





def save_to_json(products: list[dict], output_file: str = "data.json"):
    """Save extracted products to a JSON file."""
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(products, f, indent=2, ensure_ascii=False)
    print(f"\nSaved {len(products)} products to {output_file}")


def main():
    """Main extraction pipeline."""
    
    # Extract from all images in the images folder
    products = extract_from_multiple_images("images")
    
    if products:
        # Save to JSON
        save_to_json(products, "data.json")
        
        # Print summary
        print("Extraction Complete!")
        print(f"Total products extracted: {len(products)}")
        print("\nSample product:")
        print(json.dumps(products[0], indent=2))
    else:
        print("\nNo products extracted. Make sure images are in the 'images' folder.")


if __name__ == "__main__":
    main()
