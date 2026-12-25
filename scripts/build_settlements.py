#!/usr/bin/env python3
"""
Генерирует компактный справочник всех населённых пунктов Украины (data/ua-settlements.json)
на основе открытой базы GeoNames (UA.zip + alternatenames/UA.zip + admin2Codes.txt).

Запуск:
  python3 scripts/build_settlements.py [--geonames-dir /path/to/extracted/geonames]

Выходной формат (data/ua-settlements.json):
{
  "oblasts": ["ВІННИЦЬКА", ...],
  "raions": ["", "Коростенський р-н", ...],
  "items": [
    ["Назва", oblastIdx, raionIdx, lat, lng, pop],           // без alt
    ["Біла Церква", 9, 12, 49.796, 30.117, 208737, "Белая Церковь"]
  ]
}
"""

from __future__ import annotations

import argparse
import gzip
import io
import json
import math
import pathlib
import re
import urllib.request
import zipfile

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
OUT_PATH = ROOT_DIR / "data" / "ua-settlements.json"

GEONAMES_UA_URL = "https://download.geonames.org/export/dump/UA.zip"
GEONAMES_ALT_URL = "https://download.geonames.org/export/dump/alternatenames/UA.zip"
GEONAMES_ADMIN2_URL = "https://download.geonames.org/export/dump/admin2Codes.txt"

# Соответствие admin1 кода GeoNames официальным названиям областей в базе НСЗУ
ADMIN1_TO_OBLAST = {
    "01": "ЧЕРКАСЬКА",
    "02": "ЧЕРНІГІВСЬКА",
    "03": "ЧЕРНІВЕЦЬКА",
    "04": "ДНІПРОПЕТРОВСЬКА",
    "05": "ДОНЕЦЬКА",
    "06": "ІВАНО-ФРАНКІВСЬКА",
    "07": "ХАРКІВСЬКА",
    "08": "ХЕРСОНСЬКА",
    "09": "ХМЕЛЬНИЦЬКА",
    "10": "КІРОВОГРАДСЬКА",
    "11": "АВТОНОМНА РЕСПУБЛІКА КРИМ",
    "12": "М.КИЇВ",
    "13": "КИЇВСЬКА",
    "14": "ЛУГАНСЬКА",
    "15": "ЛЬВІВСЬКА",
    "16": "МИКОЛАЇВСЬКА",
    "17": "ОДЕСЬКА",
    "18": "ПОЛТАВСЬКА",
    "19": "РІВНЕНСЬКА",
    "20": "М.СЕВАСТОПОЛЬ",
    "21": "СУМСЬКА",
    "22": "ТЕРНОПІЛЬСЬКА",
    "23": "ВІННИЦЬКА",
    "24": "ВОЛИНСЬКА",
    "25": "ЗАКАРПАТСЬКА",
    "26": "ЗАПОРІЗЬКА",
    "27": "ЖИТОМИРСЬКА",
}

# Явные исправления названий районов (где в GeoNames старое «Міськрада» или опечатка)
RAION_OVERRIDES = {
    "UA.15.4602": "Дрогобицький р-н",
    "UA.15.4612": "Шептицький р-н",
    "UA.14.4406": "Луганський р-н",
    "UA.14.4412": "Сіверськодонецький р-н",
    "UA.07.6306": "Берестинський р-н",
    "UA.07.6308": "Куп’янський р-н",
    "UA.24.0702": "Володимирський р-н",
    "UA.24.0706": "Ковельський р-н",
    "UA.15.4610": "Стрийський р-н",
    "UA.15.4608": "Самбірський р-н",
    "UA.13.3202": "Білоцерківський р-н",
    "UA.02.7404": "Ніжинський р-н",
    "UA.02.7406": "Новгород-Сіверський р-н",
    "UA.21.5910": "Шосткинський р-н",
}

# Актуальные переименования городов (2022–2024) + старые названия для поиска
MODERN_RENAMES = {
    ("Червоноград", "ЛЬВІВСЬКА"): ("Шептицький", ["Червоноград"]),
    ("Первомайський", "ХАРКІВСЬКА"): ("Златопіль", ["Первомайський", "Первомайский"]),
    ("Красноград", "ХАРКІВСЬКА"): ("Берестин", ["Красноград"]),
    ("Южне", "ОДЕСЬКА"): ("Південне", ["Южне", "Южный"]),
    ("Ватутіне", "ЧЕРКАСЬКА"): ("Багачеве", ["Ватутіне", "Ватутино"]),
    ("Новоград-Волинський", "ЖИТОМИРСЬКА"): ("Звягель", ["Новоград-Волинський", "Новоград-Волынский"]),
    ("Новомосковськ", "ДНІПРОПЕТРОВСЬКА"): ("Самар", ["Новомосковськ", "Новомосковск"]),
    ("Южноукраїнськ", "МИКОЛАЇВСЬКА"): ("Південноукраїнськ", ["Южноукраїнськ", "Южноукраинск"]),
    ("Сєвєродонецьк", "ЛУГАНСЬКА"): ("Сіверськодонецьк", ["Сєвєродонецьк", "Северодонецк"]),
    ("Дружба", "СУМСЬКА"): ("Хутір-Михайлівський", ["Дружба"]),
    ("Першотравенськ", "ДНІПРОПЕТРОВСЬКА"): ("Шахтарське", ["Першотравенськ", "Першотравенск"]),
    ("Молодогвардійськ", "ЛУГАНСЬКА"): ("Отаманівка", ["Молодогвардійськ", "Молодогвардейск"]),
    ("Первомайськ", "ЛУГАНСЬКА"): ("Сокологірськ", ["Первомайськ", "Первомайск"]),
}

EXTRA_HISTORICAL_ALTS = {
    ("Звягель", "ЖИТОМИРСЬКА"): ["Новоград-Волинський", "Новоград-Волынский"],
    ("Самар", "ДНІПРОПЕТРОВСЬКА"): ["Новомосковськ", "Новомосковск"],
    ("Кропивницький", "КІРОВОГРАДСЬКА"): ["Кіровоград", "Кировоград"],
    ("Дніпро", "ДНІПРОПЕТРОВСЬКА"): ["Дніпропетровськ", "Днепропетровск"],
    ("Кам’янське", "ДНІПРОПЕТРОВСЬКА"): ["Дніпродзержинськ", "Днепродзержинск"],
    ("Кам'янське", "ДНІПРОПЕТРОВСЬКА"): ["Дніпродзержинськ", "Днепродзержинск"],
    ("Горішні Плавні", "ПОЛТАВСЬКА"): ["Комсомольськ", "Комсомольск"],
    ("Чорноморськ", "ОДЕСЬКА"): ["Іллічівськ", "Ильичевск"],
    ("Подільськ", "ОДЕСЬКА"): ["Котовськ", "Котовск"],
    ("Вараш", "РІВНЕНСЬКА"): ["Кузнецовськ", "Кузнецовск"],
    ("Бахмут", "ДОНЕЦЬКА"): ["Артемівськ", "Артемовск"],
    ("Покровськ", "ДОНЕЦЬКА"): ["Красноармійськ", "Красноармейск"],
    ("Торецьк", "ДОНЕЦЬКА"): ["Дзержинськ", "Дзержинск"],
    ("Лиман", "ДОНЕЦЬКА"): ["Красний Лиман", "Красный Лиман"],
    ("Олешки", "ХЕРСОНСЬКА"): ["Цюрупинськ", "Цюрупинск"],
    ("Володимир", "ВОЛИНСЬКА"): ["Володимир-Волинський", "Владимир-Волынский"],
    ("Шептицький", "ЛЬВІВСЬКА"): ["Червоноград"],
    ("Златопіль", "ХАРКІВСЬКА"): ["Первомайський", "Первомайский"],
    ("Берестин", "ХАРКІВСЬКА"): ["Красноград"],
    ("Південноукраїнськ", "МИКОЛАЇВСЬКА"): ["Южноукраїнськ", "Южноукраинск"],
}

EXCLUDED_FCODES = {"PPLQ", "PPLX", "PPLH", "PPLW"}


def has_cyrillic(s: str) -> bool:
    return any("\u0400" <= ch <= "\u04ff" for ch in s)


def looks_ukrainian(s: str) -> int:
    """Оценка «украинскости» кириллического названия для выбора лучшего варианта."""
    score = 0
    low = s.lower()
    if any(ch in low for ch in ("і", "ї", "є", "ґ", "'", "’")):
        score += 4
    if any(ch in low for ch in ("ы", "э", "ъ", "ё")):
        score -= 5
    if low.endswith(("ка", "ці", "ки", "ве", "не", "ськ", "цьк", "ів", "ин")):
        score += 1
    return score


def phonetic_key(s: str) -> str:
    """Повторяет phoneticKey() из frontend JS для дедупликации и фильтрации лишних alt-имён."""
    s = (s or "").lower()
    s = re.sub(r"[’ʼ`']", "", s)
    s = s.replace("ё", "е").replace("ґ", "г")
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"[иіїый]", "и", s)
    s = re.sub(r"[еєэ]", "е", s)
    s = re.sub(r"[ьъ]", "", s)
    return s


def clean_raion_name(raw: str) -> str:
    s = raw.strip()
    s = re.sub(r"\s+[Рр]айон$", " р-н", s)
    s = re.sub(r"ська\s+міська\s+рада$", "ський р-н", s, flags=re.IGNORECASE)
    s = re.sub(r"ська\s+міськрада$", "ський р-н", s, flags=re.IGNORECASE)
    if s == "Керченська":
        s = "Керченський р-н"
    return s


def download_bytes(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "e-recept-pharmacy-finder/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def load_sources(geonames_dir: pathlib.Path | None) -> tuple[str, str, str]:
    if geonames_dir and (geonames_dir / "UA.txt").exists():
        ua_txt = (geonames_dir / "UA.txt").read_text(encoding="utf-8")
        alt_txt = (geonames_dir / "alt" / "UA.txt").read_text(encoding="utf-8")
        adm2_txt = (geonames_dir / "admin2.txt").read_text(encoding="utf-8")
        return ua_txt, alt_txt, adm2_txt

    print("Загрузка GeoNames UA.zip...", flush=True)
    with zipfile.ZipFile(io.BytesIO(download_bytes(GEONAMES_UA_URL))) as zf:
        ua_txt = zf.read("UA.txt").decode("utf-8")
    print("Загрузка GeoNames alternatenames/UA.zip...", flush=True)
    with zipfile.ZipFile(io.BytesIO(download_bytes(GEONAMES_ALT_URL))) as zf:
        alt_txt = zf.read("UA.txt").decode("utf-8")
    print("Загрузка GeoNames admin2Codes.txt...", flush=True)
    adm2_txt = download_bytes(GEONAMES_ADMIN2_URL).decode("utf-8")
    return ua_txt, alt_txt, adm2_txt


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--geonames-dir", type=pathlib.Path, default=None)
    parser.add_argument("--out", type=pathlib.Path, default=OUT_PATH)
    args = parser.parse_args()

    ua_txt, alt_txt, adm2_txt = load_sources(args.geonames_dir)

    # 1. Индексируем uk и ru названия из alternateNames
    uk_pref: dict[str, str] = {}
    uk_any: dict[str, str] = {}
    ru_pref: dict[str, str] = {}
    ru_any: dict[str, str] = {}
    uk_all: dict[str, list[str]] = {}

    for line in alt_txt.splitlines():
        p = line.split("\t")
        if len(p) < 8:
            continue
        gid, lang, name, is_pref, is_short, is_colloq, is_hist = p[1], p[2], p[3].strip(), p[4], p[5], p[6], p[7]
        if not name or is_hist == "1":
            continue
        if lang == "uk" and has_cyrillic(name):
            if is_pref == "1" and gid not in uk_pref:
                uk_pref[gid] = name
            elif gid not in uk_any:
                uk_any[gid] = name
            uk_all.setdefault(gid, []).append(name)
        elif lang == "ru" and has_cyrillic(name):
            if is_pref == "1" and gid not in ru_pref:
                ru_pref[gid] = name
            elif gid not in ru_any:
                ru_any[gid] = name

    # 2. Собираем альтернативные названия для ADM2 из UA.txt
    adm2_ua_alts: dict[str, str] = {}
    for line in ua_txt.splitlines():
        p = line.split("\t")
        if len(p) >= 15 and p[7] == "ADM2":
            adm2_ua_alts[p[0]] = p[3]

    # 3. Карта admin2 -> украинское название района
    admin2_names: dict[str, str] = {}
    for line in adm2_txt.splitlines():
        p = line.split("\t")
        if len(p) < 4 or not p[0].startswith("UA."):
            continue
        code, ascii_name, gid = p[0], p[1], p[3]
        if code in RAION_OVERRIDES:
            admin2_names[code] = RAION_OVERRIDES[code]
            continue
        # Для районов г. Киева и Севастополя не нужно показывать район
        if code.startswith(("UA.12.", "UA.20.")):
            admin2_names[code] = ""
            continue
        uk = uk_pref.get(gid) or uk_any.get(gid)
        if not uk or not has_cyrillic(uk):
            cyr_cands = [x.strip() for x in adm2_ua_alts.get(gid, "").split(",") if has_cyrillic(x)]
            if cyr_cands:
                cyr_cands.sort(key=looks_ukrainian, reverse=True)
                uk = cyr_cands[0]
        if uk and has_cyrillic(uk):
            admin2_names[code] = clean_raion_name(uk)
        else:
            admin2_names[code] = ""

    # 4. Собираем все населённые пункты (feature_class == 'P')
    raw_entries: list[dict] = []
    for line in ua_txt.splitlines():
        p = line.split("\t")
        if len(p) < 15:
            continue
        gid, name, _asciiname, alts, lat_s, lng_s, fclass, fcode, _cc, _, a1, a2, _, _, pop_s = p[:15]
        if fclass != "P" or fcode in EXCLUDED_FCODES:
            continue
        oblast = ADMIN1_TO_OBLAST.get(a1)
        if not oblast:
            continue

        # Выбираем каноническое украинское название
        uk = uk_pref.get(gid) or uk_any.get(gid)
        has_uk_tag = bool(uk)
        if not uk:
            # Резерв — лучшее кириллическое из alternatenames
            cyr_cands = [x.strip() for x in alts.split(",") if has_cyrillic(x)]
            if not cyr_cands:
                continue
            cyr_cands.sort(key=looks_ukrainian, reverse=True)
            uk = cyr_cands[0]

        # Чистим мусор вроде "м. Київ" или лишние префиксы
        uk = re.sub(r"\s*\([^)]*\)\s*$", "", uk).strip()
        if not uk or len(uk) < 2:
            continue

        lat = round(float(lat_s), 3)
        lng = round(float(lng_s), 3)
        pop = int(pop_s or 0)
        raion = admin2_names.get(f"UA.{a1}.{a2}", "")

        extra_alts: list[str] = []
        # Применяем современные переименования
        if (uk, oblast) in MODERN_RENAMES:
            new_uk, old_names = MODERN_RENAMES[(uk, oblast)]
            uk = new_uk
            extra_alts.extend(old_names)
        if (uk, oblast) in EXTRA_HISTORICAL_ALTS:
            extra_alts.extend(EXTRA_HISTORICAL_ALTS[(uk, oblast)])

        ru = ru_pref.get(gid) or ru_any.get(gid) or ""
        if ru:
            ru = re.sub(r"\s*\([^)]*\)\s*$", "", ru).strip()
            extra_alts.append(ru)

        # Фильтруем альтернативные имена, оставляя только фонетически отличные от uk
        uk_pk = phonetic_key(uk)
        uniq_alts: list[str] = []
        seen_pks = {uk_pk}
        for a in extra_alts:
            apk = phonetic_key(a)
            if apk and apk not in seen_pks:
                seen_pks.add(apk)
                uniq_alts.append(a)

        raw_entries.append({
            "name": uk,
            "oblast": oblast,
            "raion": raion,
            "lat": lat,
            "lng": lng,
            "pop": pop,
            "fcode": fcode,
            "has_uk": has_uk_tag,
            "pk": uk_pk,
            "alts": uniq_alts,
        })

    # 5. Дедупликация: убираем дубли с тем же (oblast, pk) и близкими координатами (< 5 км),
    # оставляя более приоритетный (с uk-тегом / большим населением / более высоким fcode)
    fcode_rank = {"PPLC": 5, "PPLA": 4, "PPLA2": 3, "PPLA3": 2, "PPL": 1}
    raw_entries.sort(
        key=lambda e: (
            1 if e["has_uk"] else 0,
            fcode_rank.get(e["fcode"], 0),
            e["pop"],
            1 if e["raion"] else 0,
        ),
        reverse=True,
    )

    kept: list[dict] = []
    by_oblast_pk: dict[tuple[str, str], list[dict]] = {}
    for e in raw_entries:
        key = (e["oblast"], e["pk"])
        existing = by_oblast_pk.get(key, [])
        is_dup = False
        for ex in existing:
            # Если в том же районе или в пределах ~6 км — это дубль одного и того же н.п.
            dlat = abs(e["lat"] - ex["lat"])
            dlng = abs(e["lng"] - ex["lng"])
            if (dlat < 0.06 and dlng < 0.08) or (e["raion"] and e["raion"] == ex["raion"]):
                # Сливаем недостающие alt-алиасы
                ex_pks = {ex["pk"]} | {phonetic_key(a) for a in ex["alts"]}
                for a in e["alts"]:
                    apk = phonetic_key(a)
                    if apk and apk not in ex_pks:
                        ex_pks.add(apk)
                        ex["alts"].append(a)
                is_dup = True
                break
        if not is_dup:
            kept.append(e)
            by_oblast_pk.setdefault(key, []).append(e)

    # Также убираем чисто-русскоязычные «призраки» без uk-тега и с pop=0, если рядом (< 2 км) есть uk-н.п.
    uk_grid: dict[tuple[int, int], list[dict]] = {}
    for e in kept:
        if e["has_uk"]:
            gx, gy = int(round(e["lat"] * 25)), int(round(e["lng"] * 25))
            uk_grid.setdefault((gx, gy), []).append(e)

    final_entries: list[dict] = []
    for e in kept:
        if not e["has_uk"] and e["pop"] == 0:
            gx, gy = int(round(e["lat"] * 25)), int(round(e["lng"] * 25))
            near_uk = False
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for other in uk_grid.get((gx + dx, gy + dy), ()):
                        if abs(e["lat"] - other["lat"]) < 0.02 and abs(e["lng"] - other["lng"]) < 0.03:
                            near_uk = True
                            break
                    if near_uk:
                        break
                if near_uk:
                    break
            if near_uk:
                continue
        final_entries.append(e)

    # Сортируем по убыванию статуса/населения, затем по алфавиту
    final_entries.sort(
        key=lambda e: (-fcode_rank.get(e["fcode"], 0), -e["pop"], e["name"].lower())
    )

    # Строим словари областей и районов
    oblasts = sorted({e["oblast"] for e in final_entries})
    oblast_idx = {o: i for i, o in enumerate(oblasts)}

    raions_set = sorted({e["raion"] for e in final_entries if e["raion"]})
    raions = [""] + raions_set
    raion_idx = {r: i for i, r in enumerate(raions)}

    items = []
    for e in final_entries:
        row = [
            e["name"],
            oblast_idx[e["oblast"]],
            raion_idx.get(e["raion"], 0),
            e["lat"],
            e["lng"],
            e["pop"],
        ]
        if e["alts"]:
            row.append("|".join(e["alts"][:3]))
        items.append(row)

    payload = {
        "oblasts": oblasts,
        "raions": raions,
        "items": items,
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    raw_json = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    args.out.write_text(raw_json, encoding="utf-8")
    gz_size = len(gzip.compress(raw_json.encode("utf-8"), compresslevel=9))

    print(
        f"Готово: {len(items)} населённых пунктов, {len(oblasts)} областей, {len(raions) - 1} районов.\n"
        f"Файл: {args.out} ({len(raw_json) / 1024:.1f} КБ, gzip ~{gz_size / 1024:.1f} КБ)"
    )


if __name__ == "__main__":
    main()
