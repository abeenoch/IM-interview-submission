
import os
import json
from flask import Flask, render_template, jsonify, request
from extractor import extract_from_multiple_images, save_to_json

app = Flask(__name__)

DATA_FILE = "data.json"


def load_products():
    """Load products from data.json file."""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return []
    return []


@app.route('/')
def index():
    """Serve the main frontend page."""
    return render_template('index.html')


@app.route('/api/products', methods=['GET'])
def get_products():
    """Return all extracted products."""
    products = load_products()
    return jsonify({
        'success': True,
        'count': len(products),
        'products': products
    })


@app.route('/api/extract', methods=['POST'])
def extract():
    """Trigger extraction from images in the images folder."""
    try:
        # Run extraction
        products = extract_from_multiple_images("images")
        
        if products:
            # Save to JSON
            save_to_json(products, DATA_FILE)
            return jsonify({
                'success': True,
                'message': f'Successfully extracted {len(products)} products',
                'count': len(products),
                'products': products
            })
        else:
            return jsonify({
                'success': False,
                'message': 'No products extracted. Make sure images are in the images folder.',
                'count': 0,
                'products': []
            })
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Extraction failed: {str(e)}',
            'count': 0,
            'products': []
        }), 500


@app.route('/api/product/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """Get a single product by ID."""
    products = load_products()
    product = next((p for p in products if p.get('id') == product_id), None)
    
    if product:
        return jsonify({
            'success': True,
            'product': product
        })
    else:
        return jsonify({
            'success': False,
            'message': f'Product with ID {product_id} not found'
        }), 404


if __name__ == '__main__':
    print("Product Data Extraction Web App")
    print("\nStarting server...")
    print("Open http://localhost:5000 in your browser")
    
    app.run(debug=True, port=5000)
