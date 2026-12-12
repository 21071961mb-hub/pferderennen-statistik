"""
Quoten-Scraper
Sammelt Startquoten, Endquoten und Quoten-Bewegungen
"""
import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime
import os


class OddsScraper:
    """
    Quoten-Scraper für Pferderennen
    
    Sammelt:
    - Startquoten (Opening Odds)
    - Endquoten (Final Odds)
    - Quoten-Bewegungen (Steamers, Drifters)
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def scrape_turkey_odds(self, date: str = None) -> pd.DataFrame:
        """Türkische Quoten scrapen"""
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        
        url = f"https://www.tjk.org/tr/AtYarisi/Quoten?date={date}"
        
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            odds_data = []
            
            # Parse odds table
            for row in soup.find_all('tr', class_='odds-row'):
                cells = row.find_all('td')
                if len(cells) >= 4:
                    odds_data.append({
                        'race_id': cells[0].text.strip(),
                        'horse_name': cells[1].text.strip(),
                        'opening_odds': float(cells[2].text.strip()),
                        'final_odds': float(cells[3].text.strip()),
                        'date': date
                    })
            
            return pd.DataFrame(odds_data)
        
        except Exception as e:
            print(f"Fehler beim Scrapen der türkischen Quoten: {e}")
            return pd.DataFrame()
    
    def scrape_germany_odds(self, date: str = None) -> pd.DataFrame:
        """Deutsche Quoten scrapen"""
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        
        url = f"https://www.deutscher-galopp.de/quoten?date={date}"
        
        try:
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            odds_data = []
            
            # Parse odds table
            for row in soup.find_all('tr', class_='quote-row'):
                cells = row.find_all('td')
                if len(cells) >= 4:
                    odds_data.append({
                        'race_id': cells[0].text.strip(),
                        'horse_name': cells[1].text.strip(),
                        'opening_odds': float(cells[2].text.strip()),
                        'final_odds': float(cells[3].text.strip()),
                        'date': date
                    })
            
            return pd.DataFrame(odds_data)
        
        except Exception as e:
            print(f"Fehler beim Scrapen der deutschen Quoten: {e}")
            return pd.DataFrame()
    
    def detect_odds_movement(self, odds_df: pd.DataFrame) -> pd.DataFrame:
        """Quoten-Bewegungen erkennen"""
        if odds_df.empty:
            return odds_df
        
        odds_df['movement'] = odds_df['final_odds'] - odds_df['opening_odds']
        odds_df['movement_type'] = odds_df['movement'].apply(
            lambda x: 'steamer' if x < -0.5 else ('drifter' if x > 0.5 else 'stable')
        )
        
        return odds_df
    
    def save_odds(self, odds_df: pd.DataFrame, country: str):
        """Quoten speichern"""
        if odds_df.empty:
            return
        
        os.makedirs('data/odds', exist_ok=True)
        
        date = datetime.now().strftime('%Y-%m-%d')
        filename = f"data/odds/{country}_odds_{date}.csv"
        odds_df.to_csv(filename, index=False)
        print(f"Quoten gespeichert: {filename}")


def main():
    """Hauptfunktion"""
    scraper = OddsScraper()
    
    # Türkische Quoten
    turkey_odds = scraper.scrape_turkey_odds()
    if not turkey_odds.empty:
        turkey_odds = scraper.detect_odds_movement(turkey_odds)
        scraper.save_odds(turkey_odds, 'tr')
    
    # Deutsche Quoten
    germany_odds = scraper.scrape_germany_odds()
    if not germany_odds.empty:
        germany_odds = scraper.detect_odds_movement(germany_odds)
        scraper.save_odds(germany_odds, 'de')


if __name__ == '__main__':
    main()
