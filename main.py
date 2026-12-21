import argparse
from pathlib import Path

from checker import check
from examples import EXAMPLES


def show(reference, answer):
    for result in check(reference, answer):
        print(f"{result.verdict} | {result.claim}")
        if result.evidence:
            print(f"  Policy: {result.evidence}")
        print(f"  Reason: {result.reason}")


def main():
    parser = argparse.ArgumentParser(description="Check an answer against a policy.")
    parser.add_argument("--reference", type=Path, help="UTF-8 policy file")
    parser.add_argument("--answer", type=Path, help="UTF-8 answer file")
    args = parser.parse_args()
    if args.reference and args.answer:
        try:
            show(args.reference.read_text(encoding="utf-8"), args.answer.read_text(encoding="utf-8"))
        except (OSError, UnicodeError) as error:
            parser.error(str(error))
    elif args.reference or args.answer:
        parser.error("Supply both --reference and --answer.")
    else:
        ready = {name: pair for name, pair in EXAMPLES.items() if all(pair)}
        if not ready:
            print("Fill in examples.py or run python3 main.py --reference policy.txt --answer answer.txt")
        for name, pair in ready.items():
            print(name)
            show(*pair)


if __name__ == "__main__":
    main()
