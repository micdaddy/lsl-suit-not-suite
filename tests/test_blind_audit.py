import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORLD = ROOT / "game" / "topology" / "world.json"
BUNDLE = ROOT / "game" / "narrative" / "dialogue_bundle.json"

def test_topology_is_solvable():
    data = json.loads(WORLD.read_text(encoding="utf-8-sig"))
    visited, items, flags = {data["start_room"]}, set(), set()
    changed = True
    while changed:
        changed = False
        for r_id in list(visited):
            room = data["rooms"][r_id]
            locked = room.get("locked_exits", {})
            for direction, dest in room["exits"].items():
                req_flag = locked.get(direction)
                if (req_flag is None or req_flag in flags) and dest not in visited:
                    visited.add(dest)
                    changed = True
        for act in data["interactions"]:
            if act["room"] in visited and (act["requires"] is None or act["requires"] in items):
                if act["gives"] and act["gives"] not in items:
                    items.add(act["gives"]); changed = True
                if act["sets"] and act["sets"] not in flags:
                    flags.add(act["sets"]); changed = True
    assert data["win_flag"] in flags, f"FAIL: unreachable {data['win_flag']}"

def test_narrative_coverage_if_present():
    if not BUNDLE.exists():
        return
    world = json.loads(WORLD.read_text(encoding="utf-8-sig"))
    bundle = json.loads(BUNDLE.read_text(encoding="utf-8-sig"))
    for r_id, room in world["rooms"].items():
        assert r_id in bundle.get("rooms", {}), f"FAIL: missing room {r_id}"
        for hs in room["hotspots"]:
            assert hs in bundle.get("hotspots", {}), f"FAIL: missing hotspot {hs}"
        for npc in room["npcs"]:
            assert npc in bundle.get("npcs", {}), f"FAIL: missing npc {npc}"
