# Paprika Recipe Downloader

A Python-based utility to periodically synchronize and back up your recipes from the Paprika Recipe Manager Cloud to a local SQLite database.

## Features
- **Incremental Sync**: Only downloads new or modified recipes by comparing hashes.
- **Rate Limiting**: Intelligent pauses between requests to avoid overloading the Paprika API.
- **Local Storage**: Stores recipes in a local SQLite database (`recipes.db`) with full JSON data.
- **Secure**: Uses a private folder for license data and environment variables for credentials.

## Prerequisites
- **Python 3.7+**
- **Paprika Account**: A valid Paprika Cloud account.
- **License Database**: You must have the `Paprika.sqlite` file from an official Paprika installation (Desktop or Mobile backup). This is required for API authentication (License Verification).

## Setup Instructions

### 1. Clone and Install
```bash
# Navigate to the project directory
cd paprika-downloader

# Create a virtual environment
python3 -m venv venv

# Activate and install dependencies
source venv/bin/activate  # On Windows use `venv\Scripts\activate`
pip install -r requirements.txt
```

### 2. Configuration
1. **License File**: Create a directory named `private/` and copy your `Paprika.sqlite` file into it.
   - **Windows**: `%APPDATA%\Paprika Recipe Manager 3\Paprika.sqlite`
   - **macOS**: `~/Library/Application Support/Paprika Recipe Manager 3/Paprika.sqlite`
2. **Environment Variables**: Edit the `.env` file in the root directory:
   ```env
   PAPRIKA_EMAIL=your_email@example.com
   PAPRIKA_PASSWORD=your_password
   PAPRIKA_LICENSE_DB=/home/jake/paprika-downloader/private/Paprika.sqlite
   DB_PATH=recipes.db
   ```

### 3. Running the Sync
Run the sync script manually to populate your database:
```bash
./venv/bin/python3 sync.py
```

## Database Structure
The recipes are stored in `recipes.db` with the following schema:
- `uid`: Unique identifier for the recipe.
- `name`: Name of the recipe.
- `hash`: Current version hash (used for sync).
- `data`: Full JSON payload of the recipe (ingredients, directions, etc.).
- `last_synced_at`: Timestamp of the last local update.

## Scheduling Periodic Updates
To keep your local database updated automatically, you can set up a cron job (Linux/macOS):
```bash
# Example: Run every Sunday at 3:00 AM
0 3 * * 0 cd /home/jake/paprika-downloader && ./venv/bin/python3 sync.py >> sync.log 2>&1
```

## Credits
This project utilizes the [kappari](https://github.com/johnwbyrd/kappari) library for Paprika API interaction.
