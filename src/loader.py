from pathlib import Path
from dataclasses import dataclass
import json
import pickle

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "menu_data"
CACHE_DIR = ROOT / ".cache"


@dataclass
class Option:
    id: int
    name: str
    group_id: int
    group_name: str
    price: float
    min: int | None = None
    max: int | None = None


@dataclass
class Group:
    id: int
    name: str
    type: str
    is_required: bool
    options: dict[int, Option]
    min: int | None = None
    max: int | None = None


@dataclass
class Dish:
    id: int
    name: str
    restaurant: str
    restaurant_id: int
    city: str
    description: str
    option_groups: dict[int, Group]


def _collect_groups(item: dict):
    option_groups = {}
    for group in item["options"]:
        option_values = {}
        for option in group["values"]:
            option_values[option["id"]] = Option(option["id"],
                                                 option["name"],
                                                 group["id"],
                                                 group["name"],
                                                 option["price_eur"],
                                                 option["min"],
                                                 option["max"])
        option_groups[group["id"]] = Group(group["id"],
                                           group["name"],
                                           group["type"],
                                           group["is_required"],
                                           option_values,
                                           group["min"],
                                           group["max"])
    return option_groups


CITY_FILES = {
    "tallinn": "tallinn.json",
    "vilnius": "vilnius.json",
    "riga": "riga.json"
}


def load_dishes(city: str = "all") -> dict[int, Dish]:
    if city == "all":
        paths = list(CITY_FILES.values())
    elif city in CITY_FILES:
        paths = [CITY_FILES[city]]
    else:
        raise ValueError(f"unknown city {city!r}; use one of "
                         f"{', '.join(CITY_FILES)} or 'all'")

    cache_path = CACHE_DIR / f"{city}_v2.pkl"
    fingerprint = tuple((DATA_DIR / p).stat().st_mtime_ns for p in paths)

    if cache_path.exists():
        cached_fingerprint, dishes = pickle.loads(cache_path.read_bytes())
        if cached_fingerprint == fingerprint:
            return dishes

    dishes = _load_dishes(paths)

    CACHE_DIR.mkdir(exist_ok=True)
    cache_path.write_bytes(pickle.dumps((fingerprint, dishes)))

    return dishes


def _load_dishes(paths: list[str]) -> dict[int, Dish]:
    dishes = {}

    for path in paths:
        data: dict = json.loads((DATA_DIR / path).read_text(encoding="utf-8"))

        for venue in data:
            for category in venue["categories"]:
                for item in category["items"]:
                    dishes[item["id"]] = Dish(
                        item["id"],
                        item["name"],
                        venue["name"],
                        venue["id"],
                        venue["city"],
                        item["description"] or "",
                        _collect_groups(item),
                    )

    return dishes


if __name__ == "__main__":
    dishes = load_dishes()
    for val in dishes.values():
        print(val.option_groups)
        break
