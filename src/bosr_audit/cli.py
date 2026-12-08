"""Small, offline CLI. It does not fetch or run any model."""
import argparse
import json
from .contracts import audit_result, audit_timeline
from .io import read_raster


def main(argv=None):
    parser = argparse.ArgumentParser(prog="bosr-audit")
    commands = parser.add_subparsers(dest="command", required=True)
    image = commands.add_parser("images", help="Check an exported lossless result")
    for name in ("observed", "restored", "occupancy", "support"):
        image.add_argument("--" + name, required=True)
    trace = commands.add_parser("trace", help="Check declared temporal indices")
    trace.add_argument("--current", type=int, required=True)
    trace.add_argument("--evidence", type=int, nargs="+", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "trace":
            result = audit_timeline(args.current, args.evidence)
        else:
            result = audit_result(read_raster(args.observed), read_raster(args.restored),
                                  read_raster(args.occupancy, mask=True),
                                  read_raster(args.support, mask=True)).to_dict()
    except (ValueError, RuntimeError, OSError, KeyError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
