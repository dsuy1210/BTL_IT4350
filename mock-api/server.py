#!/usr/bin/env python3
"""
Mock API Server - Fast Alerting & Exception Engine (Bien the B) - TV3, IT4350.

Chi dung thu vien chuan cua Python 3 (khong can pip install).
Gia lap:
  SVC-02 Stream Ingestion Gateway : nhan Grade Event / LMS Activity Log, kiem tra schema, chong trung (event_id).
  SVC-03 Student 360 Profile      : giu diem moi nhat (theo version) cua tung sinh vien.
  SVC-04 Fast Alerting Engine     : danh gia luat BR-01..BR-04 trong bo nho, thu hoi / ha muc khi sua diem.

Chay:  python server.py            (mac dinh cong 8000, doi bang bien moi truong PORT)

LUU Y: day la mo phong LOGIC trong mot tien trinh, khong do duoc hieu nang cua Kafka / Kafka Streams that.
"""
import json
import os
import re
import socket
import sys
import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8000"))
POOR_SCORE = 3.0          # BR-01: diem < 3.0
NEAR_SCORE = 4.0          # BR-04: 3.0 <= diem < 4.0
INACTIVE_DAYS = 14        # BR-02: khong hoat dong LMS > 14 ngay
IDEMPOTENCY_TTL = 7 * 86400   # khoa chong trung event_id giu 7 ngay (NFR-04)
EMAIL_WINDOW = 3600           # toi da 1 thu nhac / sinh vien / gio (NFR-07)
RULE_REFRESH = 60             # engine nap lai bang luat moi 60 giay (ADR-02 muc 5.2)
P99_WARN = 20.0               # canh bao van hanh khi p99 > 20 s (NFR-09)
LAG_WARN = 10                 # canh bao van hanh khi consumer lag > 10 (NFR-09)
GRADE_TYPES = ("GRADE_SUBMITTED", "GRADE_UPDATED")
# DO-03 Grade Event co exam_type: moi bai thi co bo dem version rieng, khoa (student_id, course_id, exam_type) (NFR-05)
EXAM_TYPES = ("QUIZ", "MIDTERM", "FINAL")
EXAM_LABEL = {"QUIZ": "kiểm tra", "MIDTERM": "giữa kỳ", "FINAL": "cuối kỳ"}
DEFAULT_EXAM = "MIDTERM"      # chi de tuong thich ban tin cu thieu exam_type; Grading System theo Hop dong chung luon gui exam_type
LMS_TYPES = ("LMS_ACTIVITY", "LMS_INACTIVITY")
LOCK = threading.RLock()
HERE = os.path.dirname(os.path.abspath(__file__))
UI_DIR = os.path.normpath(os.path.join(HERE, "..", "mock-ui"))
CONTENT_TYPES = {".html": "text/html; charset=utf-8", ".js": "application/javascript; charset=utf-8",
                 ".css": "text/css; charset=utf-8", ".json": "application/json; charset=utf-8",
                 ".png": "image/png", ".svg": "image/svg+xml", ".ico": "image/x-icon"}

# Kenh day su kien (Server-Sent Events): gia lap viec SVC-05 day Alert xuong trinh duyet qua WebSocket
EVENTS = []
EVENT_SEQ = 0
COND = threading.Condition()


def publish(kind, alert=None):
    global EVENT_SEQ
    with COND:
        EVENT_SEQ += 1
        EVENTS.append((EVENT_SEQ, kind, json.dumps({"type": kind, "alert": alert}, ensure_ascii=False)))
        if len(EVENTS) > 2000:
            del EVENTS[:500]
        COND.notify_all()


def now_iso():
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


class State:
    def __init__(self):
        self.reset()

    def reset(self):
        self.rules = {"poor": POOR_SCORE, "near": NEAR_SCORE, "inactive_days": INACTIVE_DAYS}
        self.rules_pending = None  # bang luat moi cho den khi het chu ky nap lai
        self.latencies = []        # do tre xu ly tung su kien (giay)
        self.redis = "UP"          # UP / DOWN: gia lap Redis (lop L1 va chi so hien tai) bi chet
        self.offset = 0.0          # dong ho ao (giay): de kiem thu "het han 7 ngay", "1 thu/gio", "vang 14 ngay"
        self.last_activity = {}    # student_id -> thoi diem hoat dong LMS cuoi (dong ho ao)
        self.notifications = []    # thu da gui (mo phong SMTP cua SVC-05)
        self.suppressed = 0        # thu nhac bi chan do gioi han 1 thu/gio
        self.last_email = {}       # student_id -> thoi diem thu nhac gan nhat
        self.seen = {}             # lop L1: event_id -> thoi diem het han
        self.grades = {}           # student_id -> {course_id: {score, version, ...}}
        self.lms = {}              # student_id -> so ngay khong hoat dong
        self.alerts = []           # theo thu tu tao
        self.last = {}             # student_id -> Alert gan nhat
        self.dlq = []
        self.audit = []
        self.engine = "RUNNING"
        self.backlog = []
        self.seq = 0
        self.stats = {"received": 0, "duplicates_blocked": 0, "processed": 0,
                      "stale_ignored": 0, "queued": 0, "rejected": 0}


S = State()


def vnow():
    """Thoi gian theo dong ho ao (thoi gian that + do lech do /admin/clock them vao)."""
    return time.time() + S.offset


# --------------------------------------------------------------------------- kiem tra schema
def _nonempty_str(v):
    return isinstance(v, str) and v.strip() != ""


def _iso_time(v):
    if not _nonempty_str(v):
        return False
    try:
        datetime.fromisoformat(v.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def validate_grade(b):
    """Kiem tra theo DO-03 cua Hop dong chung: event_id, student_id, course_id, exam_type, score, timestamp, version.
    event_type KHONG co trong DO-03 nen khong bat buoc (co thi phai hop le)."""
    if not isinstance(b, dict):
        return "body phai la JSON object"
    missing = [k for k in ("event_id", "student_id", "course_id", "score", "version") if k not in b]
    if missing:
        return "thieu truong bat buoc: " + ", ".join(missing)
    for k in ("event_id", "student_id", "course_id"):
        if not _nonempty_str(b[k]):
            return "%s phai la chuoi khong rong" % k
    if "event_type" in b and b["event_type"] not in GRADE_TYPES:
        return "event_type phai la mot trong %s" % ", ".join(GRADE_TYPES)
    if "exam_type" in b and b["exam_type"] not in EXAM_TYPES:
        return "exam_type phai la mot trong %s" % ", ".join(EXAM_TYPES)
    if "timestamp" in b and not _iso_time(b["timestamp"]):
        return "timestamp phai theo dinh dang ISO 8601"
    sc = b["score"]
    if isinstance(sc, bool) or not isinstance(sc, (int, float)) or not 0 <= sc <= 10:
        return "score phai la so tu 0 den 10"
    ver = b["version"]
    if isinstance(ver, bool) or not isinstance(ver, int) or ver < 1:
        return "version phai la so nguyen >= 1"
    return None


def validate_lms(b):
    if not isinstance(b, dict):
        return "body phai la JSON object"
    missing = [k for k in ("event_id", "event_type", "student_id") if k not in b]
    if missing:
        return "thieu truong bat buoc: " + ", ".join(missing)
    for k in ("event_id", "student_id"):
        if not _nonempty_str(b[k]):
            return "%s phai la chuoi khong rong" % k
    if b["event_type"] not in LMS_TYPES:
        return "event_type phai la mot trong %s" % ", ".join(LMS_TYPES)
    if b["event_type"] == "LMS_INACTIVITY":
        d = b.get("days_inactive")
        if isinstance(d, bool) or not isinstance(d, int) or d < 0:
            return "days_inactive phai la so nguyen >= 0"
    return None


def reject(body, reason, t0):
    S.stats["rejected"] += 1
    eid = body.get("event_id") if isinstance(body, dict) else None
    S.dlq.append({"event_id": eid, "reason": reason, "received_at": now_iso(), "payload": body, "replayed": False})
    return 400, {"error": reason, "sent_to_dlq": True}


# --------------------------------------------------------------------------- Fast Alerting Engine
def refresh_rules():
    """Engine nap lai bang luat sau moi RULE_REFRESH giay (dong ho ao), khong can trien khai lai."""
    p = S.rules_pending
    if p and vnow() >= p["apply_at"]:
        S.rules, S.rules_pending = p["rules"], None


def evaluate(sid):
    """Danh gia BR-01..BR-04 cho mot sinh vien. Tra ve None hoac (rule, severity, course_id, triggers, reason)."""
    refresh_rules()
    rl = S.rules
    exams = S.grades.get(sid, {})                                  # khoa (course_id, exam_type)
    br01 = sorted(k for k, g in exams.items() if g["score"] < rl["poor"])
    br04 = sorted(k for k, g in exams.items() if rl["poor"] <= g["score"] < rl["near"])
    days = S.lms.get(sid, 0)
    br02 = days > rl["inactive_days"] and S.redis == "UP"   # Redis chet: chi so hien tai khong doc duoc, tam hoan BR-02
    triggers = ["BR-01:%s:%s" % k for k in br01] + (["BR-02"] if br02 else []) + ["BR-04:%s:%s" % k for k in br04]
    if br01 and br02:
        rule, sev = "BR-03", "CRITICAL"
    elif br01:
        rule, sev = "BR-01", "WARNING"
    elif br02:
        rule, sev = "BR-02", "WARNING"
    elif br04:
        rule, sev = "BR-04", "INFO"
    else:
        return None
    parts = []
    for c, e in br01:
        parts.append("Điểm %s %s = %.1f (< %.1f)" % (c, EXAM_LABEL[e], exams[(c, e)]["score"], rl["poor"]))
    if br02:
        parts.append("vắng LMS %s ngày (> %s)" % (days, rl["inactive_days"]))
    for c, e in br04:
        parts.append("Điểm %s %s = %.1f (sát ngưỡng)" % (c, EXAM_LABEL[e], exams[(c, e)]["score"]))
    course = (br01 or br04 or [("*", None)])[0][0]
    return rule, sev, course, triggers, "; ".join(parts)


def _audit(sid, kind, detail, ev):
    S.audit.append({"at": now_iso(), "student_id": sid, "kind": kind, "detail": detail, "event_id": ev})


def reconcile(sid, t0, ev, correction):
    """So ket qua danh gia voi Alert hien co: tao moi / nang muc / ha muc / thu hoi."""
    out = {"alert_created": False, "alert_revoked": False, "alert_updated": False}
    desired = evaluate(sid)
    last = S.last.get(sid)
    active = last if last and last["status"] == "ACTIVE" else None

    if last and last["status"] == "RESOLVED" and correction:      # ADR-02 muc 5.4: giu RESOLVED, chi ghi audit
        _audit(sid, "CORRECTION_AFTER_RESOLVED", "Điểm được đính chính sau khi Alert đã RESOLVED", ev)
        out.update({"alert_id": last["alert_id"], "audit_logged": True})
        return out

    if last and last["status"] == "RESOLVED" and desired and _rank(desired[1]) <= _rank(last["severity"]):
        return out                                                  # Co van da xu ly: khong canh bao lai neu khong nang hon

    if desired is None:
        if active:
            active["status"] = "REVOKED"
            active["revoked_at"] = now_iso()
            active["revoke_latency_seconds"] = round(time.time() - t0, 4)
            active["history"].append({"at": now_iso(), "change": "REVOKED", "event_id": ev})
            publish("alert_revoked", active)
            notify(sid, active, "CORRECTION")
            out.update({"alert_revoked": True, "alert_id": active["alert_id"]})
        return out

    rule, sev, course, triggers, reason = desired
    if active is None:
        S.seq += 1
        a = {"alert_id": "ALT-%s-%03d" % (datetime.now().strftime("%Y%m%d"), S.seq),
             "alert_key": sid, "student_id": sid, "course_id": course, "rule": rule, "severity": sev,
             "status": "ACTIVE", "reason": reason, "trigger_reason": reason, "triggers": triggers, "source_event_id": ev,
             "created_at": now_iso(), "updated_at": now_iso(), "revoked_at": None,
             "latency_seconds": round(time.time() - t0, 4),
             "history": [{"at": now_iso(), "change": "CREATED", "rule": rule, "severity": sev, "event_id": ev}]}
        S.alerts.append(a)
        S.last[sid] = a
        publish("alert_created", a)
        notify(sid, a, "REMINDER")
        out.update({"alert_created": True, "alert_id": a["alert_id"], "severity": sev, "rule": rule})
        return out

    changed_level = (active["rule"], active["severity"]) != (rule, sev)
    if changed_level or active["triggers"] != triggers:
        if changed_level:
            move = "ESCALATED" if _rank(sev) > _rank(active["severity"]) else "DOWNGRADED"
            active["history"].append({"at": now_iso(), "change": move, "from": active["severity"],
                                      "to": sev, "rule": rule, "event_id": ev})
            out["alert_updated"] = True
            notify(sid, active, "REMINDER" if move == "ESCALATED" else "CORRECTION")
        active.update({"rule": rule, "severity": sev, "course_id": course, "triggers": triggers,
                       "reason": reason, "trigger_reason": reason, "updated_at": now_iso()})
        publish("alert_updated", active)
    out.update({"alert_id": active["alert_id"], "severity": active["severity"], "rule": active["rule"]})
    return out


def notify(sid, alert, kind):
    """Mo phong gui email. REMINDER (nhac) bi gioi han 1 thu/gio/sinh vien; CORRECTION (dinh chinh) khong bi gioi han."""
    now = vnow()
    if kind == "REMINDER":
        last = S.last_email.get(sid)
        if last is not None and now - last < EMAIL_WINDOW:
            S.suppressed += 1
            return False
        S.last_email[sid] = now
    S.notifications.append({"to": sid, "alert_id": alert["alert_id"], "type": kind, "severity": alert["severity"],
                            "sent_at": now_iso(),
                            "subject": ("Cảnh báo học vụ mới" if kind == "REMINDER" else "Đính chính cảnh báo học vụ")})
    return True


def _rank(sev):
    return {"INFO": 1, "WARNING": 2, "CRITICAL": 3}[sev]


def apply_grade(b, t0):
    sid, cid, ver = b["student_id"], b["course_id"], b["version"]
    key = (cid, b.get("exam_type", DEFAULT_EXAM))                 # version dem theo tung bai thi
    cur = S.grades.get(sid, {}).get(key)
    base = {"event_id": b["event_id"], "is_duplicate": False, "is_stale": False, "queued": False,
            "alert_created": False, "alert_revoked": False, "alert_updated": False}
    if cur and ver <= cur["version"]:                              # lop L2: bo ban tin cu / den muon
        S.stats["stale_ignored"] += 1
        base["is_stale"] = True
        return base
    S.grades.setdefault(sid, {})[key] = {"score": b["score"], "version": ver, "event_id": b["event_id"],
                                         "event_type": b.get("event_type") or ("GRADE_SUBMITTED" if ver == 1 else "GRADE_UPDATED"),
                                         "timestamp": b.get("timestamp"), "updated_at": now_iso()}
    S.stats["processed"] += 1
    base.update(reconcile(sid, t0, b["event_id"], correction=cur is not None))
    return base


def apply_lms(b, t0):
    sid = b["student_id"]
    days = b.get("days_inactive", 0) if b["event_type"] == "LMS_INACTIVITY" else 0
    S.lms[sid] = days
    S.last_activity[sid] = vnow() - days * 86400
    S.stats["processed"] += 1
    base = {"event_id": b["event_id"], "is_duplicate": False, "is_stale": False, "queued": False}
    base.update(reconcile(sid, t0, b["event_id"], correction=False))
    return base


# --------------------------------------------------------------------------- cong tiep nhan (SVC-02)
def ingest(body, kind, t0):
    err = validate_grade(body) if kind == "grade" else validate_lms(body)
    if err:
        return reject(body, err, t0)
    ev = body["event_id"]
    S.stats["received"] += 1
    if S.redis == "UP":                                            # Redis chet: bo qua L1 (fail-open), L2 / L3 van chan trung
        exp = S.seen.get(ev)
        if exp is not None and exp > vnow():                       # lop L1: chong trung (con han 7 ngay)
            S.stats["duplicates_blocked"] += 1
            return 200, {"event_id": ev, "is_duplicate": True, "is_stale": False, "queued": False,
                         "alert_created": False, "alert_revoked": False, "alert_updated": False}
        S.seen[ev] = vnow() + IDEMPOTENCY_TTL
    if S.engine != "RUNNING":                                      # SVC-04 tam dung: van nhan, xep hang cho
        S.backlog.append((kind, body, t0))
        S.stats["queued"] += 1
        return 200, {"event_id": ev, "is_duplicate": False, "is_stale": False, "queued": True,
                     "alert_created": False, "alert_revoked": False, "alert_updated": False}
    res = (apply_grade if kind == "grade" else apply_lms)(body, t0)
    S.latencies.append(time.time() - t0)
    return 200, res


def sweep_br02(t0):
    """Mo phong bo hen gio trong engine (punctuator): duyet sinh vien, tinh lai so ngay khong hoat dong LMS (ADR-02 muc 5.3)."""
    r = {"checked": 0, "updated": 0, "alerts_created": 0, "alerts_revoked": 0, "alerts_updated": 0}
    for sid, last in list(S.last_activity.items()):
        r["checked"] += 1
        days = int((vnow() - last) // 86400)
        if days != S.lms.get(sid, 0):
            S.lms[sid] = days
            r["updated"] += 1
            out = reconcile(sid, t0, "SWEEP", False)
            r["alerts_created"] += out["alert_created"]
            r["alerts_revoked"] += out["alert_revoked"]
            r["alerts_updated"] += out["alert_updated"]
    return r


def reconcile_all(t0):
    """Mo phong quet bu hang dem: tinh lai luat cho moi sinh vien, bo sung / sua phan sot (vd do mat state)."""
    r = {"checked": 0, "fixed": 0, "alerts_created": 0, "alerts_revoked": 0, "alerts_updated": 0}
    for sid in sorted(set(S.grades) | set(S.lms)):
        last = S.last.get(sid)
        if last and last["status"] == "RESOLVED":
            continue
        r["checked"] += 1
        out = reconcile(sid, t0, "RECONCILE", False)
        n = out["alert_created"] + out["alert_revoked"] + out["alert_updated"]
        r["fixed"] += 1 if n else 0
        r["alerts_created"] += out["alert_created"]
        r["alerts_revoked"] += out["alert_revoked"]
        r["alerts_updated"] += out["alert_updated"]
    return r


def replay_dlq(eid, fix, t0):
    """Xu ly lai ban tin trong DLQ sau khi da sua (NFR-08)."""
    entry = next((d for d in S.dlq if d["event_id"] == eid and not d["replayed"]), None)
    if entry is None:
        return 404, {"error": "khong co ban tin cho xu ly lai trong DLQ voi event_id " + str(eid)}
    if not isinstance(entry["payload"], dict):
        return 400, {"error": "ban tin goc khong phai JSON object, khong the xu ly lai"}
    body = dict(entry["payload"])
    body.update(fix or {})
    kind = "lms" if body.get("event_type") in LMS_TYPES else "grade"
    err = validate_grade(body) if kind == "grade" else validate_lms(body)
    if err:
        return 400, {"error": err, "still_in_dlq": True}
    code, res = ingest(body, kind, t0)
    entry["replayed"] = True
    entry["replayed_at"] = now_iso()
    return 200, {"replayed": True, "result": res}


def lose_state(sid):
    """Gia lap engine MAT state: xoa Alert dang ACTIVE cua sinh vien (de kiem thu quet bu)."""
    a = S.last.get(sid)
    if not a or a["status"] != "ACTIVE":
        return {"removed": False}
    S.alerts.remove(a)
    del S.last[sid]
    return {"removed": True, "alert_id": a["alert_id"]}


def set_engine(state):
    if state not in ("RUNNING", "PAUSED"):
        return 400, {"error": "state phai la RUNNING hoac PAUSED"}
    S.engine = state
    done = 0
    if state == "RUNNING":
        pending, S.backlog = S.backlog, []
        for kind, body, t0 in pending:
            (apply_grade if kind == "grade" else apply_lms)(body, t0)
            S.latencies.append(time.time() - t0)
            done += 1
    return 200, {"state": S.engine, "backlog_processed": done}


# --------------------------------------------------------------------------- doc du lieu
def alerts_payload(query):
    items = S.alerts
    if "status" in query:
        items = [a for a in items if a["status"] == query["status"]]
    if "student_id" in query:
        items = [a for a in items if a["student_id"] == query["student_id"]]
    by = {"ACTIVE": 0, "REVOKED": 0, "RESOLVED": 0}
    for a in S.alerts:
        by[a["status"]] += 1
    return {"alerts_count": len(items), "alerts_active_count": by["ACTIVE"],
            "alerts_revoked_count": by["REVOKED"], "alerts_resolved_count": by["RESOLVED"],
            "alerts": items, "audit_entries": S.audit}


def profile_payload(sid, optional=False):
    if sid not in S.grades and sid not in S.lms:
        if optional:      # ?optional=1: tra ve ho so rong thay vi 404 (giao dien dung de kiem tra "da co du lieu chua")
            return 200, {"student_id": sid, "exists": False, "grades": [], "lms": {"days_inactive": 0}, "alert_ids": []}
        return 404, {"error": "khong tim thay sinh vien " + sid}
    grades = [{"course_id": c, "exam_type": e, "score": g["score"], "version": g["version"], "event_id": g["event_id"]}
              for (c, e), g in sorted(S.grades.get(sid, {}).items())]
    mine = [a["alert_id"] for a in S.alerts if a["student_id"] == sid]
    return 200, {"student_id": sid, "grades": grades,
                 "lms": {"days_inactive": S.lms.get(sid, 0)}, "alert_ids": mine,
                 "sources": ["Grading System", "LMS System"]}


def dlq_payload():
    pending = [d for d in S.dlq if not d["replayed"]]
    return {"dlq_count": len(pending), "dlq_total": len(S.dlq), "dlq": pending,
            "dlq_event_ids": [d["event_id"] for d in pending]}


def pct(vals, p):
    vals = sorted(vals)
    return round(vals[min(len(vals) - 1, int(round(p / 100.0 * (len(vals) - 1))))], 6) if vals else 0.0


def metrics_payload():
    """So do van hanh (NFR-09): do tre p50/p95/p99, consumer lag, bo dem, canh bao van hanh."""
    lat = S.latencies
    p99 = pct(lat, 99)
    lag = len(S.backlog)
    alarms = []
    if p99 > P99_WARN:
        alarms.append("p99 > %.0f s (sap vi pham SLA 30 s)" % P99_WARN)
    if lag > LAG_WARN:
        alarms.append("consumer_lag > %d" % LAG_WARN)
    by = {"ACTIVE": 0, "REVOKED": 0, "RESOLVED": 0}
    for a in S.alerts:
        by[a["status"]] += 1
    return {"latency_seconds": {"count": len(lat), "p50": pct(lat, 50), "p95": pct(lat, 95), "p99": p99,
                                "max": round(max(lat), 6) if lat else 0.0},
            "note": "do tre cua mo phong trong mot tien trinh, khong phai do tren Kafka that",
            "events": dict(S.stats), "consumer_lag": lag,
            "alerts": {"active": by["ACTIVE"], "revoked": by["REVOKED"], "resolved": by["RESOLVED"]},
            "dlq_pending": len([d for d in S.dlq if not d["replayed"]]),
            "notifications": {"sent": len(S.notifications), "suppressed": S.suppressed},
            "redis": S.redis, "ops_alarms": alarms, "ops_alarm_count": len(alarms)}


def set_rules(body):
    rl = dict(S.rules)
    rl.update({k: body[k] for k in ("poor", "near", "inactive_days") if k in body})
    ok = all(isinstance(rl[k], (int, float)) and not isinstance(rl[k], bool) for k in rl)
    if not ok or not (0 <= rl["poor"] <= rl["near"] <= 10) or rl["inactive_days"] < 1:
        return 400, {"error": "can 0 <= poor <= near <= 10 va inactive_days >= 1"}
    S.rules_pending = {"rules": rl, "apply_at": vnow() + RULE_REFRESH}
    return 200, {"active": S.rules, "pending": rl, "applies_in_seconds": RULE_REFRESH}


def notifications_payload():
    return {"notifications_count": len(S.notifications), "suppressed_count": S.suppressed,
            "notifications": S.notifications}


def health_payload():
    return {"status": "UP", "time": now_iso(), "services": {
        "SVC-01 Batch Ingestion Service": "IDLE",
        "SVC-02 Stream Ingestion Gateway": "ACTIVE",
        "SVC-03 Student 360 Profile Service": "ACTIVE",
        "SVC-04 Fast Alerting Engine": S.engine,
        "SVC-05 Academic Portal & Notification Service": "CONNECTED"},
        "dependencies": {"redis": S.redis},
        "stats": dict(S.stats, backlog=len(S.backlog), alerts=len(S.alerts), dlq=len(S.dlq),
                      notifications=len(S.notifications), clock_offset_seconds=int(S.offset))}


# --------------------------------------------------------------------------- HTTP
class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "MockFastAlertAPI/1.0"
    wbufsize = 65536          # gop header + body thanh mot lan gui (tranh tre ~40 ms do Nagle / delayed ACK)

    def setup(self):
        super().setup()
        try:
            self.connection.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except OSError:
            pass

    def log_message(self, fmt, *args):
        if os.environ.get("VERBOSE"):
            sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def _send(self, code, obj):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(data)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n else b""
        if not raw:
            return None, None
        try:
            return json.loads(raw.decode("utf-8")), None
        except (ValueError, UnicodeDecodeError):
            return None, "JSON khong hop le"

    def _send_bytes(self, code, data, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(data)

    def _serve_ui(self, rel):
        """Phuc vu giao dien TV2 (thu muc mock-ui) va chen cau noi ui_bridge.js; KHONG sua file nao cua TV2."""
        rel = (rel or "index.html").lstrip("/") or "index.html"
        full = os.path.normpath(os.path.join(UI_DIR, rel))
        if not (full.startswith(UI_DIR + os.sep)) or not os.path.isfile(full):
            return self._send(404, {"error": "khong tim thay tep giao dien (can thu muc mock-ui canh mock-api)"})
        with open(full, "rb") as f:
            data = f.read()
        if rel == "index.html":
            data = data.replace(b"</body>", b'<script src="/ui_bridge.js"></script>\n</body>', 1)
        self._send_bytes(200, data, CONTENT_TYPES.get(os.path.splitext(full)[1].lower(), "application/octet-stream"))

    def _sse(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Connection", "close")
        self.end_headers()
        self.close_connection = True
        with COND:
            last = EVENT_SEQ
        try:
            self.wfile.write(b": connected\n\n")
            self.wfile.flush()
            while True:
                with COND:
                    COND.wait_for(lambda: EVENT_SEQ > last, timeout=15)
                    items = [e for e in EVENTS if e[0] > last]
                if items:
                    last = items[-1][0]
                    out = "".join("id: %d\nevent: %s\ndata: %s\n\n" % e for e in items).encode("utf-8")
                else:
                    out = b": keep-alive\n\n"
                self.wfile.write(out)
                self.wfile.flush()
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self):
        path, _, qs = self.path.partition("?")
        query = dict(p.split("=", 1) for p in qs.split("&") if "=" in p)
        if path == "/api/v1/alerts/stream":
            return self._sse()
        if path == "/favicon.ico":
            self.send_response(204)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if path in ("/", "/ui"):
            self.send_response(302)
            self.send_header("Location", "/ui/")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if path.startswith("/ui/"):
            return self._serve_ui(path[4:])
        if path == "/ui_bridge.js":
            bridge = os.path.join(HERE, "ui_bridge.js")
            if not os.path.isfile(bridge):
                return self._send(404, {"error": "thieu ui_bridge.js"})
            with open(bridge, "rb") as f:
                return self._send_bytes(200, f.read(), CONTENT_TYPES[".js"])
        with LOCK:
            if path == "/health":
                return self._send(200, health_payload())
            if path == "/api/v1/alerts":
                return self._send(200, alerts_payload(query))
            if path == "/api/v1/notifications":
                return self._send(200, notifications_payload())
            if path == "/api/v1/dlq":
                return self._send(200, dlq_payload())
            if path == "/api/v1/metrics":
                return self._send(200, metrics_payload())
            if path == "/api/v1/admin/rules":
                refresh_rules()
                return self._send(200, {"active": S.rules, "pending": (S.rules_pending or {}).get("rules"),
                                        "refresh_seconds": RULE_REFRESH})
            m = re.fullmatch(r"/api/v1/students/([^/]+)/profile", path)
            if m:
                code, obj = profile_payload(m.group(1), query.get("optional") == "1")
                return self._send(code, obj)
        self._send(404, {"error": "khong co endpoint " + path})

    def do_POST(self):
        path = self.path.partition("?")[0]
        body, jerr = self._body()
        with LOCK:
            t0 = time.time()
            if path == "/api/v1/reset":
                S.reset()
                publish("reset")
                return self._send(200, {"status": "RESET"})
            if path in ("/api/v1/stream/grades", "/api/v1/stream/lms"):
                kind = "grade" if path.endswith("grades") else "lms"
                if jerr:
                    code, obj = reject(None, jerr, t0)
                else:
                    code, obj = ingest(body, kind, t0)
                return self._send(code, obj)
            if path == "/api/v1/admin/engine":
                if not isinstance(body, dict):
                    return self._send(400, {"error": "can body {\"state\": \"RUNNING|PAUSED\"}"})
                code, obj = set_engine(body.get("state"))
                return self._send(code, obj)
            if path == "/api/v1/admin/clock":
                if not isinstance(body, dict) or not isinstance(body.get("advance_seconds"), (int, float)):
                    return self._send(400, {"error": "can body {\"advance_seconds\": so giay}"})
                S.offset += body["advance_seconds"]
                return self._send(200, {"offset_seconds": int(S.offset)})
            if path == "/api/v1/admin/rules":
                if not isinstance(body, dict):
                    return self._send(400, {"error": "can body {\"poor\": 4.0, ...}"})
                code, obj = set_rules(body)
                return self._send(code, obj)
            if path == "/api/v1/admin/redis":
                if not isinstance(body, dict) or body.get("state") not in ("UP", "DOWN"):
                    return self._send(400, {"error": "can body {\"state\": \"UP|DOWN\"}"})
                S.redis = body["state"]
                return self._send(200, {"redis": S.redis})
            if path == "/api/v1/admin/dlq/replay":
                if not isinstance(body, dict) or "event_id" not in body:
                    return self._send(400, {"error": "can body {\"event_id\": ..., \"fix\": {...}}"})
                code, obj = replay_dlq(body["event_id"], body.get("fix"), t0)
                return self._send(code, obj)
            if path == "/api/v1/admin/sweep":
                return self._send(200, sweep_br02(t0))
            if path == "/api/v1/admin/reconcile":
                return self._send(200, reconcile_all(t0))
            if path == "/api/v1/admin/lose-state":
                if not isinstance(body, dict) or not _nonempty_str(body.get("student_id")):
                    return self._send(400, {"error": "can body {\"student_id\": ...}"})
                return self._send(200, lose_state(body["student_id"]))
            m = re.fullmatch(r"/api/v1/alerts/([^/]+)/resolve", path)
            if m:
                a = next((x for x in S.alerts if x["alert_id"] == m.group(1)), None)
                if not a:
                    return self._send(404, {"error": "khong tim thay alert"})
                if a["status"] != "ACTIVE":
                    return self._send(409, {"error": "chi alert ACTIVE moi RESOLVE duoc", "status": a["status"]})
                a["status"] = "RESOLVED"
                a["history"].append({"at": now_iso(), "change": "RESOLVED"})
                publish("alert_resolved", a)
                return self._send(200, {"alert_id": a["alert_id"], "status": "RESOLVED"})
        self._send(404, {"error": "khong co endpoint " + path})


class QuietServer(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 256


def make_server(port=PORT):
    return QuietServer(("127.0.0.1", port), Handler)


def _auto_sweep(interval):
    while True:
        time.sleep(interval)
        with LOCK:
            sweep_br02(time.time())


if __name__ == "__main__":
    interval = float(os.environ.get("SWEEP_INTERVAL", "0"))      # vd SWEEP_INTERVAL=900 (15 phut, theo ADR-02 muc 5.3)
    if interval > 0:
        threading.Thread(target=_auto_sweep, args=(interval,), daemon=True).start()
    srv = make_server()
    print("Mock API dang chay tai http://localhost:%d  (Ctrl+C de dung)" % PORT)
    print("Giao dien TV2 noi voi API that: http://localhost:%d/ui/" % PORT)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nDa dung.")