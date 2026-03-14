import json
import os
from pathlib import Path

def load_config():
    """Load database config from ~/.dbab-config/dbab.json"""
    config_path = Path.home() / '.dbab-config' / 'dbab.json'
    
    if not config_path.exists():
        raise FileNotFoundError(f"Config file not found at {config_path}")
    
    with open(config_path, 'r') as f:
        config = json.load(f)
    
    return config

# Load config at import time
CONFIG = load_config()
