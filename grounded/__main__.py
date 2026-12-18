import argparse
from pathlib import Path
import sys
from .aggregate import check
from .render import render


def main():
    parser = argparse.ArgumentParser(prog="grounded")
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("check")
    command.add_argument("policy")
    command.add_argument("answer")
    command.add_argument("--json", action="store_true")
    commands.add_parser("eval")
    commands.add_parser("serve")
    args = parser.parse_args()
    try:
        if args.command == "eval":
            from .evaluate import report
            print(report())
            return 0
        if args.command == "serve":
            from .server import serve
            return serve()
        if args.policy == args.answer == "-":
            parser.error("only one input can use stdin")
        policy, answer = [sys.stdin.read() if x == "-" else Path(x).read_text(encoding="utf-8-sig")
                          for x in (args.policy, args.answer)]
        result = check(policy, answer)
        print(render(result, args.json, sys.stdout.isatty()))
        return int(result["unsafe"] or bool(result["counts"]["UNSUPPORTED"]))
    except (OSError, UnicodeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    sys.exit(main())
