#!/usr/bin/env python3
"""
Bo chay kiem thu tu dong cho Mock API (TV3).
Doc cac kich ban JSON trong docs/03_tv3_realtime_alerting/test_scenarios/ va chay that tren server.

Cach dung:
  python test_api.py                 # chay tat ca kich ban (tu khoi dong server neu chua co)
  python test_api.py TC-03 TC-04     # chi chay mot so kich ban
  python test_api.py --url http://localhost:8000   # chay tren server dang chay san

LUU Y: ket qua chi chung minh LOGIC (chong trung, bo ban tin cu, thu hoi, ha muc, khong mat su kien).
Cac so do do tre chi mang tinh tham khao, khong thay the do tren Kafka that.
"""
import glob
import http.client
import json
import os
import random
import sys
import threading
import time
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
SCEN_DIR = os.path.normpath(os.path.join(HERE, "..", "docs", "03_tv3_realtime_alerting", "test_scenarios"))

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


# ------------------------------------------------------------------ HTTP
class Client:
    def __init__(self, base):
        u = urlparse(base)
        self.host, self.port = u.hostname, u.port or 80
        self.conn = None

    def call(self, method, path, body=None):
        data = None if body is None else json.dumps(body).encode("utf-8")
        hdr = {"Content-Type": "application/json"} if data is not None else {}
        for attempt in (1, 2):
            try:
                if self.conn is None:
                    self.conn = http.client.HTTPConnection(self.host, self.port, timeout=30)
                self.conn.request(method, path, body=data, headers=hdr)
                r = self.conn.getresponse()
                raw = r.read()
                return r.status, (json.loads(raw.decode("utf-8")) if raw else None)
            except (http.client.HTTPException, OSError):
                self.conn = None
                if attempt == 2:
                    raise


def ensure_server(base, spawn=True):
    c = Client(base)
    try:
        c.call("GET", "/health")
        return None
    except OSError:
        if not spawn:
            raise SystemExit("Khong ket noi duoc " + base)
    sys.path.insert(0, HERE)
    import server
    srv = server.make_server(urlparse(base).port or 8000)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    time.sleep(0.2)
    print("[i] Khong thay server, da tu khoi dong server tam o %s" % base)
    return srv


# ------------------------------------------------------------------ so khop
def subset(exp, act, path="json"):
    """Tra ve danh sach loi; rong nghia la khop theo kieu tap con."""
    errs = []
    if isinstance(exp, dict):
        if not isinstance(act, dict):
            return ["%s: can object, nhan %r" % (path, act)]
        for k, v in exp.items():
            if k not in act:
                errs.append("%s.%s: thieu truong" % (path, k))
            else:
                errs += subset(v, act[k], "%s.%s" % (path, k))
    elif isinstance(exp, list):
        if not isinstance(act, list):
            return ["%s: can list, nhan %r" % (path, act)]
        for i, item in enumerate(exp):
            if not any(not subset(item, a, path) for a in act):
                errs.append("%s[%d]: khong co phan tu nao khop %r" % (path, i, item))
    elif exp != act:
        errs.append("%s: mong doi %r, nhan %r" % (path, exp, act))
    return errs


def check_response(exp, status, js):
    errs = []
    if "http_status" in exp and status != exp["http_status"]:
        errs.append("http_status: mong doi %s, nhan %s" % (exp["http_status"], status))
    j = dict(exp.get("json", {}))
    sub = j.pop("error_contains", None)
    if sub is not None and sub not in str((js or {}).get("error", "")):
        errs.append("error khong chua %r (nhan %r)" % (sub, (js or {}).get("error")))
    if j:
        errs += subset(j, js)
    return errs


def check_alerts(exp, js):
    errs = []
    al = js.get("alerts", [])
    for k in ("alerts_count", "alerts_active_count", "alerts_revoked_count"):
        if k in exp and js.get(k) != exp[k]:
            errs.append("%s: mong doi %s, nhan %s" % (k, exp[k], js.get(k)))
    if "alerts_contain" in exp:
        errs += subset(exp["alerts_contain"], al, "alerts")
    if "all_alerts_match" in exp:
        bad = [a["alert_id"] for a in al if subset(exp["all_alerts_match"], a)]
        if bad:
            errs.append("%d alert khong khop %r (vd %s)" % (len(bad), exp["all_alerts_match"], bad[:3]))
    if "duplicate_alert_keys" in exp:
        keys = [a["alert_key"] for a in al if a["status"] == "ACTIVE"]
        dup = len(keys) - len(set(keys))
        if dup != exp["duplicate_alert_keys"]:
            errs.append("duplicate_alert_keys: mong doi %s, nhan %s" % (exp["duplicate_alert_keys"], dup))
    if "latency_seconds_max" in exp:
        over = [a["latency_seconds"] for a in al if a.get("latency_seconds", 0) > exp["latency_seconds_max"]]
        if over:
            errs.append("co alert vuot latency_seconds_max=%s" % exp["latency_seconds_max"])
    if exp.get("latency_seconds_recorded") and any(a.get("latency_seconds") is None for a in al):
        errs.append("co alert thieu latency_seconds")
    if "dlq_count" in exp and js.get("dlq_count") != exp["dlq_count"]:
        errs.append("dlq_count: mong doi %s, nhan %s" % (exp["dlq_count"], js.get("dlq_count")))
    if "dlq_event_ids" in exp and sorted(js.get("dlq_event_ids", [])) != sorted(exp["dlq_event_ids"]):
        errs.append("dlq_event_ids: mong doi %s, nhan %s" % (exp["dlq_event_ids"], js.get("dlq_event_ids")))
    return errs


# ------------------------------------------------------------------ bo sinh ban tin hang loat
def generate(gen):
    rnd = random.Random(gen["seed"])
    n, dups = gen["distinct_events"], gen["duplicate_messages"]
    start, cid = gen["student_id_start"], gen["course_id"]
    pinned = {int(e["student_id"]) - start: e for e in gen.get("pinned_events", [])}
    violators = {i for i, e in pinned.items() if e["score"] < 3.0}
    pool = [i for i in range(n) if i not in pinned]
    violators |= set(rnd.sample(pool, gen["violating_students"] - len(violators)))
    events = []
    for i in range(n):
        if i in pinned:
            events.append(dict(pinned[i]))
            continue
        lo, hi = gen["violation_score_range"] if i in violators else gen["other_score_range"]
        events.append({"event_id": "EVT-B%05d" % i, "event_type": "GRADE_SUBMITTED", "student_id": str(start + i),
                       "course_id": cid, "score": round(rnd.uniform(lo, hi), 1), "version": 1})
    keyed = [(float(i), e) for i, e in enumerate(events)]
    for i in rnd.sample(range(n), dups):                 # ban gui lai luon den SAU ban goc
        keyed.append((i + rnd.uniform(0.5, 400.0), dict(events[i])))
    keyed.sort(key=lambda x: x[0])
    return [e for _, e in keyed]


def run_bulk(cli, gen, exp):
    msgs = generate(gen)
    lost = dup_blocked = 0
    t0 = time.time()
    for m in msgs:
        try:
            st, js = cli.call("POST", "/api/v1/stream/grades", m)
        except OSError:
            lost += 1
            continue
        if st != 200:
            lost += 1
        elif js.get("is_duplicate"):
            dup_blocked += 1
    secs = time.time() - t0
    got = {"messages_sent": len(msgs), "duplicates_blocked": dup_blocked, "events_lost": lost}
    errs = ["%s: mong doi %s, nhan %s" % (k, v, got.get(k)) for k, v in exp.items() if got.get(k) != v]
    return errs, "gui %d ban tin trong %.1f s (%.0f ban tin/giay)" % (len(msgs), secs, len(msgs) / max(secs, 1e-9))


def pct(vals, p):
    vals = sorted(vals)
    return vals[min(len(vals) - 1, int(round(p / 100.0 * (len(vals) - 1))))] if vals else 0.0


# ------------------------------------------------------------------ chay kich ban
def run_steps(cli, sc, log):
    fails = 0
    for st in sc["steps"]:
        req, exp = st["request"], st["expect"]
        times = st.get("repeat", 1)
        for _ in range(times):
            if req.get("bulk_from_generator"):
                errs, info = run_bulk(cli, sc["generator"], exp)
                log("    %s %s -> %s" % (st["id"], st["note"], info))
            else:
                path = req["path"]
                if "{alert_id}" in path:                       # dung Alert moi nhat lam muc tieu
                    _, al = cli.call("GET", "/api/v1/alerts")
                    path = path.replace("{alert_id}", al["alerts"][-1]["alert_id"])
                code, js = cli.call(req["method"], path, req.get("body"))
                errs = check_response(exp, code, js)
                if req["method"] == "GET" and js is not None:
                    errs += check_alerts(exp, js)
            if errs:
                fails += 1
                log("    [LOI] %s %s" % (st["id"], st["note"]))
                for e in errs:
                    log("          - " + e)
            elif not req.get("bulk_from_generator"):
                log("    [ok ] %s %s" % (st["id"], st["note"]))
            else:
                log("    [ok ] %s" % st["id"])
    return fails


def run_cases(cli, sc, log):
    fails = 0
    for c in sc["cases"]:
        cli.call("POST", "/api/v1/reset")
        errs = []
        for item in c["setup"]:
            if "endpoint" in item:
                ep = item["endpoint"]
                if "{alert_id}" in ep:
                    _, al = cli.call("GET", "/api/v1/alerts")
                    ep = ep.replace("{alert_id}", al["alerts"][-1]["alert_id"])
                cli.call(item.get("method", "POST"), ep, item.get("body"))
            else:
                cli.call("POST", "/api/v1/stream/grades", item)
        exp = c["expect_after_correction"]
        if "before" in exp:
            _, al = cli.call("GET", "/api/v1/alerts")
            errs += ["truoc khi sua: " + e for e in subset(exp["before"], al["alerts"][-1] if al["alerts"] else {}, "alert")]
        code, resp = cli.call("POST", "/api/v1/stream/grades", c["correction"])
        if code != 200:
            errs.append("POST sua diem tra ve %s" % code)
        if "response" in exp:
            errs += subset(exp["response"], resp, "response")
        _, al = cli.call("GET", "/api/v1/alerts")
        if "alerts_count" in exp and al["alerts_count"] != exp["alerts_count"]:
            errs.append("alerts_count: mong doi %s, nhan %s" % (exp["alerts_count"], al["alerts_count"]))
        if "alert" in exp:
            errs += subset(exp["alert"], al["alerts"][-1] if al["alerts"] else {}, "alert")
        if "audit_entries_min" in exp and len(al["audit_entries"]) < exp["audit_entries_min"]:
            errs.append("audit_entries: mong doi >= %s, nhan %s" % (exp["audit_entries_min"], len(al["audit_entries"])))
        if errs:
            fails += 1
            log("    [LOI] case %s: %s" % (c["case"], c["title"]))
            for e in errs:
                log("          - " + e)
        else:
            log("    [ok ] case %s: %s" % (c["case"], c["title"]))
    return fails


def main(argv):
    base, wanted = "http://localhost:8000", []
    i = 0
    while i < len(argv):
        if argv[i] == "--url":
            base = argv[i + 1]; i += 2
        else:
            wanted.append(argv[i]); i += 1
    srv = ensure_server(base)
    cli = Client(base)
    files = sorted(glob.glob(os.path.join(SCEN_DIR, "*.json")))
    if not files:
        raise SystemExit("Khong thay kich ban trong " + SCEN_DIR)
    results = []
    for f in files:
        sc = json.load(open(f, encoding="utf-8"))
        if wanted and sc["scenario_id"] not in wanted:
            continue
        print("\n== %s: %s  (%s)" % (sc["scenario_id"], sc["name"], ", ".join(sc["traceability"]["req"])))
        cli.call("POST", "/api/v1/reset")
        t0 = time.time()
        fails = run_cases(cli, sc, print) if "cases" in sc else run_steps(cli, sc, print)
        if "informational_metrics" in sc or sc["scenario_id"] == "ADR02-7":
            _, al = cli.call("GET", "/api/v1/alerts")
            lat = [a["latency_seconds"] for a in al["alerts"] if a.get("latency_seconds") is not None]
            if lat:
                th = sc.get("informational_metrics", {})
                print("    [tham khao] do tre tren Mock API: p50=%.4fs p95=%.4fs p99=%.4fs (nguong p95<=%ss, p99<=%ss) - chi la mo phong, khong phai do tren Kafka that"
                      % (pct(lat, 50), pct(lat, 95), pct(lat, 99), th.get("latency_p95_seconds_max", 5), th.get("latency_p99_seconds_max", 30)))
        results.append((sc["scenario_id"], sc["name"], fails, time.time() - t0))
    print("\n" + "=" * 78)
    print("%-10s %-50s %-8s %s" % ("Ma", "Kich ban", "Ket qua", "Thoi gian"))
    for sid, name, fails, secs in results:
        print("%-10s %-50s %-8s %.2fs" % (sid, name[:50], "PASS" if not fails else "FAIL(%d)" % fails, secs))
    bad = sum(1 for r in results if r[2])
    print("=" * 78)
    print("TONG: %d/%d kich ban dat" % (len(results) - bad, len(results)))
    if srv:
        srv.shutdown()
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))