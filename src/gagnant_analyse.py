"""
Gagnant-Analyse-Modul
Berechnet Pace-Szenario, Draw-Bias, Exclusions-Filter, Hidden-Form-Regel
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Tuple
from datetime import datetime


class GagnantAnalyse:
    """
    Gagnant-Methode für Pferderennen-Analysen
    
    Parameter:
    1. Pace-Szenario: Wer führt? Wer folgt?
    2. Draw-Bias: Startbahn-Vorteile
    3. Exclusions-Filter: Pferde mit schlechter Form ausschließen
    4. Hidden-Form-Regel: Pferde mit versteckter Form erkennen
    """
    
    def __init__(self, results_df: pd.DataFrame):
        self.results_df = results_df
    
    def calculate_pace_scenario(self, race_id: str) -> Dict:
        """Pace-Szenario berechnen"""
        race_data = self.results_df[self.results_df['race_id'] == race_id]
        
        if race_data.empty:
            return {'error': 'Keine Daten für dieses Rennen'}
        
        leaders = race_data[race_data['position'] == 1]['horse_name'].tolist()
        followers = race_data[race_data['position'] <= 3]['horse_name'].tolist()
        
        return {
            'leader': leaders[0] if leaders else None,
            'followers': followers,
            'pace_advantage': 'front_runner' if leaders else 'closer'
        }
    
    def calculate_draw_bias(self, track: str) -> Dict:
        """Draw-Bias (Startbahn-Vorteile) berechnen"""
        track_data = self.results_df[self.results_df['track'] == track]
        
        if track_data.empty:
            return {'error': 'Keine Daten für diese Rennbahn'}
        
        draw_stats = track_data.groupby('draw_position').agg({
            'position': lambda x: (x == 1).sum() / len(x) if len(x) > 0 else 0
        }).round(3)
        
        return {
            'track': track,
            'draw_stats': draw_stats.to_dict(),
            'advantage_draw': draw_stats.idxmax() if not draw_stats.empty else None
        }
    
    def apply_exclusions_filter(self, horses: List[str]) -> List[str]:
        """Exclusions-Filter anwenden"""
        filtered = []
        
        for horse in horses:
            horse_data = self.results_df[self.results_df['horse_name'] == horse]
            
            if horse_data.empty:
                filtered.append(horse)
                continue
            
            recent = horse_data.nlargest(3, 'race_date')
            top5_count = (recent['position'] <= 5).sum()
            
            if top5_count >= 1:
                filtered.append(horse)
        
        return filtered
    
    def detect_hidden_form(self, horse_name: str) -> Dict:
        """Hidden-Form-Regel anwenden"""
        horse_data = self.results_df[self.results_df['horse_name'] == horse_name]
        
        if horse_data.empty:
            return {'error': 'Keine Daten für dieses Pferd'}
        
        track_performance = horse_data.groupby('track')['position'].mean()
        jockey_performance = horse_data.groupby('jockey')['position'].mean()
        
        hidden_form = {
            'horse': horse_name,
            'best_track': track_performance.idxmin() if not track_performance.empty else None,
            'best_jockey': jockey_performance.idxmin() if not jockey_performance.empty else None,
            'hidden_advantage': track_performance.min() < 3 if not track_performance.empty else False
        }
        
        return hidden_form
    
    def analyze_race(self, race_id: str) -> Dict:
        """Vollständige Gagnant-Analyse für ein Rennen"""
        race_data = self.results_df[self.results_df['race_id'] == race_id]
        
        if race_data.empty:
            return {'error': 'Keine Daten für dieses Rennen'}
        
        horses = race_data['horse_name'].unique().tolist()
        
        pace = self.calculate_pace_scenario(race_id)
        draw_bias = self.calculate_draw_bias(race_data['track'].iloc[0])
        filtered_horses = self.apply_exclusions_filter(horses)
        
        hidden_forms = [self.detect_hidden_form(h) for h in filtered_horses]
        
        win_candidates = []
        for horse in filtered_horses:
            hidden = next((hf for hf in hidden_forms if hf['horse'] == horse), None)
            if hidden and hidden.get('hidden_advantage'):
                win_candidates.append(horse)
        
        return {
            'race_id': race_id,
            'pace_scenario': pace,
            'draw_bias': draw_bias,
            'excluded_horses': [h for h in horses if h not in filtered_horses],
            'filtered_horses': filtered_horses,
            'hidden_forms': hidden_forms,
            'win_candidates': win_candidates[:5],
            'value_places': filtered_horses[5:10] if len(filtered_horses) > 5 else []
        }


def main():
    """Hauptfunktion für Testing"""
    results_df = pd.DataFrame({
        'race_id': ['R1', 'R1', 'R1'],
        'horse_name': ['Pferd A', 'Pferd B', 'Pferd C'],
        'position': [1, 2, 3],
        'track': ['Veliefendi'],
        'draw_position': [1, 2, 3],
        'jockey': ['Jockey A', 'Jockey B', 'Jockey C'],
        'race_date': ['2026-12-01', '2026-12-01', '2026-12-01']
    })
    
    analyser = GagnantAnalyse(results_df)
    analysis = analyser.analyze_race('R1')
    
    print("Gagnant-Analyse:")
    print(f"Pace-Szenario: {analysis['pace_scenario']}")
    print(f"Draw-Bias: {analysis['draw_bias']}")
    print(f"Siegkandidaten: {analysis['win_candidates']}")
    print(f"Value-Plätze: {analysis['value_places']}")


if __name__ == '__main__':
    main()
