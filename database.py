import sqlite3
import json
import os
from datetime import datetime

class RecipeDatabase:
    def __init__(self, db_path="recipes.db", schema_path="schema.sql"):
        self.db_path = db_path
        self.init_db(schema_path)

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_db(self, schema_path):
        with self.get_connection() as conn:
            with open(schema_path, 'r') as f:
                conn.executescript(f.read())

    def get_existing_hashes(self):
        """Returns a dictionary of {uid: hash} for all existing recipes."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT uid, hash FROM recipes")
            return {row[0]: row[1] for row in cursor.fetchall()}

    def upsert_recipe(self, recipe_data):
        """Insert or update a recipe."""
        # Extract core fields. Adjust keys based on actual Paprika API response
        uid = recipe_data.get('uid')
        name = recipe_data.get('name')
        created = recipe_data.get('created')
        recipe_hash = recipe_data.get('hash')
        photo = recipe_data.get('photo')
        rating = recipe_data.get('rating')
        
        # Serialize the full data for storage
        full_data_json = json.dumps(recipe_data)
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO recipes (uid, name, created, hash, photo, rating, data, last_synced_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(uid) DO UPDATE SET
                    name=excluded.name,
                    created=excluded.created,
                    hash=excluded.hash,
                    photo=excluded.photo,
                    rating=excluded.rating,
                    data=excluded.data,
                    last_synced_at=excluded.last_synced_at
            """, (uid, name, created, recipe_hash, photo, rating, full_data_json, datetime.now()))
