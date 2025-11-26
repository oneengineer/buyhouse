import json
import os

def load_config(path="config/default_params.json"):
    """Load default parameters from a JSON file."""
    if not os.path.exists(path):
        return {}
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def format_currency(value):
    """Format value as currency string (e.g., ¥1,234,567)."""
    return f"¥{value:,.0f}"

def format_percentage(value):
    """Format value as percentage string (e.g., 4.41%)."""
    return f"{value*100:.2f}%"
