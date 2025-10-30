import json
import base64
import argparse
import os
import configparser

def save_as_py(filename, data):
    """Save data as a Python dictionary."""
    try:
        with open(filename, 'w') as py_file:
            py_file.write(f"{data}\n")
        print(f"Data successfully saved to {filename}")
    except Exception as e:
        print(f"An error occurred while saving the file: {e}")

def save_as_js(filename, data):
    """Save data as a JavaScript object."""
    try:
        with open(filename, 'w') as js_file:
            js_file.write(f"{json.dumps(data, indent=4)};\n")
        print(f"Data successfully saved to {filename}")
    except Exception as e:
        print(f"An error occurred while saving the file: {e}")

def save_as_ini(filename, data):
    """Save data in INI format."""
    try:
        config = configparser.ConfigParser()
        for key, value in data.items():
            config[key] = {'value': str(value)}
        with open(filename, 'w') as ini_file:
            config.write(ini_file)
        print(f"Data successfully saved to {filename}")
    except Exception as e:
        print(f"An error occurred while saving the file: {e}")

def save_as_json(filename, data):
    """Save data as JSON, updating existing keys and appending new ones."""
    try:
        # Check if the file exists
        if os.path.exists(filename):
            # Read existing data
            with open(filename, 'r') as json_file:
                existing_data = json.load(json_file)
        else:
            existing_data = {}

        # Update existing data with new data
        existing_data.update(data)

        # Save the updated data back to the JSON file
        with open(filename, 'w') as json_file:
            json.dump(existing_data, json_file, indent=4)

        print(f"Data successfully saved to {filename}")
    except Exception as e:
        print(f"An error occurred while saving the file: {e}")

def main():
    # Set up argument parsing
    parser = argparse.ArgumentParser(description='Decode Base64 data and save to a file based on extension.')
    parser.add_argument('filename', type=str, help='The name of the file to save the data to')
    parser.add_argument('base64_data', type=str, help='The Base64 encoded data to decode and save')

    # Parse the arguments
    args = parser.parse_args()

    # Decode the Base64 data
    try:
        decoded_data = base64.b64decode(args.base64_data).decode('utf-8')
    except Exception as e:
        print(f"An error occurred while decoding Base64 data: {e}")
        return

    # Determine the file extension
    file_extension = os.path.splitext(args.filename)[1].lower()

    # Convert the decoded string to a JSON object
    try:
        json_data = json.loads(decoded_data)
    except json.JSONDecodeError:
        print("Invalid JSON data after decoding Base64.")
        return

    # Save based on file extension
    if file_extension == '.py':
        save_as_py(args.filename, json_data)
    elif file_extension == '.js':
        save_as_js(args.filename, json_data)
    elif file_extension == '.ini':
        save_as_ini(args.filename, json_data)
    elif file_extension == '.json':
        save_as_json(args.filename, json_data)
    else:
        print("Unsupported file extension. Please use .py, .js, .ini, or .json.")

if __name__ == '__main__':
    main()
