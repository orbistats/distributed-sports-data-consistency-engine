"""CLI: python -m consistency_engine --dir ./data <command>"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .antientropy import sync_all
from .audit import audit, timeline
from .orbistats.source import to_record
from .replica import Replica
from .server import make_server


def open_cluster(folder: str, count: int = 3) -> list[Replica]:
    path = Path(folder)
    path.mkdir(parents=True, exist_ok=True)
    return [Replica(f"r{i}", str(path / f"r{i}.db")) for i in range(1, count + 1)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="consistency_engine")
    parser.add_argument("--dir", default="data")
    sub = parser.add_subparsers(dest="command", required=True)
    load = sub.add_parser("load", help="load a synthetic sample into ONE replica")
    load.add_argument("file")
    load.add_argument("--replica", type=int, default=1, choices=(1, 2, 3))
    for name in ("audit", "repair", "requeue"):
        sub.add_parser(name)
    for name in ("get", "history"):
        sub.add_parser(name).add_argument("key", help='e.g. \'["SYN-1","Livescore"]\'')
    sub.add_parser("serve").add_argument("--port", type=int, default=8080)
    args = parser.parse_args(argv)
    cluster = open_cluster(args.dir)

    if args.command == "load":
        messages = json.loads(Path(args.file).read_text(encoding="utf-8"))["messages"]
        target = cluster[args.replica - 1]
        counts: dict[str, int] = {}
        for message in messages:
            try:
                outcome = target.apply(to_record(message)).value
            except (KeyError, TypeError, ValueError):
                outcome = "invalid"
            counts[outcome] = counts.get(outcome, 0) + 1
        print(json.dumps(counts))
    elif args.command == "audit":
        print(json.dumps(audit(cluster), indent=2))
    elif args.command == "repair":
        print(json.dumps(vars(sync_all(cluster))))
    elif args.command == "requeue":
        print(sum(r.requeue_dead() for r in cluster))
    elif args.command == "get":
        for replica in cluster:
            record = replica.get(args.key)
            print(replica.name, json.dumps(record.to_wire() if record else None))
    elif args.command == "history":
        for row in timeline(cluster, args.key):
            print(json.dumps(row))
    elif args.command == "serve":
        print(f"http://127.0.0.1:{args.port}/consistency")
        make_server(cluster, args.port).serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
