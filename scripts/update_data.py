#!/usr/bin/env python3
"""
Синхронизирует актуальную базу аптек Украины с лицензией на оборот
наркотических и психотропных лекарственных средств из двух официальных источников:
1. НСЗУ (Електронна карта місць відпуску за е-Рецептом — публичный датасет Power BI)
2. Держлікслужба / Укрфармагентство (Ліцензійний реєстр на data.gov.ua)

Зависимости: только стандартная библиотека Python 3.9+.
Запуск: python3 scripts/update_data.py
"""

from __future__ import annotations

import base64
import csv
import datetime as dt
import gzip
import io
import json
import os
import re
import sys
import urllib.request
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
    "лоразепам": ["лоразепам", "лорафен", "мерліт", "мерлит"],
    "фенобарбітал": ["фенобарбитал", "фенобарбітал", "люмінал", "люминал"],
    "трамадол": ["трамадол", "трамал", "трамадол-здоров'я"],
    "морфін": ["морфин", "морфін", "морфіну сульфат", "морфина сульфат"],
    "налбуфін": ["налбуфин", "налбуфін", "налбук"],
    "фентаніл": ["фентанил", "фентаніл", "дюрогезик", "дюрогезік", "матаріфен"],
    "бупренорфін": ["бупренорфин", "бупренорфін", "бупрен", "субутекс"],
    "метадон": ["метадон", "метадикт", "метадікт"],
    "метилфенідат": ["метилфенидат", "метилфенідат", "концерта", "медикинет", "медікінет", "риталін", "риталин"],
    "мідазолам": ["мидазолам", "мідазолам", "дормікум", "дормикум"],
    "оксикодон": ["оксикодон", "оксиконтин", "оксиконтін"],
    "кодеїн; морфін; носкапін; папаверин": ["омнопон", "кодеїн", "кодеин"],
}


def http_get(url: str, headers: dict[str, str] | None = None, timeout: int = 30) -> bytes:
    req_headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "*/*",
    }
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read()
        if resp.headers.get("Content-Encoding") == "gzip" or raw[:2] == b"\x1f\x8b":
            raw = gzip.decompress(raw)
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
    # Single-value card / measure response without C array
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

    for page in range(max_pages):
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


def fetch_nhsu_pharmacies(ctx: dict) -> dict[tuple, dict]:
    """
    Загружает все аптеки Украины, работающие с контролируемыми программами е-рецепта:
    - Наркотичні (психотропні) ЛЗ (платный отпуск)
    - Наркотичні та психотропні препарати на пільгових умовах
    - Біль та надання паліативної допомоги (опіоїди)
    - Лікарські засоби на основі медичного канабісу
    """
    where_controlled = [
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

    # 1. Загружаем все аптеки по каждой из контролируемых программ.
    # Мера DAX.packets (как в официальной таблице НСЗУ) отбирает строго отделения,
    # подключённые к выбранной программе, включая те, у которых 0 отпусков за 90 дней.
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
            entity, division, phone, address, oblast, hromada, settlement, lat, lng, packets, cnt90, last_date = row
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
                    "inns": [],
                }

            item = pharmacies[key]
            if prog not in item["programs"]:
                item["programs"].append(prog)
            if isinstance(cnt90, (int, float)):
                item["cnt90"] += int(cnt90)
                if prog == "Наркотичні (психотропні) ЛЗ":
                    item["cnt90_retail"] += int(cnt90)
            if isinstance(last_date, (int, float)):
                if item["last_date_ms"] is None or last_date > item["last_date_ms"]:
                    item["last_date_ms"] = int(last_date)

    # 2. Загружаем, какие именно МНН отпускались в каждой аптеке за последние 90 дней
    print("Загрузка данных по МНН (действующим веществам)...", flush=True)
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
        ],
        "Where": [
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
        ],
    }
    inn_rows = query_pbi(ctx, q_inn, count=500, max_pages=60)
    print(f"Получено связок (аптека × МНН): {len(inn_rows)}", flush=True)
    for entity, division, address, inn, cnt in inn_rows:
        if not inn or not cnt or cnt <= 0:
            continue
        key = (str(entity).strip(), str(division or "").strip(), str(address).strip())
        if key in pharmacies:
            inn_clean = str(inn).strip().lower()
            if inn_clean not in pharmacies[key]["inns"]:
                pharmacies[key]["inns"].append(inn_clean)

    return pharmacies


def fetch_dls_licenses() -> tuple[dict[str, dict], str]:
    """
    Загружает актуальный лицензионный реестр Укрфармагентства / Держлікслужби с data.gov.ua
    (или использует локальную копию, если доступна) и индексирует по коду ЄДРПОУ.
    """
    print("Загрузка лицензионного реестра Держлікслужби с data.gov.ua...", flush=True)
    pkg = json.loads(http_get(DLS_CKAN_PACKAGE_URL, timeout=30).decode("utf-8"))
    resources = pkg["result"]["resources"]
    csv_resources = [r for r in resources if str(r.get("format", "")).upper() == "CSV" and r.get("url")]
    if not csv_resources:
        raise RuntimeError("Не найден CSV-ресурс в наборе данных Держлікслужби")
    latest = csv_resources[-1]
    dls_date = str(latest.get("last_modified") or latest.get("created") or "")[:10]
    print(f"Ресурс ДЛС: {latest.get('name')} ({dls_date})", flush=True)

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

        # Берём самую свежую лицензию для данного ЄДРПОУ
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
    print(f"Проиндексировано лицензий на розничный отпуск: {len(by_edrpou)}", flush=True)
    return by_edrpou, dls_date


def build_dataset() -> dict:
    ctx = get_pbi_context()
    nhsu_updated = fetch_nhsu_updated_at(ctx)
    pharmacies_map = fetch_nhsu_pharmacies(ctx)
    dls_map, dls_date = fetch_dls_licenses()

    items = []
    all_inns_counter: dict[str, int] = defaultdict(int)
    oblasts_set: set[str] = set()

    for idx, item in enumerate(pharmacies_map.values(), start=1):
        edrpou_key = item["edrpou"].zfill(8) if item["edrpou"].isdigit() else ""
        lic = dls_map.get(edrpou_key)

        last_iso = None
        if item["last_date_ms"]:
            last_iso = dt.datetime.fromtimestamp(item["last_date_ms"] / 1000, tz=dt.timezone.utc).strftime("%Y-%m-%d")

        inns_sorted = sorted(item["inns"])
        for inn in inns_sorted:
            all_inns_counter[inn] += 1

        if item["oblast"]:
            oblasts_set.add(item["oblast"])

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
            "license": {
                "issue": lic["issue"],
                "exp": lic["exp"],
                "manufacturing": lic["has_manufacturing"],
            }
            if lic
            else None,
        }
        items.append(rec)

    # Сортируем: сначала активные с розничной программой, далее по объёму отпуска
    items.sort(key=lambda x: (not x["flags"]["retail"], not x["active"], -x["cnt90"], x["oblast"], x["city"]))

    # Топ действующих веществ (отсортировано по числу аптек)
    top_inns = [
        {"inn": k, "count": v, "synonyms": INN_SYNONYMS.get(k, [])}
        for k, v in sorted(all_inns_counter.items(), key=lambda kv: (-kv[1], kv[0]))
        if v > 0
    ]

    # Если таблица updated не вернула значение, берём самую свежую дату отпуска рецепта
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
            "total_pharmacies": len(items),
            "retail_controlled_count": sum(1 for x in items if x["flags"]["retail"]),
            "active_retail_count": sum(1 for x in items if x["flags"]["retail"] and x["active"]),
            "oblasts": sorted(oblasts_set),
            "inns": top_inns,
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
        f"(из них активно отпускают за 90 дн.: {m['active_retail_count']})\n"
        f"Областей: {len(m['oblasts'])}, МНН в базе: {len(m['inns'])}\n"
        f"Дата НСЗУ: {m['nhsu_updated_at']} | Дата ДЛС: {m['dls_updated_at']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
