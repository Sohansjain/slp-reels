"""Render one tip from tips.json:  python render_tip.py <id> [out.mp4]"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slp.engine import render_tip

tips = {int(t["id"]): t for t in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tips.json")))}
tid = int(sys.argv[1]); tip = tips[tid]
out = sys.argv[2] if len(sys.argv) > 2 else f"reels/{tid:02d}_{tip['title'].lower().replace(' ', '_').replace('/', '').replace('+', 'plus').replace('-', 'minus')}.mp4"
render_tip(tip, out)
print(out)
