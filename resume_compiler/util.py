import json

def get_config_from_file(filename: str):
    with open(filename) as f:
        return json.load(f)

