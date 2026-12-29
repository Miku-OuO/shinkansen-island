"""Which station the other scripts work on: PLACE=ng (名古屋) or tk (東京). What was measured or marked by hand for it is in <key>.json here."""
import os, json
PK = os.environ.get('PLACE', 'ng'); HERE = os.path.dirname(os.path.abspath(__file__)); E_ = json.load(open(f'{HERE}/{PK}.json')); TMP = f'/tmp/{PK}'; os.makedirs(TMP, exist_ok=True)
STATION = E_['station']; HALL = [tuple(h) for h in E_.get('halls', [])]
