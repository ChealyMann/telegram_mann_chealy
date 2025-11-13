import os
import logging
import json  # <-- Added
from flask import Blueprint, render_template, current_app, abort

product_bp = Blueprint('products', __name__)


# We no longer need:
# - requests
# - API_TIMEOUT
# - safe_json()


@product_bp.route('/product_detail/<int:id>')
def product_detail(id: int):
    """
    Loads a single product's data from its local JSON file.
    """
    # Path to the specific product file: static/data/products/1.json, etc.
    json_path = os.path.join(current_app.root_path, 'static', 'data', 'products', f"{id}.json")

    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            product_data = json.load(f)
        return render_template('frontend/pages/product/product_detail.html', product=product_data)

    except FileNotFoundError:
        # This is the correct error if static/data/products/99.json doesn't exist
        current_app.logger.warning(f"Product file not found for id: {id}")
        abort(404)  # 404 Not Found

    except Exception as e:
        # Catch other errors (e.g., file permissions, corrupt JSON)
        current_app.logger.error(f"Failed to load product {id} from JSON: {e}")
        abort(500)  # 500 Internal Server Error