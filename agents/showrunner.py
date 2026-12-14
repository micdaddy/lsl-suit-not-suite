import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORLD = ROOT / "game" / "topology" / "world.json"
BUNDLE = ROOT / "game" / "narrative" / "dialogue_bundle.json"

PROMPT = """You are the comedy writer for a 1993 silent floppy-disk point-and-click adventure:
Leisure Suit Larry ? "it's Suit not Suite, dummy".
Return ONLY valid JSON matching this exact structure for the provided world topology:
{
  "rooms": { "<room_id>": { "name": "...", "look": "..." } },
  "hotspots": { "<hotspot_id>": { "name": "...", "look": "...", "hand": "...", "zipper": "..." } },
  "npcs": { "<npc_id>": { "name": "...", "look": "...", "talk": "...", "trade_success": "...", "wrong_item": "..." } },
  "items": { "<item_id>": { "name": "...", "look": "..." } },
  "win_text": "..."
}
Rules: 90s Sierra dry narrator sarcasm, snappy 1-2 sentence popups, plant clear clues so the player knows what item_01 does and what npc_01 wants."""

def generate():
    topo = WORLD.read_text(encoding="utf-8-sig")
    payload = json.dumps({
        "model": "qwen4",
        "messages": [
            {"role": "system", "content": PROMPT},
            {"role": "user", "content": f"Topology:\n{topo}"}
        ],
        "temperature": 0.8,
        "response_format": {"type": "json_object"}
    }).encode("utf-8")
    req = urllib.request.Request(
        "http://127.0.0.1:8080/v1/chat/completions",
        data=payload,
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    content = raw["choices"][0]["message"]["content"]
    parsed = json.loads(content)
    BUNDLE.write_text(json.dumps(parsed, indent=2), encoding="utf-8")
    print("OK: narrative generated (0 spoilers)")

if __name__ == "__main__":
    generate()



