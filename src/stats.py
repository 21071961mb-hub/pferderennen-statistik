#!/usr/bin/env python3
"""
Statistiken berechnen
Liest CSV-Daten und berechnet Jockey-, Pferd- und Trainer-Statistiken
"""

import os
import pandas as pd
from datetime import datetime
import json

def calculate_jockey_stats():
    """Berechne Jockey-Statistiken aus allen verfügbaren Daten"""
    print("📊 Berechne Jockey-Statistiken...")
    
    jockey_stats = {}
    
    # Lade Türkei-Daten
    tr_jockeys_file = "data/jockeys/2026-12-tr.csv"
    if os.path.exists(tr_jockeys_file):
        df = pd.read_csv(tr_jockeys_file)
        for _, row in df.iterrows():
            name = row['name']
            if name not in jockey_stats:
                jockey_stats[name] = {
                    'name': name,
                    'country': 'Türkei',
                    'wins': 0,
                    'starts': 0,
                    'win_rate': 0
                }
            jockey_stats[name]['wins'] += row['wins']
            jockey_stats[name]['starts'] += row['starts']
    
    # Berechne Siegquoten
    for name, stats in jockey_stats.items():
        if stats['starts'] > 0:
            stats['win_rate'] = round((stats['wins'] / stats['starts']) * 100, 1)
    
    # Sortiere nach Siegquote
    sorted_stats = sorted(jockey_stats.values(), key=lambda x: x['win_rate'], reverse=True)
    
    print(f"✅ {len(sorted_stats)} Jockeys berechnet")
    return sorted_stats

def calculate_horse_stats():
    """Berechne Pferd-Statistiken"""
    print("📊 Berechne Pferd-Statistiken...")
    
    horse_stats = {}
    
    # Lade alle Ergebnisse
    for country in ['tr', 'de', 'us']:
        results_file = f"data/results/2026-12-{country}.csv"
        if os.path.exists(results_file):
            df = pd.read_csv(results_file)
            # Hier könntest du weitere Analysen hinzufügen
    
    print(f"✅ {len(horse_stats)} Pferde berechnet")
    return list(horse_stats.values())

def save_stats(stats, output_file):
    """Speichere Statistiken als JSON"""
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    
    print(f"💾 Gespeichert: {output_file}")

def main():
    """Main entry point"""
    print("🐎 Starte Statistiken...")
    
    # Jockey-Statistiken
    jockey_stats = calculate_jockey_stats()
    save_stats(jockey_stats, "data/stats/jockeys.json")
    
    # Pferd-Statistiken
    horse_stats = calculate_horse_stats()
    save_stats(horse_stats, "data/stats/horses.json")
    
    print("✅ Statistiken abgeschlossen")

if __name__ == "__main__":
    main()
