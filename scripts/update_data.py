#!/usr/bin/env python3
"""
Синхронизирует актуальную базу аптек Украины с лицензией на оборот
наркотических и психотропных лекарственных средств из четырёх официальных источников:
1. НСЗУ (Електронна карта місць відпуску за е-Рецептом — публичный датасет Power BI):
   аптеки, программы, статистика по каждому МНН (кол-во и дата последнего отпуска),
   график работы, сайт, форма собственности.
2. Держлікслужба / Укрфармагентство (Ліцензійний реєстр на data.gov.ua):
   срок действия и состав лицензии на оборот наркотических/психотропных ЛС.
3. ДРЛЗ — Державний реєстр лікарських засобів України (drlz.com.ua / data.gov.ua):
   зарегистрированные торговые названия, формы выпуска, дозировки, производители.
4. МОЗ України — Перелік лікарських засобів, які підлягають реімбурсації («Доступні ліки»,
   data.gov.ua): паллиативные опиоиды, розничные цены и фиксированная доплата / «безоплатно».

Зависимости: только стандартная библиотека Python 3.9+.
Запуск: python3 scripts/update_data.py
"""

from __future__ import annotations

import base64
import csv
import datetime as dt
import email.utils
import gzip
import io
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
OUTPUT_JSON = DATA_DIR / "pharmacies.json"

# Публичный токен официального дашборда НСЗУ «Електронна карта місць відпуску за е-Рецептом»
NHSU_PBI_R_PARAM = (
    "eyJrIjoiZGY2Y2FmZjQtMmUyNS00NGUzLTkzMGMtODFmN2MzOGE2Mzk5IiwidCI6IjI4OGJmYmNmLTVhYjItNDk2MS04YTM5LTg2MDYxYWFhY2Q4NiIsImMiOjl9"
)
DLS_CKAN_PACKAGE_URL = (
    "https://data.gov.ua/api/3/action/package_show?id=78786206-1186-4993-9d7e-ce7deedbdb6a"
)
DRLZ_LIVE_CSV_URL = "http://www.drlz.com.ua/ibp/zvity.nsf/all/zvit/$file/reestr.csv"
DRLZ_CKAN_PACKAGE_URL = (
    "https://data.gov.ua/api/3/action/package_show?id=reestr_likarskyh_zasobiv_moz"
)
REIMB_CKAN_PACKAGE_URL = (
    "https://data.gov.ua/api/3/action/package_show?id=perelik_lik_zasoby_i_meduhnux_reimburs_moz"
)

CONTROLLED_PROGRAMS = [
    "Наркотичні (психотропні) ЛЗ",
    "Наркотичні та психотропні препарати на пільгових умовах",
    "Біль та надання паліативної допомоги (опіоїди)",
    "Лікарські засоби на основі медичного канабісу",
]

# Торговые названия и популярные синонимы (УКР / РУС) -> МНН из реестра НСЗУ
INN_SYNONYMS: dict[str, list[str]] = {
    "діазепам": ["сибазон", "сібазон", "диазепам", "диазепекс", "діазепекс", "реліум", "релиум", "валиум", "валіум", "седуксен", "сибазон іс", "сибазон ic"],
    "феназепам": ["феназепам", "фензитат", "фенорелаксан"],
    "клоназепам": ["клоназепам", "клонотрил", "ривотрил", "рівотріл"],
    "алпразолам": ["алпразолам", "ксанакс", "золомакс", "алзолам", "неурол", "фронтин"],
    "лоразепам": ["лоразепам", "лорафен", "лозета", "мерліт", "мерлит"],
    "фенобарбітал": ["фенобарбитал", "фенобарбітал", "люмінал", "люминал"],
    "трамадол": ["трамадол", "трамал", "трамадол-здоров'я"],
    "морфін": ["морфин", "морфін", "морфіну сульфат", "морфина сульфат", "ораморф", "юфол"],
    "налбуфін": ["налбуфин", "налбуфін", "налбук", "налбаксон", "апейн"],
    "фентаніл": ["фентанил", "фентаніл", "дюрогезик", "дюрогезік", "матаріфен", "фентавера"],
    "бупренорфін": ["бупренорфин", "бупренорфін", "бупрен", "субутекс"],
    "метадон": ["метадон", "метадикт", "метадікт"],
    "метилфенідат": ["метилфенидат", "метилфенідат", "концерта", "медикинет", "медікінет", "риталін", "риталин"],
    "мідазолам": ["мидазолам", "мідазолам", "дормікум", "дормикум", "квімілон"],
    "оксикодон": ["оксикодон", "оксиконтин", "оксиконтін", "долоніка", "долоника"],
    "тримеперідин": ["тримеперидин", "тримеперідин", "промедол"],
    "кодеїн; морфін; носкапін; папаверин": ["омнопон", "кодеїн", "кодеин"],
}

# Соответствие украинских МНН НСЗУ -> английских МНН в ДРЛЗ
INN_TO_DRLZ_EN: dict[str, list[str]] = {
    "діазепам": ["diazepam"],
    "феназепам": ["phenazepam"],
    "клоназепам": ["clonazepam"],
    "алпразолам": ["alprazolam"],
    "лоразепам": ["lorazepam"],
    "фенобарбітал": ["phenobarbital"],
    "трамадол": ["tramadol"],
    "морфін": ["morphine"],
    "налбуфін": ["nalbuphine"],
    "фентаніл": ["fentanyl"],
    "бупренорфін": ["buprenorphine"],
    "метадон": ["methadone"],
    "метилфенідат": ["methylphenidate"],
    "мідазолам": ["midazolam"],
    "оксикодон": ["oxycodone"],
    "тримеперідин": ["trimeperidine"],
    "кодеїн; морфін; носкапін; папаверин": ["codeine", "morphine", "papaverine"],
}

DAY_INDEX = {
    "понеділок": 0,
    "вівторок": 1,
    "середа": 2,
    "четвер": 3,
    "п'ятниця": 4,
    "п’ятниця": 4,
    "п`ятниця": 4,
    "субота": 5,
    "неділя": 6,
}
DAY_SHORT_UK = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Нд"]


def http_get_with_headers(url: str, headers: dict[str, str] | None = None, timeout: int = 45) -> tuple[bytes, dict[str, str]]:
    req_headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "*/*",
    }
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        resp_headers = {k.lower(): v for k, v in resp.headers.items()}
        if resp_headers.get("content-encoding") == "gzip" or raw[:2] == b"\x1f\x8b":
            raw = gzip.decompress(raw)
        return raw, resp_headers


def http_get(url: str, headers: dict[str, str] | None = None, timeout: int = 45) -> bytes:
    raw, _ = http_get_with_headers(url, headers=headers, timeout=timeout)
    return raw


def http_post_json(url: str, payload: dict, headers: dict[str, str], timeout: int = 45) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        if resp.headers.get("Content-Encoding") == "gzip" or raw[:2] == b"\x1f\x8b":
            raw = gzip.decompress(raw)
        return json.loads(raw.decode("utf-8"))


def get_pbi_context() -> dict:
    rk = json.loads(base64.b64decode(NHSU_PBI_R_PARAM))["k"]
    html = http_get(f"https://app.powerbi.com/view?r={NHSU_PBI_R_PARAM}").decode("utf-8", "ignore")
    m = re.search(r"resolvedClusterUri\s*=\s*['\"]([^'\"]+)['\"]", html)
    if not m:
        raise RuntimeError("Не удалось определить cluster URI дашборда НСЗУ")
    cluster = m.group(1).rstrip("/")
    api_base = cluster.replace("-redirect.", "-api.")
    headers = {
        "Accept": "application/json",
        "Accept-Encoding": "gzip",
        "X-PowerBI-ResourceKey": rk,
        "Origin": "https://app.powerbi.com",
        "Referer": "https://app.powerbi.com/",
    }
    meta = json.loads(
        http_get(f"{api_base}/public/reports/{rk}/modelsAndExploration?preferReadOnlySession=true", headers).decode("utf-8")
    )
    return {
        "rk": rk,
        "api_base": api_base,
        "model_id": meta["models"][0]["id"],
        "dataset_id": meta["models"][0]["dbName"],
        "report_id": meta["exploration"]["report"]["objectId"],
        "headers": {**headers, "Content-Type": "application/json;charset=UTF-8"},
    }


def decode_dm0(ds: dict) -> list[list]:
    vd = ds.get("ValueDicts", {})
    ph = ds.get("PH") or []
    if not ph:
        return []
    rows = ph[0].get("DM0") or []
    if not rows:
        return []
    if "M0" in rows[0] and "C" not in rows[0]:
        return [[rows[0]["M0"]]]
    schema = [dict(s) for s in (rows[0].get("S") or [])]
    n = len(schema)
    prev = [None] * n
    out = []
    for r in rows:
        if "S" in r and r is not rows[0]:
            for si, scol in enumerate(r["S"]):
                if si < n:
                    schema[si].update(scol)
        c = r.get("C", [])
        rep = r.get("R", 0)
        nulls = r.get("Ø", 0)
        vals = []
        ci = 0
        for i in range(n):
            if nulls & (1 << i):
                vals.append(None)
            elif rep & (1 << i):
                vals.append(prev[i])
            else:
                if ci >= len(c):
                    vals.append(None)
                    continue
                v = c[ci]
                ci += 1
                dn = schema[i].get("DN")
                if dn and isinstance(v, int) and dn in vd and 0 <= v < len(vd[dn]):
                    v = vd[dn][v]
                vals.append(v)
        prev = vals
        out.append(vals)
    return out


def query_pbi(ctx: dict, query: dict, count: int = 500, max_pages: int = 50) -> list[list]:
    all_rows: list[list] = []
    restart_tokens = None

    for _ in range(max_pages):
        window: dict = {"Count": count}
        if restart_tokens:
            window["RestartTokens"] = restart_tokens
        payload = {
            "version": "1.0.0",
            "queries": [
                {
                    "Query": {
                        "Commands": [
                            {
                                "SemanticQueryDataShapeCommand": {
                                    "Query": query,
                                    "Binding": {
                                        "Primary": {
                                            "Groupings": [
                                                {"Projections": list(range(len(query["Select"])))}
                                            ]
                                        },
                                        "DataReduction": {
                                            "DataVolume": 4,
                                            "Primary": {"Window": window},
                                        },
                                        "Version": 1,
                                    },
                                }
                            }
                        ]
                    },
                    "QueryId": "",
                    "ApplicationContext": {
                        "DatasetId": ctx["dataset_id"],
                        "Sources": [{"ReportId": ctx["report_id"]}],
                    },
                }
            ],
            "cancelQueries": [],
            "modelId": ctx["model_id"],
        }
        res = http_post_json(f"{ctx['api_base']}/public/reports/querydata?synchronous=true", payload, ctx["headers"])
        dsr = res["results"][0]["result"]["data"].get("dsr", {})
        if "DS" not in dsr:
            raise RuntimeError(f"Ошибка ответа Power BI: {json.dumps(res, ensure_ascii=False)[:500]}")
        ds0 = dsr["DS"][0]
        batch = decode_dm0(ds0)
        all_rows.extend(batch)
        rt = ds0.get("RT")
        if not rt or ds0.get("IC", True) or not batch:
            break
        restart_tokens = rt

    return all_rows


def fetch_nhsu_updated_at(ctx: dict) -> str:
    q = {
        "Version": 2,
        "From": [{"Name": "u", "Entity": "updated", "Type": 0}],
        "Select": [
            {"Column": {"Expression": {"SourceRef": {"Source": "u"}}, "Property": "updated"}, "Name": "updated"}
        ],
    }
    rows = query_pbi(ctx, q, count=5, max_pages=1)
    if rows and rows[0][0]:
        val = rows[0][0]
        if isinstance(val, (int, float)):
            return dt.datetime.fromtimestamp(val / 1000, tz=dt.timezone.utc).strftime("%d.%m.%Y %H:%M")
        return str(val)
    return ""


def normalize_website(raw: str | None) -> str:
    val = str(raw or "").strip()
    if not val or val.lower() in {"-", "—", "немає", "відсутній", "null", "none", "n/a"}:
        return ""
    # Убираем пробелы и некорректные email-адреса
    if "@" in val and "/" not in val:
        return ""
    val = val.split()[0].strip(".,;")
    if "." not in val:
        return ""
    if not re.match(r"^https?://", val, flags=re.IGNORECASE):
        val = "https://" + val.lstrip("/")
    return val


def normalize_day_hours(raw: str | None) -> str:
    s = str(raw or "").strip()
    if not s:
        return ""
    low = s.lower()
    if any(w in low for w in ("вихідний", "зачинено", "не працює")):
        return ""
    if "цілодобово" in low or "24/7" in low:
        return "24/7"
    pairs = re.findall(r"(\d{1,2}:\d{2})\s*(?:до|-|–|—)\s*(\d{1,2}:\d{2})", s)
    if not pairs:
        return s
    # Нормализуем HH:MM и склеиваем смежные интервалы без перерыва (например 08:00-13:00 и 13:00-20:00)
    norm_pairs = []
    for a, b in pairs:
        a = a.zfill(5)
        b = b.zfill(5)
        if norm_pairs and norm_pairs[-1][1] == a:
            norm_pairs[-1] = (norm_pairs[-1][0], b)
        else:
            norm_pairs.append((a, b))
    if len(norm_pairs) == 1 and norm_pairs[0][0] == "00:00" and norm_pairs[0][1] in {"24:00", "23:59", "00:00"}:
        return "24/7"
    return ", ".join(f"{a}–{b}" for a, b in norm_pairs)


def format_working_hours(day_map: dict[int, str]) -> tuple[str, bool]:
    """
    Группирует расписание по дням недели в компактную строку,
    например: 'Пн–Нд: 08:00–20:00' или 'Пн–Пт: 08:00–20:00 · Сб–Нд: 09:00–18:00'.
    """
    cleaned = {d: normalize_day_hours(v) for d, v in day_map.items()}
    open_weekend = bool(cleaned.get(5) or cleaned.get(6))
    active_days = [(d, cleaned[d]) for d in range(7) if cleaned.get(d)]
    if not active_days:
        return "", False

    groups: list[tuple[int, int, str]] = []
    for d, hrs in active_days:
        if groups and groups[-1][2] == hrs and groups[-1][1] == d - 1:
            start, _, prev_hrs = groups[-1]
            groups[-1] = (start, d, prev_hrs)
        else:
            groups.append((d, d, hrs))

    parts = []
    for start, end, hrs in groups:
        if start == end:
            label = DAY_SHORT_UK[start]
        elif end == start + 1:
            label = f"{DAY_SHORT_UK[start]}, {DAY_SHORT_UK[end]}"
        else:
            label = f"{DAY_SHORT_UK[start]}–{DAY_SHORT_UK[end]}"
        parts.append(f"{label}: {hrs}")
    return " · ".join(parts), open_weekend


def ms_to_iso(val: int | float | None) -> str | None:
    if isinstance(val, (int, float)) and val > 0:
        return dt.datetime.fromtimestamp(val / 1000, tz=dt.timezone.utc).strftime("%Y-%m-%d")
    return None


def fetch_nhsu_pharmacies(ctx: dict) -> dict[tuple, dict]:
    """
    Загружает все аптеки Украины, работающие с контролируемыми программами е-рецепта,
    их график работы, сайт, форму собственности и детальную статистику по каждому МНН.
    """
    pharmacies: dict[tuple, dict] = {}

    for prog in CONTROLLED_PROGRAMS:
        q_prog = {
            "Version": 2,
            "From": [
                {"Name": "p", "Entity": "pharmacy_contract_divisions", "Type": 0},
                {"Name": "c", "Entity": "contract_types", "Type": 0},
                {"Name": "d", "Entity": "DAX", "Type": 0},
                {"Name": "l", "Entity": "last_date_dispence", "Type": 0},
            ],
            "Select": [
                {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "Аптечний заклад"}, "Name": "entity"},
                {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "Назва відділення"}, "Name": "division"},
                {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "Телефон"}, "Name": "phone"},
                {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "Адреса відділення"}, "Name": "address"},
                {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "Область"}, "Name": "oblast"},
                {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "Громада"}, "Name": "hromada"},
                {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "Населений пункт_"}, "Name": "settlement"},
                {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "lat"}, "Name": "lat"},
                {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "lng"}, "Name": "lng"},
                {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "website"}, "Name": "website"},
                {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "property_type_edr"}, "Name": "prop_type"},
                {"Measure": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": "packets"}, "Name": "packets"},
                {"Measure": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": "cnt_dispensed"}, "Name": "cnt90"},
                {"Measure": {"Expression": {"SourceRef": {"Source": "l"}}, "Property": "max_date"}, "Name": "last_date"},
            ],
            "Where": [
                {
                    "Condition": {
                        "In": {
                            "Expressions": [
                                {"Column": {"Expression": {"SourceRef": {"Source": "c"}}, "Property": "group_name"}}
                            ],
                            "Values": [[{"Literal": {"Value": f"'{prog}'"}}]],
                        }
                    }
                }
            ],
            "OrderBy": [
                {
                    "Direction": 1,
                    "Expression": {
                        "Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "Адреса відділення"}
                    },
                }
            ],
        }
        print(f"Загрузка программы НСЗУ: {prog}...", flush=True)
        rows = query_pbi(ctx, q_prog, count=500, max_pages=10)
        print(f"  -> получено отделений: {len(rows)}", flush=True)

        for row in rows:
            (
                entity, division, phone, address, oblast, hromada, settlement,
                lat, lng, website, prop_type, packets, cnt90, last_date
            ) = row
            if not entity or not address:
                continue
            key = (str(entity).strip(), str(division or "").strip(), str(address).strip())

            edrpou = ""
            entity_name = str(entity).strip()
            m_edr = re.match(r"^(\d{6,10})\s*,\s*(.+)$", entity_name)
            if m_edr:
                edrpou = m_edr.group(1)
                entity_name = m_edr.group(2).strip()

            if key not in pharmacies:
                raw_settlement = str(settlement or "").strip()
                clean_city = re.sub(r"^(м\.|с\.|сел\.|смт\.?)\s*", "", raw_settlement, flags=re.IGNORECASE).strip()

                pharmacies[key] = {
                    "edrpou": edrpou,
                    "entity": entity_name,
                    "name": str(division or "").strip(),
                    "phone": str(phone or "").strip(),
                    "website": normalize_website(website),
                    "property_type": str(prop_type or "").strip(),
                    "address": str(address).strip(),
                    "oblast": str(oblast or "").strip(),
                    "hromada": str(hromada or "").strip(),
                    "settlement": raw_settlement,
                    "city": clean_city,
                    "lat": float(lat) if lat is not None else None,
                    "lng": float(lng) if lng is not None else None,
                    "programs": [],
                    "cnt90": 0,
                    "cnt90_retail": 0,
                    "last_date_ms": None,
                    "inn_stats": {},
                    "day_hours": {},
                }

            item = pharmacies[key]
            if not item["website"] and website:
                item["website"] = normalize_website(website)
            if not item["property_type"] and prop_type:
                item["property_type"] = str(prop_type).strip()
            if prog not in item["programs"]:
                item["programs"].append(prog)
            if isinstance(cnt90, (int, float)):
                item["cnt90"] += int(cnt90)
                if prog == "Наркотичні (психотропні) ЛЗ":
                    item["cnt90_retail"] += int(cnt90)
            if isinstance(last_date, (int, float)):
                if item["last_date_ms"] is None or last_date > item["last_date_ms"]:
                    item["last_date_ms"] = int(last_date)

    where_all_controlled = [
        {
            "Condition": {
                "In": {
                    "Expressions": [
                        {"Column": {"Expression": {"SourceRef": {"Source": "c"}}, "Property": "group_name"}}
                    ],
                    "Values": [[{"Literal": {"Value": f"'{p}'"}}] for p in CONTROLLED_PROGRAMS],
                }
            }
        }
    ]

    # 2. Детальная статистика по каждому МНН (количество за 90 дней + точная дата последнего отпуска)
    print("Загрузка статистики НСЗУ по каждому МНН (кол-во и дата)...", flush=True)
    q_inn = {
        "Version": 2,
        "From": [
            {"Name": "p", "Entity": "pharmacy_contract_divisions", "Type": 0},
            {"Name": "c", "Entity": "contract_types", "Type": 0},
            {"Name": "l", "Entity": "last_date_dispence", "Type": 0},
            {"Name": "d", "Entity": "DAX", "Type": 0},
        ],
        "Select": [
            {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "Аптечний заклад"}, "Name": "entity"},
            {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "Назва відділення"}, "Name": "division"},
            {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "Адреса відділення"}, "Name": "address"},
            {"Column": {"Expression": {"SourceRef": {"Source": "l"}}, "Property": "innms_name"}, "Name": "inn"},
            {"Measure": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": "cnt_dispensed"}, "Name": "cnt"},
            {"Measure": {"Expression": {"SourceRef": {"Source": "l"}}, "Property": "max_date"}, "Name": "last_date"},
        ],
        "Where": where_all_controlled,
    }
    inn_rows = query_pbi(ctx, q_inn, count=500, max_pages=60)
    print(f"  -> получено связок (аптека × МНН): {len(inn_rows)}", flush=True)
    for entity, division, address, inn, cnt, last_date in inn_rows:
        if not inn or not cnt or cnt <= 0:
            continue
        key = (str(entity).strip(), str(division or "").strip(), str(address).strip())
        if key not in pharmacies:
            continue
        inn_clean = str(inn).strip().lower()
        cnt_int = int(cnt)
        last_iso = ms_to_iso(last_date)
        prev = pharmacies[key]["inn_stats"].get(inn_clean)
        if prev is None:
            pharmacies[key]["inn_stats"][inn_clean] = {"cnt": cnt_int, "last": last_iso}
        else:
            prev["cnt"] += cnt_int
            if last_iso and (not prev["last"] or last_iso > prev["last"]):
                prev["last"] = last_iso

    # 3. График работы аптек (working_hours)
    print("Загрузка графика работы аптек из НСЗУ...", flush=True)
    q_hours = {
        "Version": 2,
        "From": [
            {"Name": "p", "Entity": "pharmacy_contract_divisions", "Type": 0},
            {"Name": "c", "Entity": "contract_types", "Type": 0},
            {"Name": "w", "Entity": "working_hours", "Type": 0},
            {"Name": "d", "Entity": "DAX", "Type": 0},
        ],
        "Select": [
            {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "Аптечний заклад"}, "Name": "entity"},
            {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "Назва відділення"}, "Name": "division"},
            {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "Адреса відділення"}, "Name": "address"},
            {"Column": {"Expression": {"SourceRef": {"Source": "w"}}, "Property": "day_week"}, "Name": "day_week"},
            {"Column": {"Expression": {"SourceRef": {"Source": "w"}}, "Property": "work_hours"}, "Name": "work_hours"},
            {"Measure": {"Expression": {"SourceRef": {"Source": "d"}}, "Property": "packets"}, "Name": "packets"},
        ],
        "Where": where_all_controlled,
    }
    try:
        hours_rows = query_pbi(ctx, q_hours, count=500, max_pages=60)
        print(f"  -> получено строк расписания: {len(hours_rows)}", flush=True)
        for entity, division, address, day_week, work_hours, _ in hours_rows:
            if not day_week or not work_hours:
                continue
            key = (str(entity).strip(), str(division or "").strip(), str(address).strip())
            if key not in pharmacies:
                continue
            d_idx = DAY_INDEX.get(str(day_week).strip().lower())
            if d_idx is not None:
                pharmacies[key]["day_hours"][d_idx] = str(work_hours).strip()
    except Exception as exc:
        print(f"  ! Не удалось загрузить график работы из НСЗУ (пропущено): {exc}", flush=True)

    return pharmacies


def fetch_dls_licenses() -> tuple[dict[str, dict], str]:
    """
    Загружает актуальный лицензионный реестр Укрфармагентства / Держлікслужби с data.gov.ua
    и индексирует по коду ЄДРПОУ.
    """
    print("Загрузка лицензионного реестра Держлікслужби с data.gov.ua...", flush=True)
    pkg = json.loads(http_get(DLS_CKAN_PACKAGE_URL, timeout=30).decode("utf-8"))
    resources = pkg["result"]["resources"]
    csv_resources = [r for r in resources if str(r.get("format", "")).upper() == "CSV" and r.get("url")]
    if not csv_resources:
        raise RuntimeError("Не найден CSV-ресурс в наборе данных Держлікслужби")
    latest = csv_resources[-1]
    dls_date = str(latest.get("last_modified") or latest.get("created") or "")[:10]
    print(f"  -> Ресурс ДЛС: {latest.get('name')} ({dls_date})", flush=True)

    raw_csv = http_get(latest["url"], timeout=60)
    text = raw_csv.decode("utf-8-sig", errors="replace")
    reader = csv.DictReader(io.StringIO(text))

    by_edrpou: dict[str, dict] = {}
    for row in reader:
        code = str(row.get("codeUSREOU") or "").strip().zfill(8)
        if not code or not code.isdigit():
            continue
        activities = str(row.get("activities") or "").strip()
        if "реалізація" not in activities.lower():
            continue
        exp = str(row.get("licenseExpirationDate") or "").strip()
        issue = str(row.get("licenseIssueDate") or "").strip()
        nomen = str(row.get("nomenclature/tableList") or "").strip()

        prev = by_edrpou.get(code)
        if prev is None or exp > prev["exp"]:
            by_edrpou[code] = {
                "issue": issue,
                "exp": exp,
                "activities": activities,
                "has_manufacturing": "виготовлення" in activities.lower(),
                "has_psychotropic": "психотропн" in nomen.lower(),
                "has_narcotic": "наркотичн" in nomen.lower(),
            }
    print(f"  -> Проиндексировано лицензий на розничный отпуск: {len(by_edrpou)}", flush=True)
    return by_edrpou, dls_date


def classify_form(form_raw: str) -> tuple[str, str]:
    fl = form_raw.lower()
    if "пластир" in fl:
        return "patches", "пластир трансдермальний"
    if "спрей" in fl:
        return "spray", "спрей назальний"
    if "розчин для ін" in fl or "ампул" in fl or "шприц" in fl:
        return "injections", "розчин для ін'єкцій (ампули)"
    if "розчин оральн" in fl or "краплі оральн" in fl or "сироп" in fl:
        return "oral_solution", "розчин оральний"
    if "капсул" in fl:
        return "capsules", "капсули"
    if "таблетк" in fl:
        if "сублінгвальн" in fl:
            return "tablets", "таблетки сублінгвальні"
        if "пролонгован" in fl:
            return "tablets", "таблетки пролонгованої дії"
        return "tablets", "таблетки"
    return "other", form_raw.split(",")[0].split(";")[0].strip()[:40]


def format_mg(val_mg: float) -> str:
    if abs(val_mg - round(val_mg)) < 1e-6:
        return f"{int(round(val_mg))} мг"
    s = f"{val_mg:.3f}".rstrip("0").rstrip(".").replace(".", ",")
    return f"{s} мг"


def extract_dosage(form_raw: str, comp_raw: str, brand: str) -> str:
    txt = form_raw.strip()

    # 1. Трансдермальные пластыри: 25 мкг/год
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*мкг/год", txt, re.IGNORECASE) or re.search(
        r"(\d+(?:[.,]\d+)?)\s*мкг/год", brand, re.IGNORECASE
    )
    if m:
        return f"{m.group(1).replace('.', ',')} мкг/год"

    # 2. Спрей: 3,5 мг/доза
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(мг|мкг)/доза", txt, re.IGNORECASE)
    if m:
        return f"{m.group(1).replace('.', ',')} {m.group(2).lower()}/доза"

    # 3. Растворы с концентрацией мг/мл или мкг/мл или мг/2 мл + объём ампулы/флакона
    m_conc = re.search(r"(\d+(?:[.,]\d+)?)\s*(мг|мкг)/(\d*\s*мл)", txt, re.IGNORECASE)
    if m_conc:
        num = m_conc.group(1).replace(".", ",")
        unit = m_conc.group(2).lower()
        den = re.sub(r"\s+", " ", m_conc.group(3).lower()).strip()
        vol_m = re.search(r"по\s*(\d+(?:[.,]\d+)?(?:\s*мл)?(?:\s*або\s*(?:по\s*)?\d+(?:[.,]\d+)?)?\s*мл)\s*(?:в\s*ампул|у\s*флакон|у\s*попередньо|розчину)", txt, re.IGNORECASE)
        if vol_m:
            vol_s = re.sub(r"\s+", " ", vol_m.group(1)).replace("по ", "").strip()
            return f"{num} {unit}/{den} ({vol_s})"
        return f"{num} {unit}/{den}"

    # 4. Процентные растворы (1 %, 5 %)
    m_pct = re.search(r"(\d+(?:[.,]\d+)?)\s*%", txt)
    if m_pct:
        pct = float(m_pct.group(1).replace(",", "."))
        mg_ml = pct * 10.0
        vol_m = re.search(r"по\s*(\d+(?:[.,]\d+)?\s*мл)", txt, re.IGNORECASE)
        vol_s = f" ({vol_m.group(1)})" if vol_m else ""
        return f"{format_mg(mg_ml)}/мл ({m_pct.group(1)}%){vol_s}"

    # 5. Таблетки / капсулы в мг: по 5 мг, по 0,5 мг
    m_mg = re.search(r"(?:по\s+)?(\d+(?:[.,]\d+)?)\s*мг\b", txt, re.IGNORECASE)
    if m_mg:
        val = float(m_mg.group(1).replace(",", "."))
        return format_mg(val)

    # 6. Таблетки в граммах (например по 0,005 г -> 5 мг, по 0,0005 г -> 0,5 мг)
    m_g = re.search(r"(?:по\s+)?(\d+[.,]\d+)\s*г\b", txt, re.IGNORECASE)
    if m_g:
        val_g = float(m_g.group(1).replace(",", "."))
        return format_mg(val_g * 1000.0)

    # 7. Фолбек на Склад (діючі)
    m_comp = re.search(r"(\d+(?:[.,]\d+)?)\s*(мг|мкг)", comp_raw, re.IGNORECASE)
    if m_comp:
        return f"{m_comp.group(1).replace('.', ',')} {m_comp.group(2).lower()}"

    return ""


def shorten_manufacturer(name_raw: str, country_raw: str) -> str:
    name = re.sub(r"\s+", " ", (name_raw or "").strip())
    # Убираем примечания в скобках типа "(всі стадії виробництва...)" или "(випуск серії)"
    name = re.sub(r"\s*\([^)]*\)", "", name)
    # Убираем громоздкие юридические формы
    for pat in [
        r"Товариство з обмеженою відповідальністю\s*",
        r"Товариство з додатковою відповідальністю\s*",
        r"Приватне акціонерне товариство\s*",
        r"Публічне акціонерне товариство\s*",
        r"Акціонерне товариство\s*",
        r"Харківське фармацевтичне підприємство\s*",
        r"Фармацевтична компанія\s*",
        r"Фармацевтична фірма\s*",
        r"АТ\s+",
        r"ПрАТ\s+",
        r"ТОВ\s+",
        r"ТДВ\s+",
    ]:
        name = re.sub(pat, "", name, flags=re.IGNORECASE)
    name = name.replace('"', "").replace("«", "").replace("»", "").strip(" '.,;-")
    if len(name) > 34:
        name = name[:33].rstrip() + "…"
    country = (country_raw or "").strip()
    if country and country.lower() not in name.lower():
        return f"{name} ({country})" if name else country
    return name


def parse_uk_date(s: str) -> dt.date | None:
    m = re.match(r"^(\d{2})\.(\d{2})\.(\d{4})$", (s or "").strip())
    if not m:
        return None
    try:
        return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    except ValueError:
        return None


def parse_xlsx_rows(raw_bytes: bytes) -> list[dict[str, str]]:
    """
    Парсит первый лист XLSX-файла используя только стандартную библиотеку Python
    (zipfile + xml.etree.ElementTree).
    """
    with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zf:
        ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        sst: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in root.findall("m:si", ns):
                sst.append("".join(t.text or "" for t in si.findall(".//m:t", ns)))
        sheet_files = sorted(n for n in zf.namelist() if re.match(r"xl/worksheets/sheet\d+\.xml$", n))
        if not sheet_files:
            return []
        sroot = ET.fromstring(zf.read(sheet_files[0]))
        rows: list[dict[str, str]] = []
        for row in sroot.findall(".//m:sheetData/m:row", ns):
            vals: dict[str, str] = {}
            for c in row.findall("m:c", ns):
                ref = c.attrib.get("r", "")
                col = re.sub(r"\d+", "", ref)
                t = c.attrib.get("t", "")
                v = c.find("m:v", ns)
                if t == "s" and v is not None and v.text is not None:
                    val = sst[int(v.text)]
                elif t == "inlineStr":
                    val = "".join(x.text or "" for x in c.findall(".//m:t", ns))
                elif v is not None and v.text is not None:
                    val = v.text
                else:
                    val = ""
                vals[col] = val.strip()
            if any(vals.values()):
                rows.append(vals)
        return rows


def fetch_reimbursement_opioids(target_inns: set[str]) -> tuple[dict[str, list[dict]], str]:
    """
    Загружает официальный Перелік реімбурсації МОЗ («Доступні ліки») с data.gov.ua
    и извлекает все позиции для контролируемых МНН (паллиативные опиоиды и др.).
    Возвращает словарь {reg_num: [entries]} и дату перечня.
    """
    print("Загрузка перечня реимбурсации МОЗ («Доступні ліки») с data.gov.ua...", flush=True)
    by_reg: dict[str, list[dict]] = defaultdict(list)
    reimb_date = ""
    try:
        pkg = json.loads(http_get(REIMB_CKAN_PACKAGE_URL, timeout=30).decode("utf-8"))
        resources = pkg["result"]["resources"]
        xlsx_resources = [
            r for r in resources
            if (str(r.get("format", "")).upper() == "XLSX" or str(r.get("url", "")).lower().endswith(".xlsx"))
            and r.get("url")
        ]
        if not xlsx_resources:
            print("  ! Не найден XLSX-ресурс реимбурсации", flush=True)
            return {}, ""
        latest = xlsx_resources[-1]
        reimb_date = str(latest.get("last_modified") or latest.get("created") or "")[:10]
        print(f"  -> Ресурс реимбурсации: {latest.get('name')} ({reimb_date})", flush=True)

        raw_xlsx = http_get(latest["url"], timeout=60)
        rows = parse_xlsx_rows(raw_xlsx)

        # Ищем дату приказа в шапке таблицы (например "станом на 28 серпня 2025 року")
        for r in rows[:5]:
            hdr_blob = " ".join(r.values())
            m_st = re.search(r"станом на\s+([^\n,]+?roku|[^\n,]+?року)", hdr_blob, re.IGNORECASE)
            if m_st:
                reimb_date = m_st.group(1).strip()
                break

        # Определяем, в каких колонках лежат нужные поля
        col_map = {"inn": "C", "brand": "D", "form": "E", "dose": "F", "qty": "G", "mfr": "I", "reg": "J", "retail": "M", "reimb": "P", "copay": "Q"}
        for r in rows[:10]:
            vals_l = {k: v.lower() for k, v in r.items()}
            if any("міжнародна непатентована" in v for v in vals_l.values()):
                for k, v in vals_l.items():
                    if "міжнародна непатентована" in v:
                        col_map["inn"] = k
                    elif "торговельна назва" in v:
                        col_map["brand"] = k
                    elif "форма випуску" in v:
                        col_map["form"] = k
                    elif "дозування" in v:
                        col_map["dose"] = k
                    elif "кількість одиниць" in v:
                        col_map["qty"] = k
                    elif "виробника" in v:
                        col_map["mfr"] = k
                    elif "номер реєстраційного" in v:
                        col_map["reg"] = k
                    elif "роздрібна" in v:
                        col_map["retail"] = k
                    elif "розмір реімбурсації за упаковку" in v:
                        col_map["reimb"] = k
                    elif "сума доплати" in v:
                        col_map["copay"] = k
                break

        matched_count = 0
        for r in rows:
            inn_cell = r.get(col_map["inn"], "")
            if not inn_cell:
                continue
            inn_low = inn_cell.lower()
            matched_inn = None
            for uk_inn in target_inns:
                if ";" in uk_inn or "*" in uk_inn:
                    continue
                if re.search(rf"\b{re.escape(uk_inn)}\b", inn_low):
                    matched_inn = uk_inn
                    break
            if not matched_inn:
                continue

            reg = re.sub(r"\s+", "", r.get(col_map["reg"], "")).upper()
            if not reg:
                continue
            try:
                qty = int(round(float(r.get(col_map["qty"], "0").replace(",", "."))))
            except ValueError:
                qty = 0
            try:
                retail = round(float(r.get(col_map["retail"], "0").replace(",", ".")), 2)
            except ValueError:
                retail = 0.0
            try:
                reimb = round(float(r.get(col_map["reimb"], "0").replace(",", ".")), 2)
            except ValueError:
                reimb = 0.0
            try:
                copay = round(float(r.get(col_map["copay"], "0").replace(",", ".")), 2)
            except ValueError:
                copay = 0.0

            by_reg[reg].append({
                "inn": matched_inn,
                "brand": re.sub(r"\s+", " ", r.get(col_map["brand"], "")).strip(),
                "form": re.sub(r"\s+", " ", r.get(col_map["form"], "")).strip(),
                "qty": qty,
                "retail_uah": retail,
                "reimb_uah": reimb,
                "copay_uah": copay,
                "free": copay <= 0.005,
            })
            matched_count += 1

        # Сортируем упаковки внутри одного рег. номера (по кол-ву единиц)
        for reg_list in by_reg.values():
            reg_list.sort(key=lambda x: (not x["free"], x["copay_uah"], x["qty"]))

        print(f"  -> Найдено позиций реимбурсации для контролируемых МНН: {matched_count}", flush=True)
    except Exception as exc:
        print(f"  ! Не удалось загрузить перечень реимбурсации (пропущено): {exc}", flush=True)

    return dict(by_reg), reimb_date


def fetch_drlz_catalog(
    target_inns: set[str],
    reimb_by_reg: dict[str, list[dict]],
) -> tuple[dict[str, list[dict]], dict[str, list[str]], str]:
    """
    Загружает Государственный реестр лекарственных средств Украины (ДРЛЗ)
    и формирует справочник зарегистрированных торговых названий, форм выпуска и дозировок
    для каждого контролируемого МНН.
    """
    print("Загрузка Государственного реестра ЛС (ДРЛЗ)...", flush=True)
    raw = b""
    drlz_date = ""

    # 1. Пробуем прямой ежедневно обновляемый CSV с drlz.com.ua
    try:
        raw, resp_headers = http_get_with_headers(DRLZ_LIVE_CSV_URL, timeout=60)
        lm = resp_headers.get("last-modified", "")
        if lm:
            try:
                lm_dt = email.utils.parsedate_to_datetime(lm)
                drlz_date = lm_dt.strftime("%d.%m.%Y")
            except Exception:
                pass
        print(f"  -> Загружен живой ДРЛЗ с drlz.com.ua ({len(raw) / 1024:.0f} КБ, дата {drlz_date or 'актуальная'})", flush=True)
    except Exception as exc:
        print(f"  ! drlz.com.ua недоступен ({exc}), пробуем резерв data.gov.ua...", flush=True)

    # 2. Фолбек на data.gov.ua
    if not raw:
        try:
            pkg = json.loads(http_get(DRLZ_CKAN_PACKAGE_URL, timeout=30).decode("utf-8"))
            csv_res = [
                r for r in pkg["result"]["resources"]
                if str(r.get("format", "")).upper() == "CSV" and "data.gov.ua" in str(r.get("url", ""))
            ]
            if csv_res:
                latest = csv_res[-1]
                drlz_date = str(latest.get("last_modified") or latest.get("created") or "")[:10]
                raw = http_get(latest["url"], timeout=60)
                print(f"  -> Загружен ДРЛЗ с data.gov.ua ({len(raw) / 1024:.0f} КБ, дата {drlz_date})", flush=True)
        except Exception as exc:
            print(f"  ! Не удалось загрузить ДРЛЗ: {exc}", flush=True)
            return {}, {}, ""

    if not raw:
        return {}, {}, ""

    # Определяем кодировку (drlz.com.ua отдаёт cp1251 или utf-8)
    text = ""
    for enc in ("utf-8-sig", "cp1251", "utf-8"):
        try:
            cand = raw.decode(enc)
            if "Торг" in cand[:600] or "Міжнародне" in cand[:600]:
                text = cand
                break
        except Exception:
            pass
    if not text:
        text = raw.decode("cp1251", errors="replace")

    first_line = text.splitlines()[0] if text else ""
    delim = ";" if first_line.count(";") > first_line.count(",") else ","
    reader = csv.DictReader(io.StringIO(text), delimiter=delim)

    today = dt.date.today()
    catalog: dict[str, list[dict]] = defaultdict(list)
    seen_keys: set[tuple] = set()
    auto_brands: dict[str, set[str]] = defaultdict(set)

    # Индекс быстрого поиска по английскому моно-МНН
    mono_en_to_uk: dict[str, str] = {}
    combo_rules: list[tuple[str, list[str]]] = []
    for uk_inn in target_inns:
        en_list = INN_TO_DRLZ_EN.get(uk_inn)
        if not en_list:
            continue
        if len(en_list) == 1:
            mono_en_to_uk[en_list[0]] = uk_inn
        else:
            combo_rules.append((uk_inn, en_list))

    for row in reader:
        mnn = (row.get("Міжнародне непатентоване найменування") or "").strip().lower().replace("*", "")
        if not mnn:
            continue
        grp = (row.get("Фармакотерапевтична група") or "").lower()
        form_raw = (row.get("Форма випуску") or "").strip()
        form_l = form_raw.lower()
        stopped = (row.get("Дострокове припинення") or "").strip().lower()
        if stopped == "так" or "субстанц" in grp or "субстанц" in form_l or not form_raw:
            continue

        # Проверяем срок действия регистрации (не показываем давно просроченные)
        exp_str = (row.get("Дата закінчення") or "").strip().lower()
        if exp_str and "необмеж" not in exp_str:
            exp_dt = parse_uk_date(exp_str)
            if exp_dt and exp_dt < today:
                continue

        uk_inn = mono_en_to_uk.get(mnn)
        if not uk_inn:
            brand_l = (row.get("Торгівельне найменування") or "").lower()
            for cand_uk, parts in combo_rules:
                if all(p in mnn for p in parts) or ("омнопон" in brand_l and "морфін" in cand_uk):
                    uk_inn = cand_uk
                    break
        if not uk_inn:
            continue

        brand = re.sub(r"\s+", " ", (row.get("Торгівельне найменування") or "").strip())
        if not brand:
            continue
        reg = re.sub(r"\s+", "", (row.get("Номер Реєстраційного посвідчення") or "")).upper()
        comp_raw = (row.get("Склад (діючі)") or "").strip()
        mfr_name = row.get("Виробник 1: назва українською") or row.get("Заявник: назва українською") or ""
        mfr_country = row.get("Виробник 1: країна ") or row.get("Виробник 1: країна") or row.get("Заявник: країна") or ""

        form_group, form_label = classify_form(form_raw)
        dosage = extract_dosage(form_raw, comp_raw, brand)
        mfr_short = shorten_manufacturer(mfr_name, mfr_country)

        dedup_key = (uk_inn, reg or brand.lower(), brand.lower(), form_group, dosage.lower())
        if dedup_key in seen_keys:
            continue
        seen_keys.add(dedup_key)

        reimb_entries = reimb_by_reg.get(reg, [])
        # Упрощаем данные о реимбурсации для компактности JSON
        reimb_compact = [
            {
                "qty": e["qty"],
                "retail": e["retail_uah"],
                "copay": e["copay_uah"],
                "free": e["free"],
            }
            for e in reimb_entries
        ] if reimb_entries else None

        entry: dict = {
            "brand": brand,
            "form_group": form_group,
            "form": form_label,
            "dosage": dosage,
            "mfr": mfr_short,
            "reg": reg,
        }
        if reimb_compact:
            entry["reimb"] = reimb_compact
        catalog[uk_inn].append(entry)

        # Собираем торговые названия для автопоиска
        clean_syn = re.sub(r"[®™]", "", brand).strip().lower()
        if clean_syn:
            auto_brands[uk_inn].add(clean_syn)
            base_word = clean_syn.split()[0].split("-")[0]
            if len(base_word) >= 4:
                auto_brands[uk_inn].add(base_word)

    # Сортируем препараты внутри каждого МНН:
    # 1) сначала с бесплатной реимбурсацией, 2) затем с частичной доплатой, 3) по форме и названию
    form_order = {"tablets": 0, "capsules": 1, "oral_solution": 2, "patches": 3, "spray": 4, "injections": 5, "other": 6}

    def dosage_num(d: str) -> float:
        m = re.search(r"(\d+(?:[.,]\d+)?)", d or "")
        return float(m.group(1).replace(",", ".")) if m else 9999.0

    for uk_inn, items in catalog.items():
        items.sort(
            key=lambda x: (
                0 if (x.get("reimb") and any(r["free"] for r in x["reimb"])) else (1 if x.get("reimb") else 2),
                form_order.get(x["form_group"], 9),
                re.sub(r"\s+\d+.*$", "", x["brand"]).strip().lower(),
                dosage_num(x["dosage"]),
            )
        )

    total_prods = sum(len(v) for v in catalog.values())
    print(f"  -> Отобрано зарегистрированных препаратов (ДРЛЗ): {total_prods} по {len(catalog)} МНН", flush=True)
    return dict(catalog), {k: sorted(v) for k, v in auto_brands.items()}, drlz_date


def build_dataset() -> dict:
    ctx = get_pbi_context()
    nhsu_updated = fetch_nhsu_updated_at(ctx)
    pharmacies_map = fetch_nhsu_pharmacies(ctx)
    dls_map, dls_date = fetch_dls_licenses()

    # Собираем все МНН, встречающиеся в базе НСЗУ
    all_inns_set: set[str] = set()
    for item in pharmacies_map.values():
        all_inns_set.update(item["inn_stats"].keys())

    reimb_by_reg, reimb_date = fetch_reimbursement_opioids(all_inns_set)
    drug_catalog, auto_brands, drlz_date = fetch_drlz_catalog(all_inns_set, reimb_by_reg)

    items = []
    all_inns_counter: dict[str, int] = defaultdict(int)
    oblasts_set: set[str] = set()

    for idx, item in enumerate(pharmacies_map.values(), start=1):
        edrpou_key = item["edrpou"].zfill(8) if item["edrpou"].isdigit() else ""
        lic = dls_map.get(edrpou_key)

        last_iso = ms_to_iso(item["last_date_ms"])

        # Сортируем МНН внутри аптеки по убыванию числа отпусков за 90 дней
        inn_stats_sorted = dict(
            sorted(
                item["inn_stats"].items(),
                key=lambda kv: (-kv[1]["cnt"], kv[0]),
            )
        )
        inns_sorted = list(inn_stats_sorted.keys())
        for inn in inns_sorted:
            all_inns_counter[inn] += 1

        if item["oblast"]:
            oblasts_set.add(item["oblast"])

        hours_str, open_weekend = format_working_hours(item["day_hours"])

        has_retail_psychotropic = "Наркотичні (психотропні) ЛЗ" in item["programs"]
        has_privileged = "Наркотичні та психотропні препарати на пільгових умовах" in item["programs"]
        has_opioids_palliative = "Біль та надання паліативної допомоги (опіоїди)" in item["programs"]
        has_cannabis = "Лікарські засоби на основі медичного канабісу" in item["programs"]

        rec = {
            "id": idx,
            "edrpou": item["edrpou"],
            "entity": item["entity"],
            "name": item["name"],
            "phone": item["phone"],
            "website": item["website"],
            "property_type": item["property_type"],
            "hours": hours_str,
            "open_weekend": open_weekend,
            "address": item["address"],
            "oblast": item["oblast"],
            "hromada": item["hromada"],
            "settlement": item["settlement"],
            "city": item["city"],
            "lat": round(item["lat"], 6) if item["lat"] is not None else None,
            "lng": round(item["lng"], 6) if item["lng"] is not None else None,
            "programs": item["programs"],
            "flags": {
                "retail": has_retail_psychotropic,
                "privileged": has_privileged,
                "palliative": has_opioids_palliative,
                "cannabis": has_cannabis,
            },
            "cnt90": item["cnt90"],
            "cnt90_retail": item["cnt90_retail"],
            "last_date": last_iso,
            "active": item["cnt90"] > 0,
            "inns": inns_sorted,
            "inn_stats": inn_stats_sorted,
            "license": {
                "issue": lic["issue"],
                "exp": lic["exp"],
                "manufacturing": lic["has_manufacturing"],
            }
            if lic
            else None,
        }
        items.append(rec)

    items.sort(key=lambda x: (not x["flags"]["retail"], not x["active"], -x["cnt90"], x["oblast"], x["city"]))

    # Объединяем ручные синонимы + реальные бренды из ДРЛЗ
    top_inns = []
    for k, v in sorted(all_inns_counter.items(), key=lambda kv: (-kv[1], kv[0])):
        if v <= 0:
            continue
        merged_syns: list[str] = []
        seen_syn: set[str] = set()
        for s in list(INN_SYNONYMS.get(k, [])) + list(auto_brands.get(k, [])):
            sl = s.strip().lower()
            if sl and sl != k and sl not in seen_syn:
                seen_syn.add(sl)
                merged_syns.append(sl)
        has_reimb = any(bool(p.get("reimb")) for p in drug_catalog.get(k, []))
        top_inns.append({
            "inn": k,
            "count": v,
            "synonyms": merged_syns,
            "has_reimb": has_reimb,
        })

    if not nhsu_updated:
        max_iso = max((x["last_date"] for x in items if x["last_date"]), default="")
        if max_iso:
            y, m_str, d_str = max_iso.split("-")
            nhsu_updated = f"{d_str}.{m_str}.{y}"

    return {
        "meta": {
            "generated_at": dt.datetime.now(tz=dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "nhsu_updated_at": nhsu_updated,
            "dls_updated_at": dls_date,
            "drlz_updated_at": drlz_date,
            "reimb_updated_at": reimb_date,
            "total_pharmacies": len(items),
            "retail_controlled_count": sum(1 for x in items if x["flags"]["retail"]),
            "active_retail_count": sum(1 for x in items if x["flags"]["retail"] and x["active"]),
            "hours_coverage": sum(1 for x in items if x["hours"]),
            "oblasts": sorted(oblasts_set),
            "inns": top_inns,
            "drug_catalog": drug_catalog,
        },
        "pharmacies": items,
    }


def main() -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    dataset = build_dataset()
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(dataset, f, ensure_ascii=False, separators=(",", ":"))
    size_kb = OUTPUT_JSON.stat().st_size / 1024
    m = dataset["meta"]
    print(
        f"\nГотово! Сохранено в {OUTPUT_JSON} ({size_kb:.1f} КБ)\n"
        f"Всего аптек (все контролируемые программы): {m['total_pharmacies']}\n"
        f"С розничной программой «Наркотичні (психотропні) ЛЗ»: {m['retail_controlled_count']} "
        f"(активно отпускают за 90 дн.: {m['active_retail_count']})\n"
        f"С графиком работы: {m['hours_coverage']}/{m['total_pharmacies']}\n"
        f"Областей: {len(m['oblasts'])}, МНН: {len(m['inns'])}, "
        f"Препаратов ДРЛЗ: {sum(len(v) for v in m['drug_catalog'].values())}\n"
        f"Даты: НСЗУ {m['nhsu_updated_at']} | ДЛС {m['dls_updated_at']} | "
        f"ДРЛЗ {m['drlz_updated_at']} | Реімбурсація {m['reimb_updated_at']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
