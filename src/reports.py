#!/usr/bin/env python3
"""
HTML-Bericht generieren
Erstellt die Pferderennen-Webseite im Stil der Fußball-Statistik
"""

import os
import json
from datetime import datetime

def generate_html_report():
    """Generiere HTML-Bericht"""
    print("📊 Generiere HTML-Bericht...")
    
    # Lade Statistiken
    jockeys_file = "data/stats/jockeys.json"
    horses_file = "data/stats/horses.json"
    
    jockeys = []
    horses = []
    
    if os.path.exists(jockeys_file):
        with open(jockeys_file, 'r', encoding='utf-8') as f:
            jockeys = json.load(f)
    
    if os.path.exists(horses_file):
        with open(horses_file, 'r', encoding='utf-8') as f:
            horses = json.load(f)
    
    # Erstelle HTML
    html = f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>🐎 Pferderennen Statistik</title>
<style>
  :root{{--a:#1565d8;--b:#f07d00;--bg:#eef2ee;--line:#dfe5df;--green:#0b6b3a;--green2:#0f8a4a;--night:#0b1f17;--lime:#c6f432;--muted:#677084}}
  *{{box-sizing:border-box}}
  body{{margin:0;font-family:"Segoe UI",system-ui,Arial,sans-serif;background:var(--bg);color:#1d2330;font-size:14px;line-height:1.6}}
  header{{background:linear-gradient(135deg,#0b1f17 0%,#0b3d24 55%,#0f6a3c 100%);padding:16px 22px;border-bottom:4px solid var(--lime)}}
  header h1{{margin:0;font-size:22px;font-weight:800;letter-spacing:.5px;text-transform:uppercase;color:#fff}}
  header p{{margin:4px 0 0;color:#b9d8c6;font-size:13px}}
  
  main{{max-width:1200px;margin:0 auto;padding:20px}}
  .card{{background:#fff;border:0;border-radius:14px;box-shadow:0 2px 10px rgba(11,31,23,.08);border-top:4px solid var(--green2);padding:16px 18px;margin-bottom:16px}}
  h2{{font-size:19px;font-weight:800;text-transform:uppercase;letter-spacing:.4px;color:var(--night);margin:0 0 10px}}
  
  table{{border-collapse:collapse;width:100%;font-size:13px;margin:10px 0}}
  th,td{{padding:8px;border-bottom:1px solid var(--line);text-align:left}}
  th{{background:#e7efe9;font-weight:600}}
  tr:hover td{{background:#eef7f1}}
  
  .footer{{text-align:center;color:var(--muted);font-size:12px;padding:20px 0;border-top:1px solid var(--line);margin-top:20px}}
</style>
</head>
<body>

<header>
  <h1>🐎 Pferderennen Statistik</h1>
  <p>Globale Pferderennen-Statistiken · Jockeys · Pferde · Trainer · Gagnant-Analysen</p>
</header>

<main>
  <div class="card">
    <h2>🏆 Jockey-Ranglisten</h2>
    <table>
      <tr><th>Rang</th><th>Name</th><th>Land</th><th>Siege</th><th>Starts</th><th>Siegquote</th></tr>
"""
    
    for i, jockey in enumerate(jockeys[:20], 1):
        html += f"""      <tr>
        <td>{i}</td>
        <td>{jockey['name']}</td>
        <td>{jockey['country']}</td>
        <td>{jockey['wins']}</td>
        <td>{jockey['starts']}</td>
        <td>{jockey['win_rate']}%</td>
      </tr>
"""
    
    html += """    </table>
  </div>
  
  <div class="card">
    <h2>🐴 Pferd-Archiv</h2>
    <p>Kommende Funktion: Pferd-Statistiken mit Formkurven und Rennhistorie</p>
  </div>
  
  <div class="card">
    <h2>🎯 Gagnant-Analysen</h2>
    <p>Kommende Funktion: Automatische Gagnant-Analysen nach Schema</p>
  </div>
  
  <div class="footer">
    Pferderennen Statistik · Stand: """ + datetime.now().strftime("%d.%m.%Y") + """<br>
    Datenquellen: Türkei (TJK), Deutschland (Deutscher Galopp), USA (Equibase)
  </div>
</main>

</body>
</html>"""
    
    # Speichere HTML
    os.makedirs("docs", exist_ok=True)
    with open("docs/index.html", 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"✅ HTML-Bericht generiert: docs/index.html")

def main():
    """Main entry point"""
    print("🐎 Starte Bericht-Generierung...")
    
    generate_html_report()
    
    print("✅ Bericht-Generierung abgeschlossen")

if __name__ == "__main__":
    main()
