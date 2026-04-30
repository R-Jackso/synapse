"""
Build a College Scorecard name -> id dictionary (with disambiguation).

Output format:
- Prints ONLY the inside of a Python dict literal (key/value pairs).
- You can copy/paste the printed output BETWEEN { and } and it will work.

Disambiguation rule:
- If multiple schools share the same school.name, keys become: "Name (ST)".

Edge case handling:
- If the same (Name, ST) still collides (rare but possible), it becomes: "Name (ST, CITY)".
- If that *still* collides, it becomes: "Name (ST, CITY, ID)".
"""

import time
import requests
from collections import defaultdict
import sys
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.environ.get("SCORECARD_API_KEY")
BASE_URL = "https://api.data.gov/ed/collegescorecard/v1/schools"

PER_PAGE = 100  # keep it reasonable
SLEEP_SECONDS = 0.1  # be polite to the API

def fetch_all_schools():
    page = 0
    rows = []

    while True:
        params = {
            "api_key": API_KEY,
            "fields": "id,school.name,school.state,school.city",
            "per_page": PER_PAGE,
            "page": page,
        }

        r = requests.get(BASE_URL, params=params, timeout=30)
        r.raise_for_status()
        data = r.json()

        results = data.get("results", [])
        if not results:
            break

        rows.extend(results)
        page += 1
        time.sleep(SLEEP_SECONDS)

    return rows

def build_name_to_id(rows):
    # Group all entries by raw school.name
    grouped = defaultdict(list)
    for row in rows:
        name = row.get("school.name")
        sid = row.get("id")
        state = row.get("school.state") or ""
        city = row.get("school.city") or ""
        if name and sid:
            grouped[name].append((state, city, sid))

    name_to_id = {}
    for name, entries in grouped.items():
        # If unique name, keep it clean
        if len(entries) == 1:
            (state, city, sid) = entries[0]
            key = name
            name_to_id[key] = sid
            continue

        # If duplicates, append (ST)
        for (state, city, sid) in entries:
            key = f"{name} ({state})".rstrip()
            if key not in name_to_id:
                name_to_id[key] = sid
            else:
                # Collision on (Name, ST) -> add city
                key2 = f"{name} ({state}, {city})".rstrip()
                if key2 not in name_to_id:
                    name_to_id[key2] = sid
                else:
                    # Still colliding -> add ID
                    key3 = f"{name} ({state}, {city}, {sid})".rstrip()
                    name_to_id[key3] = sid

    return name_to_id

def print_dict_inner(name_to_id):
    # Print only '"Key": value,' lines so you can paste between { }.
    for key in sorted(name_to_id.keys(), key=lambda s: s.casefold()):
        sid = name_to_id[key]
        escaped_key = key.replace("\\", "\\\\").replace('"', '\\"')
        print(f'"{escaped_key}": {sid},')

if __name__ == "__main__":
    if not API_KEY or API_KEY == "PUT_YOUR_API_KEY_HERE":
        raise ValueError("Set SCORECARD_API_KEY in your .env first.")

    rows = fetch_all_schools()
    name_to_id = build_name_to_id(rows)

    # This prints the dict interior only.
    with open("dict.txt", "w") as f:
        sys.stdout = f
        print_dict_inner(name_to_id)
        sys.stdout = sys.__stdout__
