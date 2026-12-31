"""Regenerate samples/synthetic_messages.json. Every value is invented."""
import json
from pathlib import Path


def message(n, event, kind, home, away, status="live"):
    stamp = f"01.01.2030, 12:{n:02d}:00"
    data = {"orbistatsId": event, "dataType": kind, "sport": "Football",
            "name": f"Synthetic Home {event} vs Synthetic Away {event}",
            "status": status, "live": status == "live", "lastUpdate": stamp,
            "score": {"totalHomeScore": home, "totalAwayScore": away}}
    return {"id": 9_000_000_000_000 + n, "createdAt": stamp, "data": data}


def build():
    rows = [message(1, "SYN-1", "Livescore", 0, 0),
            message(2, "SYN-2", "Livescore", 0, 0),
            message(3, "SYN-1", "Livescore", 1, 0),
            message(4, "SYN-3", "Livescore", 0, 0),
            message(5, "SYN-2", "Livescore", 0, 1),
            message(6, "SYN-1", "Livescore", 2, 0),
            message(7, "SYN-1", "Livescore", 1, 0),   # synthetic correction
            message(8, "SYN-3", "Livescore", 1, 1)]
    return {"_notice": "SYNTHETIC EDUCATIONAL DATA. Field names follow the "
                       "documented envelope; every value is invented.",
            "ok": True, "cursor": rows[-1]["id"], "messages": rows}


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "samples" / "synthetic_messages.json"
    out.write_text(json.dumps(build(), indent=2) + "\n", encoding="utf-8")
    print(out)
