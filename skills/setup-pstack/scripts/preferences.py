"""Preview portable pstack preferences. Export only to a new JSON file on request."""
import argparse
import json
from pathlib import Path
import re


BUDGETS = ("inherit", "small", "medium", "large")
ROLES = ("feature-refactor", "bug-fix", "performance", "experiments", "judgment-prose",
         "arena", "cross-judge", "workers", "review")


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate key in preferences")
    return result


def check(config):
    if not isinstance(config, dict) or config.keys() != {"budget", "roles"}:
        raise ValueError("expected an object with budget and roles")
    if config["budget"] not in BUDGETS or not isinstance(config["roles"], dict):
        raise ValueError("invalid budget or roles")
    for role, model in config["roles"].items():
        if role not in ROLES or not isinstance(model, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,79}", model):
            raise ValueError("invalid role or model identifier (see --help)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--input", type=Path, help="start from an existing project preferences file")
    parser.add_argument("--output", type=Path, help="create a new JSON file without overwriting")
    parser.add_argument("--budget", choices=BUDGETS)
    parser.add_argument("--role", action="append", default=[], metavar="NAME=MODEL",
                        help="model hint or inherit-parent for " + ", ".join(ROLES))
    args = parser.parse_args()
    try:
        config = {"budget": "inherit", "roles": {}}
        if args.input:
            config = json.loads(args.input.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
            check(config)
        if args.budget:
            config["budget"] = args.budget
        seen = set()
        for item in args.role:
            role, sep, model = item.partition("=")
            if not sep or role in seen:
                raise ValueError("use NAME=MODEL only once per role")
            seen.add(role)
            config["roles"][role] = model
        check(config)
        result = json.dumps(config, sort_keys=True, indent=2) + "\n"
        if args.output:
            if args.output.suffix.lower() != ".json":
                raise ValueError("use a new .json file")
            with args.output.open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(result)
        print(result, end="")
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
