#!/usr/bin/env python3
"""지표 수집기 — indicators.json에 적힌 지표를 원천에서 받아 data/market.json을 만든다.

GitHub Actions(.github/workflows/market.yml)가 평일 06:20(KST)과 indicators.json이 바뀔 때 실행하고, 결과를 커밋한다.
값은 Claude가 옮겨 적지 않는다. Claude는 indicators.json(어디서 받을지)만 고친다.

사용법
  python3 kit/scripts/market.py            수집해 data/market.json 저장
  python3 kit/scripts/market.py --dry      저장하지 않고 최근 값만 출력

indicators.json = {indicators:[{id,label,group,unit,decimals,change,source,note?,fetch,lo?,hi?,jump?,jump_pct?}], sources:{원천이름: 주소}}
  fetch.type = 'ecos'  : {table, item, cycle:'D'|'M'}  한국은행 ECOS 통계표·항목 코드 (환경변수 ECOS_KEY 없으면 시험용 키 sample로 10건씩)
  fetch.type = 'yahoo' : {symbol}                    Yahoo Finance 일별 종가 (예: ^KS11, KRW=X, CL=F)
검사: 값 범위(lo~hi), 하루 변동 한도(jump: 값 차이, jump_pct: %). 어긋나면 그 지표만 이전 값을 유지한다.
문제가 하나라도 있으면 파일은 저장하고 종료 코드 1 → GitHub가 저장소 주인에게 실패 메일을 보낸다.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KST = timezone(timedelta(hours=9))
KEEP_DAYS = 400
UA = {"User-Agent": "Mozilla/5.0 (team-daily market collector)"}


def get_json(url: str, tries: int = 3) -> dict:
    last = None
    for a in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # ECOS가 가끔 연결을 끊는다 → 쉬었다가 다시
            last = e
            time.sleep(1.5 * (a + 1))
    raise RuntimeError(f"연결 실패: {last}")


def shift(iso: str, n: int) -> str:
    return (date.fromisoformat(iso) + timedelta(days=n)).isoformat()


def ecos(f: dict, start: str, end: str) -> list:
    key = os.environ.get("ECOS_KEY", "").strip() or "sample"
    cyc = f.get("cycle", "D")
    fmt = (lambda s: s[:4] + s[5:7]) if cyc == "M" else (lambda s: s.replace("-", ""))
    if key == "sample":                      # 시험용 키는 한 번에 10건 → 기간을 나눠 받는다
        step, windows, s = (300 if cyc == "M" else 13), [], start
        while s <= end:
            e = shift(s, step)
            windows.append((s, min(e, end)))
            s = shift(s, step + 1)
    else:
        windows = [(start, end)]
    n = 10 if key == "sample" else 1000
    out = []
    for a, b in windows:
        url = "/".join(["https://ecos.bok.or.kr/api/StatisticSearch", urllib.parse.quote(key), "json/kr/1", str(n),
                        f["table"], cyc, fmt(a), fmt(b), f["item"]])
        j = get_json(url)
        if "StatisticSearch" not in j:
            res = j.get("RESULT", {})
            if res.get("CODE") == "INFO-200":    # 해당 기간 자료 없음(휴일 등)
                continue
            raise RuntimeError(f"ECOS {res.get('CODE', '')} {res.get('MESSAGE', '')}")
        ss = j["StatisticSearch"]
        if ss.get("list_total_count", 0) > len(ss.get("row", [])):
            raise RuntimeError("ECOS 건수 초과(인증키 필요)")
        for x in ss.get("row", []):
            t = str(x["TIME"])
            iso = f"{t[:4]}-{t[4:6]}-01" if len(t) == 6 else f"{t[:4]}-{t[4:6]}-{t[6:8]}"
            try:
                out.append([iso, float(str(x["DATA_VALUE"]).replace(",", ""))])
            except ValueError:
                pass
        if key == "sample":
            time.sleep(0.2)
    return out


def yahoo(symbol: str, start: str) -> list:
    p1 = int(datetime.fromisoformat(start + "T00:00:00+00:00").timestamp())
    p2 = int(time.time())
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(symbol)}"
           f"?interval=1d&period1={p1}&period2={p2}")
    res = (get_json(url).get("chart") or {}).get("result")
    if not res or not res[0].get("timestamp"):
        raise RuntimeError("Yahoo 자료 없음")
    r = res[0]
    try:
        from zoneinfo import ZoneInfo
        tz = ZoneInfo((r.get("meta") or {}).get("exchangeTimezoneName") or "UTC")
    except Exception:
        tz = timezone.utc
    close = r["indicators"]["quote"][0]["close"]
    now = time.time()
    out = []
    for ts, c in zip(r["timestamp"], close):
        if c is None or ts + 7 * 3600 > now:  # 장중 값 제외: 개장 후 7시간이 지난(마감된) 날만
            continue
        out.append([datetime.fromtimestamp(ts, tz).date().isoformat(), round(c, 4)])
    return out


def fetch(d: dict, start: str, end: str) -> list:
    f = d.get("fetch") or {}
    if f.get("type") == "ecos":
        return ecos(f, start, end)
    if f.get("type") == "yahoo":
        return yahoo(f["symbol"], start)
    raise RuntimeError(f"알 수 없는 원천 종류: {f.get('type')}")


def merge(prev: list, fresh: list, today: str) -> list:
    by = {p[0]: p[1] for p in prev}
    by.update({p[0]: p[1] for p in fresh})
    cut = shift(today, -KEEP_DAYS)
    return [[k, by[k]] for k in sorted(by) if cut <= k <= today]


def check(d: dict, s: list) -> str:
    for i, (day, v) in enumerate(s):
        if not isinstance(v, (int, float)):
            return f"숫자가 아닌 값 {day}"
        if (d.get("lo") is not None and v < d["lo"]) or (d.get("hi") is not None and v > d["hi"]):
            return f"범위를 벗어난 값 {day} {v}"
        if i:
            p = s[i - 1][1]
            if d.get("jump") is not None and abs(v - p) > d["jump"]:
                return f"하루 변동 한도 초과 {day} {p}→{v}"
            if d.get("jump_pct") is not None and p and abs(v / p - 1) * 100 > d["jump_pct"]:
                return f"하루 변동 한도 초과 {day} {p}→{v}"
    return ""


def main() -> int:
    dry = "--dry" in sys.argv
    cfg = json.loads((ROOT / "indicators.json").read_text(encoding="utf-8"))
    cur_path = ROOT / "data" / "market.json"
    cur = json.loads(cur_path.read_text(encoding="utf-8")) if cur_path.exists() else {"indicators": []}
    old = {i["id"]: i.get("series") or [] for i in cur.get("indicators", [])}
    if not cfg.get("indicators") and not old:
        print("indicators.json에 지표가 없어 수집하지 않습니다.")
        return 0
    today = datetime.now(KST).date().isoformat()
    errors, out = [], []
    for d in cfg.get("indicators", []):
        prev = old.get(d["id"], [])
        start = shift(prev[-1][0], -20) if prev else shift(today, -370)
        try:
            fresh = fetch(d, start, today)
        except Exception as e:
            fresh = []
            errors.append(f"{d['label']}: {str(e)[:100]}")
        merged = merge(prev, fresh, today)
        bad = check(d, merged)
        series = prev if bad else merged
        if bad:
            errors.append(f"{d['label']}: {bad}")
        item = {"id": d["id"], "label": d["label"], "group": d.get("group", ""), "unit": d.get("unit", ""),
                "decimals": 2 if d.get("decimals") is None else d["decimals"], "change": d.get("change", "pct"),
                "source": d.get("source", ""), "series": series}
        if d.get("note"):
            item["note"] = d["note"]
        out.append(item)
        print(f"{d['id']} = {' '.join(map(str, series[-1])) if series else '없음'} ({len(series)}일)")
    mk = {"schema": "ax-market/1", "updated_at": datetime.now(KST).isoformat(timespec="seconds"),
          "indicators": out, "sources": cfg.get("sources", {})}
    if not dry:
        cur_path.write_text(json.dumps(mk, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    for e in errors:
        print("문제:", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
