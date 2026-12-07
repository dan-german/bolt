import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from extra.records import load_labels  # noqa: E402
from src.analyzer import RESPONSE_TOKENS, tokenize  # noqa: E402


def is_bare_acknowledgement(name: str) -> bool:  # based on rule 2
    tokens = tokenize(name)
    return bool(tokens) and set(tokens) <= RESPONSE_TOKENS

if __name__ == "__main__":
    groups = [
        group for group in load_labels()
        if any(is_bare_acknowledgement(option.name) for option in group.options)
    ]

    print(f"{'group title':44} {'items':>7} {'venues':>7}  options")
    print("-" * 90)
    for group in groups:
        options = ", ".join(option.name for option in group.options)
        print(
            f"{group.name[:44]:44} {group.unique_items:>7,}"
            f" {group.unique_restaurants:>7,}  {options}"
        )

    print(f"\n{len(groups)} group definition(s) with acknowledgement options")
