# fetch_data.py
import requests
import json
import os

print("Fetching products from fakestoreapi...")

try:
    # Get all products
    resp_all = requests.get('https://fakestoreapi.com/products')
    resp_all.raise_for_status()  # Raise error if request failed
    all_products = resp_all.json()

    # Define the path to save the file
    # This will save it inside 'blueprints/static/data/products.json'
    # Make sure the 'blueprints/static/data' folders exist!

    # Let's assume you have a 'static' folder at the root
    # (If not, create one: 'mkdir static' and 'mkdir static/data')
    save_path = os.path.join('static', 'data', 'products.json')

    # Create directories if they don't exist
    os.makedirs(os.path.dirname(save_path), exist_ok=True)

    # Save all products to one file
    with open(save_path, 'w', encoding='utf-8') as f:
        json.dump(all_products, f, ensure_ascii=False, indent=2)

    print(f"Successfully saved {len(all_products)} products to {save_path}")

    # Also save each product individually for the detail page
    # This makes it easier to load just one
    product_dir = os.path.join('static', 'data', 'products')
    os.makedirs(product_dir, exist_ok=True)

    for product in all_products:
        product_path = os.path.join(product_dir, f"{product['id']}.json")
        with open(product_path, 'w', encoding='utf-8') as f:
            json.dump(product, f, ensure_ascii=False, indent=2)

    print(f"Successfully saved individual product files in {product_dir}")

except requests.RequestException as e:
    print(f"Error fetching data: {e}")