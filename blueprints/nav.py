import os
import logging
import json  # <-- Added
import requests  # <-- Still needed for contact form
from flask import Blueprint, render_template, redirect, url_for, current_app, request, abort

from form.contact import ContactForm

nav_bp = Blueprint('nav', __name__)

# This timeout is now only for the contact form's Telegram API
API_TIMEOUT = 5

# This helper function is only used by the contact form now
def safe_json(resp):
    if not resp or not resp.ok:
        if resp:
            current_app.logger.warning("Upstream returned %s for %s", resp.status_code, resp.url)
        return None
    content_type = resp.headers.get("Content-Type", "")
    if "application/json" not in content_type and not resp.text.strip():
        current_app.logger.info("Empty or non-JSON response from %s", resp.url)
        return None
    try:
        return resp.json()
    except (ValueError, requests.exceptions.JSONDecodeError) as e:
        current_app.logger.warning("JSON decode failed for %s: %s; body=%r", resp.url, e, resp.text[:300])
        return None

# --- New Helper Function ---
def load_local_products():
    """
    Loads the full product list from the local static JSON file.
    """
    # current_app.root_path is the absolute path to your project's root (where run.py is)
    json_path = os.path.join(current_app.root_path, 'static', 'data', 'products.json')
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        current_app.logger.error(f"Failed to load local products.json: {e}")
        return []  # Return empty list on failure


# --- Updated Routes ---

@nav_bp.route('/')
def home():
    all_products = load_local_products()
    # Pass the full list to the template (home.html handles slicing)
    return render_template('frontend/home.html', response=all_products)


@nav_bp.route('/cart')
def cart():
    return render_template('frontend/pages/cart.html')


@nav_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    # This route is unchanged as it uses 'requests' for a different API
    form = ContactForm()
    if form.validate_on_submit():
        name = form.name.data
        email = form.email.data
        subject = form.subject.data
        message = form.message.data

        token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not token:
            current_app.logger.error("Telegram token not set in environment (TELEGRAM_BOT_TOKEN).")
            return redirect(url_for('nav.home'))

        url = f"https://api.telegram.org/bot{token}/sendMessage"
        payload = {
            "chat_id": os.getenv("TELEGRAM_CHAT_ID", "1095872862"),
            "text": f"NAME : {name}\nEMAIL : {email}\nSUBJECT : {subject}\nMESSAGE : {message}\n",
        }
        headers = {"accept": "application/json", "content-type": "application/json"}

        try:
            resp = requests.post(url, json=payload, headers=headers, timeout=API_TIMEOUT)
            if not resp.ok:
                current_app.logger.warning("Telegram API returned %s: %s", resp.status_code, resp.text[:300])
        except requests.RequestException as e:
            current_app.logger.error("Failed to send Telegram message: %s", e)

        return redirect(url_for('nav.home'))

    return render_template('frontend/pages/contact.html', form=form)


@nav_bp.route('/shop')
def shop():
    all_products = load_local_products()
    return render_template('frontend/pages/shop.html', products=all_products)


@nav_bp.route('/about')
def about():
    return render_template('frontend/pages/about.html')