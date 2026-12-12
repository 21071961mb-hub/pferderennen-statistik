#!/usr/bin/env python3
"""
USA Scraper — Equibase via Apify
Holt nordamerikanische Pferderennen-Daten (USA + Kanada)
"""

import os
import sys
import requests
import pandas as pd
from datetime import datetime
import json

# Apify Configuration
APIFY_TOKEN = os.getenv("APIFY_TOKEN", "dein_token_hier")
ACTOR_ID = "jungle_synthesizer~equibase-us-horse-racing-scraper"

def scrape_equibase(race_date=None, track_codes=None, data_mode="both", max_items=100):
    """
    Scrape Equibase data via Apify
    
    Args:
        race_date: Date in YYYY-MM-DD format (default: today)
        track_codes: List of track codes (default: all tracks)
        data_mode: "entries", "results", or "both"
        max_items: Maximum number of races to scrape
    
    Returns:
        List of race records
    """
    if race_date is None:
        race_date = datetime.now().strftime("%Y-%m-%d")
    
    # Apify API endpoint
    url = f"https://api.apify.com/v2/acts/{ACTOR_ID}/runs"
    headers = {"Authorization": f"Bearer {APIFY_TOKEN}"}
    
    # Request payload
    payload = {
        "raceDate": race_date,
        "trackCodes": track_codes or [],
        "dataMode": data_mode,
        "maxItems": max_items
    }
    
    print(f"🚀 Starte Equibase Scraper für {race_date}...")
    print(f"   Tracks: {', '.join(track_codes) if track_codes else 'Alle'}")
    print(f"   Modus: {data_mode}")
    
    # Start the run
    response = requests.post(url, headers=headers, json=payload)
    
    if response.status_code != 201:
        print(f"❌ Fehler beim Starten: {response.text}")
        return []
    
    run_data = response.json()["data"]
    run_id = run_data["id"]
    print(f"✅ Run gestartet: {run_id}")
    
    # Wait for completion (max 5 minutes)
    import time
    max_wait = 300  # 5 minutes
    wait_interval = 10
    elapsed = 0
    
    while elapsed < max_wait:
        status_response = requests.get(
            f"https://api.apify.com/v2/acts/{ACTOR_ID}/runs/{run_id}",
            headers=headers
        )
        status = status_response.json()["data"]["status"]
        
        if status == "SUCCEEDED":
            print(f"✅ Scraper erfolgreich nach {elapsed} Sekunden")
            break
        elif status in ["FAILED", "ABORTED", "TIMED-OUT"]:
            print(f"❌ Scraper fehlgeschlagen: {status}")
            return []
        
        print(f"   Warte auf Ergebnis... ({elapsed}s)")
        time.sleep(wait_interval)
        elapsed += wait_interval
    else:
        print("❌ Timeout nach 5 Minuten")
        return []
    
    # Fetch results
    results_url = f"https://api.apify.com/v2/acts/{ACTOR_ID}/runs/{run_id}/dataset"
    results_response = requests.get(results_url, headers=headers)
    items = results_response.json().get("items", [])
    
    print(f"📊 {len(items)} Rennen erhalten")
    
    return items

def save_to_csv(races, output_file):
    """Save races to CSV file"""
    if not races:
        print("⚠️  Keine Daten zum Speichern")
        return
    
    # Flatten nested structures
    flattened = []
    for race in races:
        base = {
            "raceDate": race.get("raceDate"),
            "trackCode": race.get("trackCode"),
            "trackName": race.get("trackName"),
            "raceNumber": race.get("raceNumber"),
            "postTime": race.get("postTime"),
            "distance": race.get("distance"),
            "surface": race.get("surface"),
            "purse": race.get("purse"),
            "weather": race.get("weather"),
        }
        
        # Add entries
        entries = race.get("entries", [])
        for i, entry in enumerate(entries):
            row = base.copy()
            row["postPosition"] = entry.get("postPosition")
            row["horseName"] = entry.get("horseName")
            row["jockey"] = entry.get("jockey")
            row["trainer"] = entry.get("trainer")
            row["weight"] = entry.get("weight")
            row["morningLine"] = entry.get("morningLine")
            
            # Add results if available
            results = race.get("results", {})
            if results:
                finish_order = results.get("finishOrder", [])
                if i < len(finish_order):
                    row["finishPosition"] = finish_order[i]
                
                payouts = results.get("payouts", {})
                row["winPayout"] = payouts.get("win")
                row["placePayout"] = payouts.get("place")
                row["showPayout"] = payouts.get("show")
            
            flattened.append(row)
    
    # Save to CSV
    df = pd.DataFrame(flattened)
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    df.to_csv(output_file, index=False)
    
    print(f"💾 Gespeichert: {output_file} ({len(df)} Zeilen)")

def main():
    """Main entry point"""
    # Scrape today's races
    races = scrape_equibase(
        race_date=None,  # Today
        track_codes=None,  # All tracks
        data_mode="both",  # Entries + Results
        max_items=100  # Up to 100 races
    )
    
    if not races:
        print("❌ Keine Daten erhalten")
        sys.exit(1)
    
    # Save to CSV
    output_file = f"data/results/{datetime.now().strftime('%Y-%m')}-us.csv"
    save_to_csv(races, output_file)
    
    print("✅ USA Scraper abgeschlossen")

if __name__ == "__main__":
    main()
