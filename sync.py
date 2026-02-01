import os
import time
import sys
import json
import gzip
import io
from dotenv import load_dotenv
from kappari.auth import Auth
from kappari.config import get_config
from database import RecipeDatabase

# Load environment variables
load_dotenv()

EMAIL = os.getenv("PAPRIKA_EMAIL")
PASSWORD = os.getenv("PAPRIKA_PASSWORD")
LICENSE_DB = os.getenv("PAPRIKA_LICENSE_DB", "Paprika.sqlite")
DB_PATH = os.getenv("DB_PATH", "recipes.db")

if not EMAIL or not PASSWORD:
    print("Error: PAPRIKA_EMAIL and PAPRIKA_PASSWORD must be set in .env")
    sys.exit(1)

if not os.path.exists(LICENSE_DB):
    print(f"Error: License database '{LICENSE_DB}' not found.")
    print("Please copy 'Paprika.sqlite' from your Paprika installation to this directory.")
    print("See README or kappari documentation for details.")
    sys.exit(1)

def get_recipes_list(auth, token):
    """Fetch the list of all recipes (summaries) from Paprika Cloud."""
    # Note: Using GET /api/v2/sync/recipes/ based on search results.
    # If this fails, it might need to be POST or a different endpoint.
    response = auth.client.make_authenticated_request("sync/recipes/", token, method="GET")
    
    if not response:
        raise Exception("Failed to get response from sync/recipes/")
    
    if response.status_code != 200:
        raise Exception(f"API Error {response.status_code}: {response.text}")

    # The response might be gzipped JSON
    try:
        data = response.json()
    except:
        # If automatic decoding failed, try manual gzip decompression if needed
        # (Requests usually handles this, but Paprika might send custom encoding headers)
        try:
            with gzip.GzipFile(fileobj=io.BytesIO(response.content)) as f:
                data = json.load(f)
        except:
             raise Exception(f"Failed to decode response: {response.text[:100]}...")
             
    # Structure check: usually 'result' contains the list or the list is direct
    if isinstance(data, dict) and 'result' in data:
        return data['result']
    return data

def get_full_recipe(auth, token, uid):
    """Fetch full recipe details."""
    response = auth.client.make_authenticated_request(f"sync/recipe/{uid}/", token, method="GET")
    
    if not response or response.status_code != 200:
        raise Exception(f"Failed to fetch recipe {uid}")
        
    try:
        data = response.json()
    except:
        try:
            with gzip.GzipFile(fileobj=io.BytesIO(response.content)) as f:
                data = json.load(f)
        except:
            raise Exception(f"Failed to decode recipe {uid}")

    if isinstance(data, dict) and 'result' in data:
        return data['result']
    return data

def main():
    # Configure kappari to use the provided license DB
    os.environ["KAPPARI_DB_FILE"] = LICENSE_DB
    
    # Initialize Kappari Auth
    print(f"Initializing Auth with license DB: {LICENSE_DB}")
    try:
        auth = Auth()
        auth.decrypt_license_data()
    except Exception as e:
        print(f"Failed to decrypt license data: {e}")
        sys.exit(1)

    print(f"Connecting to Paprika as {EMAIL}...")
    try:
        token = auth.authenticate(EMAIL, PASSWORD)
        if not token:
            raise Exception("Authentication returned no token")
        print("Login successful.")
    except Exception as e:
        print(f"Login failed: {e}")
        sys.exit(1)

    db = RecipeDatabase(db_path=DB_PATH)
    
    print("Fetching recipe list...")
    try:
        # Get the list of all recipes (summaries)
        recipes_summary = get_recipes_list(auth, token)
        print(f"Found {len(recipes_summary)} recipes in account.")
    except Exception as e:
        print(f"Failed to fetch recipe list: {e}")
        sys.exit(1)

    existing_hashes = db.get_existing_hashes()
    
    to_download = []
    
    for recipe in recipes_summary:
        uid = recipe.get('uid')
        r_hash = recipe.get('hash')
        
        # If recipe is not in DB or hash is different, download it
        if uid not in existing_hashes or existing_hashes[uid] != r_hash:
            to_download.append(recipe)
            
    print(f"Found {len(to_download)} new or updated recipes to download.")
    
    if not to_download:
        print("Database is up to date.")
        return

    # Process downloads
    for i, summary in enumerate(to_download):
        uid = summary.get('uid')
        # Summary usually doesn't have the name, so we'll fetch it
        
        print(f"[{i+1}/{len(to_download)}] Fetching full recipe: {uid}")
        
        try:
            # Fetch full recipe details
            full_recipe = get_full_recipe(auth, token, uid)
            name = full_recipe.get('name', 'Unknown')
            print(f"    Saved: {name}")
            
            # Save to database
            db.upsert_recipe(full_recipe)
            
            # Rate limiting - sleep 1 second between requests
            # Adjust this value if needed
            time.sleep(1) 
            
        except Exception as e:
            print(f"Error downloading {name}: {e}")
            # Continue to next recipe instead of crashing
            continue
            
    print("Sync complete.")

if __name__ == "__main__":
    main()