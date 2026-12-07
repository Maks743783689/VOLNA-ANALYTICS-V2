import json
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_FILE = ROOT_DIR / "daily_reviews.json"

BRANCHES = [
    ("Улица Муканова, 34", "Юго-Восток"),
    ("Микрорайон Степной-3, ст2/5", "Юго-Восток"),
    ("БЦ Office 33, пр. Строителей, 33", "Юго-Восток"),
    ("Проспект Шахтёров, 52а", "Юго-Восток"),
    ("Микрорайон Гульдер-1, ст3/1", "Юго-Восток"),
    ("Улица Ермекова, 50", "Центр"),
    ("Улица Гоголя, 64", "Центр"),
    ("Проспект Нуркена Абдирова, 19", "Центр"),
    ("Улица Ермекова, 37", "Центр"),
    ("Улица Ержанова, 41", "Центр"),
    ("Улица Ерубаева, 27", "Центр"),
    ("Улица Аманжолова, 45", "Центр"),
    ("Микрорайон Голубые пруды, 7/5", "Майкудук"),
    ("Улица Новогородская, 1", "Майкудук"),
    ("19-й микрорайон, 48/4", "Майкудук"),
    ("17-й микрорайон, 43", "Майкудук"),
    ("14-й микрорайон, 3/3", "Майкудук"),
    ("2+1, улица Металлистов, 36а", "Пришахтинск"),
    ("23-й микрорайон, 13", "Пришахтинск"),
    ("Улица Жекибаева, 144Б", "Сортировка"),
    ("9-й микрорайон, 1/5", "Темиртау"),
    ("Проспект Республики, 8", "Темиртау"),
]


def load_existing() -> list[dict]:
    if not OUTPUT_FILE.exists():
        return []
    try:
        data = json.loads(OUTPUT_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def fetch_2gis_reviews() -> list[dict]:
    """
    Сюда подключается логика получения свежих отзывов.
    Возвращает список словарей вида:
    {
        "id": "уникальный_ключ_отзыва",
        "branch": "Название или адрес точки",
        "rating": 5,
        "comment": "Текст отзыва",
        "source": "2ГИС",
        "created_at": "07.12.2026 09:00"
    }
    """
    return []


def main():
    existing = load_existing()
    seen_ids = {str(item.get("id")) for item in existing if item.get("id") is not None}

    fresh = fetch_2gis_reviews()
    added = []

    for item in fresh:
        item_id = str(item.get("id", "")).strip()
        if not item_id:
            raw_key = (
                f"{item.get('branch', '')}|"
                f"{item.get('comment', '')}|"
                f"{item.get('created_at', '')}"
            )
            item_id = str(abs(hash(raw_key)))
            item["id"] = item_id

        if item_id not in seen_ids:
            seen_ids.add(item_id)
            item.setdefault("source", "2ГИС")
            item.setdefault(
                "created_at",
                datetime.now(timezone.utc).strftime("%d.%m.%Y %H:%M"),
            )
            added.append(item)

    merged = added + existing
    OUTPUT_FILE.write_text(
        json.dumps(merged, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Sync finished. Added: {len(added)}, Total: {len(merged)}")


if __name__ == "__main__":
    main()
