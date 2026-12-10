"""공통 유틸: 캐시가 있는 HTTP 조회, CSV 쓰기, 출처 스탬프.

모든 수집 스크립트는 이 모듈을 통해서만 네트워크를 쓴다.
원응답은 data/raw_cache/ 에 저장해 저장소와 함께 커밋한다.
채점 시점에 외부 API가 죽어도 캐시로 재현된다.
"""
from __future__ import annotations

import csv
import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
CACHE = DATA / "raw_cache"
CACHE.mkdir(parents=True, exist_ok=True)

# 모든 행에 기록하는 조회일. 재수집 시에도 캐시가 쓰이면 원래 날짜를 유지한다.
RETRIEVED = date.today().isoformat()

UA = "duksung-datamining-final-project/1.0 (educational coursework; public APIs only)"


def _load_env() -> dict[str, str]:
    """저장소 루트의 .env 를 읽는다. 없으면 환경변수를 쓴다. 키는 커밋하지 않는다."""
    import os
    env = {}
    p = ROOT / ".env"
    if p.exists():
        for line in p.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, _, v = line.partition("=")
            env[k.strip()] = v.strip().strip('"').strip("'")
    for k in ("OPENFDA_API_KEY", "UPSTAGE_API_KEY"):
        if not env.get(k) and os.environ.get(k):
            env[k] = os.environ[k]
    return env


ENV = _load_env()


def with_key(url: str) -> str:
    """openFDA 요청에만 api_key 를 붙인다. 키가 없으면 그대로 둔다."""
    key = ENV.get("OPENFDA_API_KEY", "")
    if not key or "api.fda.gov" not in url:
        return url
    return url + ("&" if "?" in url else "?") + "api_key=" + key


def _key(url: str, body: str | None) -> str:
    h = hashlib.sha256((url + "||" + (body or "")).encode("utf-8")).hexdigest()[:40]
    return h


def fetch(url: str, *, body: dict | None = None, headers: dict | None = None,
          parse: str = "json", pause: float = 0.25, retries: int = 3,
          tag: str = "") -> tuple[object, str]:
    """URL을 조회하고 (파싱결과, 조회일)을 돌려준다.

    캐시에 있으면 네트워크를 쓰지 않고 캐시의 조회일을 그대로 돌려준다.
    parse: 'json' | 'text'
    body가 있으면 POST(JSON).
    """
    raw_body = json.dumps(body) if body is not None else None
    cpath = CACHE / f"{tag + '_' if tag else ''}{_key(url, raw_body)}.json"

    if cpath.exists():
        rec = json.loads(cpath.read_text(encoding="utf-8"))
        payload = rec["payload"]
        if parse == "json" and isinstance(payload, str):
            payload = json.loads(payload)
        return payload, rec["retrieved"]

    hdrs = {"User-Agent": UA}
    if body is not None:
        hdrs["Content-Type"] = "application/json"
    if headers:
        hdrs.update(headers)

    last = None
    for attempt in range(retries):
        try:
            # 캐시 키와 저장되는 url 은 키가 없는 쪽을 쓴다.
            # API 키가 raw_cache 파일에 들어가 커밋되는 일을 막는다.
            req = urllib.request.Request(
                with_key(url), data=raw_body.encode("utf-8") if raw_body else None, headers=hdrs
            )
            with urllib.request.urlopen(req, timeout=60) as r:
                text = r.read().decode("utf-8", "replace")
            break
        except urllib.error.HTTPError as e:
            # 404는 '해당 없음'이라는 정보이므로 캐시에 남긴다.
            if e.code in (404, 400):
                text = ""
                last = e
                break
            last = e
            time.sleep(1.5 * (attempt + 1))
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(1.5 * (attempt + 1))
    else:
        raise RuntimeError(f"fetch failed: {url} :: {last!r}")

    payload: object
    if parse == "json":
        try:
            payload = json.loads(text) if text else None
        except json.JSONDecodeError:
            payload = None
    else:
        payload = text

    cpath.write_text(
        json.dumps({"url": url, "body": body, "retrieved": RETRIEVED, "payload": payload},
                   ensure_ascii=False),
        encoding="utf-8",
    )
    time.sleep(pause)
    return payload, RETRIEVED


def write_csv(path: Path, rows: list[dict], fieldnames: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        fieldnames = fieldnames or ["empty"]
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            csv.DictWriter(f, fieldnames=fieldnames).writeheader()
        print(f"  wrote {path.relative_to(ROOT)}  (0 rows)")
        return
    fieldnames = fieldnames or list(rows[0].keys())
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print(f"  wrote {path.relative_to(ROOT)}  ({len(rows)} rows)")


def read_csv(path: Path) -> list[dict]:
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def q(s: str) -> str:
    return urllib.parse.quote(str(s), safe="")
