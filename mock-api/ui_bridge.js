/**
 * ui_bridge.js - Cầu nối giao diện Student 360 (TV2, thư mục mock-ui) với Mock API Cảnh báo nhanh (TV3).
 *
 * Khi Mock API đang chạy, file này:
 *   - thay bảng Academic Alert tĩnh bằng dữ liệu THẬT từ API, cập nhật tức thì qua kênh đẩy SSE;
 *   - cho hai nút giả lập của TV2 (btn-demo-trigger, btn-demo-revoke) gọi API thật;
 *   - thêm bảng điều khiển các tình huống ngoại lệ: bản tin trùng, đến muộn, tạm dừng engine, đợt 100 bản tin;
 *   - thêm nút sự kiện LMS (vắng 15 ngày / hoạt động trở lại) để demo vế "hoạt động học tập" của REQ-02;
 *   - phát sự kiện DOM 'mockapi:changed' và 'mockapi:demo-student' để tab Hồ sơ 360 (app.js) đọc lại dữ liệu từ API.
 * Khi API KHÔNG chạy, file này không làm gì: giao diện của TV2 vẫn chạy độc lập như cũ.
 *
 * Cách dùng: mở http://localhost:8000/ui/ (server tự chèn file này, không sửa file nào của TV2).
 * Muốn gắn cố định vào giao diện: thêm <script src="../mock-api/ui_bridge.js"></script> sau app.js
 * trong mock-ui/index.html (cần thống nhất với TV2).
 *
 * LƯU Ý: độ trễ hiển thị là của mô phỏng trong một tiến trình, không phải đo trên Kafka thật.
 */
(function () {
  'use strict';

  var BASE = location.pathname.indexOf('/ui') === 0 ? '' : (window.MOCK_API_BASE || 'http://localhost:8000');
  var NAMES = { '20210001': 'Nguyễn Văn An', '20210045': 'Trần Thị Bích', '20210112': 'Lê Hoàng Cường', '20205562': 'Vũ Đức Duy' };
  var POOL = ['Phạm Minh Đức', 'Hoàng Thị Lan', 'Đặng Quốc Huy', 'Bùi Thu Hà', 'Ngô Đức Anh', 'Đỗ Khánh Linh', 'Vũ Hải Nam', 'Lý Thanh Tùng'];
  var COURSE = 'IT4350';
  var EXAM = 'MIDTERM';   // DO-03 exam_type: các kịch bản demo đều là điểm giữa kỳ; version đếm theo từng bài thi

  // Phân quyền FR-15, khớp ROLES trong app.js của TV2: Sinh viên chỉ thấy Alert của mình,
  // Cố vấn chỉ thấy sinh viên được phân công, chỉ Cố vấn được xử lý (resolve) và dùng bảng điều khiển.
  var OTHER_ADVISOR = { '20205562': true };   // sinh viên do cố vấn khác phụ trách
  function currentRole() { return (document.body && document.body.dataset.role) || 'advisor'; }
  // MSSV đang đăng nhập ở vai trò Sinh viên (app.js đặt vào body.dataset.studentId, mặc định 20210001)
  function studentSelf() { return (document.body && document.body.dataset.studentId) || '20210001'; }

  var connected = false, started = false, paused = false, es = null, refreshTimer = null, lastData = null;
  var lastSent = null, lastDemo = null, seq = 0, demoN = 0, burstRun = 0;

  function $(id) { return document.getElementById(id); }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function nameOf(id) { return NAMES[id] || POOL[(parseInt(String(id).slice(-3), 10) || 0) % POOL.length]; }
  function eid(tag) { seq += 1; return 'UI-' + tag + '-' + Date.now() + '-' + seq; }

  function api(method, path, body) {
    return fetch(BASE + path, {
      method: method,
      headers: body ? { 'Content-Type': 'application/json' } : {},
      body: body ? JSON.stringify(body) : undefined
    }).then(function (r) {
      return r.json().then(function (j) { return { status: r.status, json: j }; });
    });
  }

  // ------------------------------------------------------------------ giao diện phụ trợ
  function injectStyle() {
    var st = document.createElement('style');
    st.textContent =
      '#tv3-pill{position:fixed;left:272px;bottom:16px;z-index:9999;padding:8px 14px;border-radius:999px;font:600 13px/1 system-ui,sans-serif;color:#fff;background:#64748b;box-shadow:0 2px 8px rgba(0,0,0,.25)}' +
      '#tv3-pill.on{background:#059669}#tv3-pill.off{background:#64748b}#tv3-pill.err{background:#dc2626}' +
      '#tv3-panel{margin-bottom:20px}#tv3-panel .tv3-btns{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}' +
      '#tv3-log{font:13px/1.5 ui-monospace,Consolas,monospace;background:#0f172a;color:#e2e8f0;border-radius:8px;padding:10px 12px;max-height:190px;overflow:auto}' +
      '#tv3-log div{white-space:pre-wrap}#tv3-log .ok{color:#6ee7b7}#tv3-log .warn{color:#fcd34d}#tv3-log .bad{color:#fca5a5}#tv3-log .info{color:#93c5fd}' +
      'body[data-role="student"] #tv3-panel,body[data-role="board"] #tv3-panel{display:none}';
    document.head.appendChild(st);
  }

  function setPill(state, text) {
    var p = $('tv3-pill');
    if (!p) { p = document.createElement('div'); p.id = 'tv3-pill'; document.body.appendChild(p); }
    p.className = state;
    p.textContent = text;
  }

  function toast(title, message, sub, type) {
    var c = $('toast-container');
    if (!c) return;
    var t = document.createElement('div');
    t.className = 'toast toast-' + type;
    t.innerHTML = '<div class="toast-icon">' + (type === 'danger' ? '🚨' : type === 'warning' ? '⚠️' : '✅') + '</div>' +
      '<div class="toast-body"><strong>' + esc(title) + '</strong><p>' + esc(message) + '</p><small>' + esc(sub) + '</small></div>';
    c.appendChild(t);
    setTimeout(function () { t.style.opacity = '0'; t.style.transition = 'opacity .5s ease'; setTimeout(function () { t.remove(); }, 500); }, 6000);
  }

  function log(msg, kind) {
    var box = $('tv3-log');
    if (!box) return;
    var d = document.createElement('div');
    d.className = kind || 'info';
    d.textContent = new Date().toTimeString().slice(0, 8) + '  ' + msg;
    box.insertBefore(d, box.firstChild);
    while (box.children.length > 14) box.removeChild(box.lastChild);
  }

  // ------------------------------------------------------------------ bảng Alert
  function fmtLatency(sec) { var ms = sec * 1000; return ms < 1 ? '< 1 ms' : Math.round(ms) + ' ms'; }
  function renderAlerts(data) {
    var tbody = $('alerts-tbody');
    if (!tbody) return;
    lastData = data;
    var role = currentRole();
    var visible = data.alerts.filter(function (a) {
      if (role === 'student') return a.student_id === studentSelf();
      if (role === 'advisor') return !OTHER_ADVISOR[a.student_id];
      return true;
    });
    var count = function (st) { return visible.filter(function (a) { return a.status === st; }).length; };
    var rows = visible.slice().reverse().map(function (a) {
      var badge = '<span class="badge badge-danger">ACTIVE</span>';
      var reason = esc(a.reason);
      if (a.status === 'REVOKED') {
        badge = '<span class="badge" style="background:#e2e8f0;color:#64748b;text-decoration:line-through;">REVOKED</span>';
        reason = 'ĐÃ THU HỒI: điểm đã được đính chính. (Trước đó: ' + reason + ')';
      } else if (a.status === 'RESOLVED') {
        badge = '<span class="badge badge-success">RESOLVED</span>';
        reason = 'ĐÃ XỬ LÝ: ' + reason;
      }
      var sevCls = a.severity === 'CRITICAL' ? 'badge-danger' : (a.severity === 'WARNING' ? 'badge-warning' : '');
      var act = a.status !== 'ACTIVE' ? '<small class="text-muted">Đã xử lý / Thu hồi</small>'
        : role === 'advisor' ? '<button class="btn btn-sm btn-primary tv3-resolve" data-id="' + esc(a.alert_id) + '">Xử Lý Cảnh Báo</button>'
        : '<small class="text-muted">Cố vấn đang theo dõi</small>';
      return '<tr><td><code>' + esc(a.alert_id) + '</code></td><td><small>' + esc(a.created_at.replace('T', ' ').slice(0, 19)) + '</small></td>' +
        '<td><strong>' + esc(nameOf(a.student_id)) + '</strong> (<code>' + esc(a.student_id) + '</code>)</td>' +
        '<td><span class="badge ' + sevCls + '">' + esc(a.severity) + '</span></td><td>' + reason + '</td>' +
        '<td><strong class="text-success">' + fmtLatency(a.latency_seconds) + '</strong></td><td>' + badge + '</td><td>' + act + '</td></tr>';
    });
    tbody.innerHTML = rows.length ? rows.join('') : '<tr><td colspan="8"><small class="text-muted">Không có cảnh báo nào.</small></td></tr>';
    var set = function (id, v) { var el = $(id); if (el) el.innerText = v; };
    set('alert-counter', count('ACTIVE'));
    set('kpi-active-alerts', count('ACTIVE'));
    set('active-badge-count', count('ACTIVE'));
    set('revoked-badge-count', count('REVOKED'));
    set('resolved-badge-count', count('RESOLVED'));
  }

  function refresh() {
    return api('GET', '/api/v1/alerts').then(function (r) {
      renderAlerts(r.json);
      // app.js vẽ lại tab Hồ sơ 360 theo API; kèm danh sách sinh viên có Alert để ô chọn sinh viên biết tới họ
      var seen = {}, list = [];
      r.json.alerts.forEach(function (a) { if (!seen[a.student_id]) { seen[a.student_id] = 1; list.push({ sid: a.student_id, name: nameOf(a.student_id) }); } });
      document.dispatchEvent(new CustomEvent('mockapi:changed', { detail: { students: list } }));
    });
  }
  // Báo cho app.js sinh viên vừa dùng trong kịch bản demo, để tab Hồ sơ 360 mở đúng sinh viên đó
  function announce(sid) {
    document.dispatchEvent(new CustomEvent('mockapi:demo-student', { detail: { sid: sid, name: nameOf(sid) } }));
  }
  function scheduleRefresh() {
    clearTimeout(refreshTimer);
    refreshTimer = setTimeout(refresh, 80);
  }

  // ------------------------------------------------------------------ gửi sự kiện
  function postGrade(body) {
    var t0 = performance.now();
    return api('POST', '/api/v1/stream/grades', body).then(function (r) {
      r.ms = Math.round(performance.now() - t0);
      return r;
    });
  }

  function currentVersion(sid) {
    return api('GET', '/api/v1/students/' + sid + '/profile?optional=1').then(function (r) {
      if (r.status !== 200 || r.json.exists === false) return 0;
      var g = r.json.grades.filter(function (x) { return x.course_id === COURSE && (x.exam_type || EXAM) === EXAM; })[0];
      return g ? g.version : 0;
    });
  }

  function freshStudent() {
    function tryNext() {
      demoN += 1;
      var sid = '20210' + (300 + demoN);
      return currentVersion(sid).then(function (v) { return v === 0 ? sid : tryNext(); });
    }
    return tryNext();
  }

  function demoTrigger() {
    return freshStudent().then(function (sid) {
      var body = { event_id: eid('grade'), event_type: 'GRADE_SUBMITTED', student_id: sid, course_id: COURSE, exam_type: EXAM, score: 2.0, version: 1 };
      return postGrade(body).then(function (r) {
        lastSent = body; lastDemo = sid;
        announce(sid);
        var j = r.json;
        if (j.queued) {
          log('Engine đang tạm dừng: bản tin của ' + sid + ' đã được xếp hàng, chưa có cảnh báo.', 'warn');
          toast('ENGINE ĐANG TẠM DỪNG', 'Sự kiện điểm vẫn được nhận và xếp hàng, chưa phát cảnh báo.', 'Bấm "Chạy lại engine" để xử lý bù.', 'warning');
        } else if (j.alert_created) {
          log('REQ-02: điểm 2.0 của ' + sid + ' -> Alert ' + j.alert_id + ' (' + j.severity + ') sau ' + r.ms + ' ms', 'ok');
          toast('PHÁT HIỆN CẢNH BÁO HỌC VỤ MỚI', nameOf(sid) + ' (' + sid + ') vừa nhận điểm 2.0 môn ' + COURSE + '. Fast Alerting Engine đã đánh giá luật BR-01. Mở tab Hồ sơ 360 để xem hồ sơ đã cập nhật.',
            '⏱️ ' + r.ms + ' ms từ lúc gửi sự kiện đến khi có Alert (mô phỏng, không phải đo trên Kafka thật)', 'danger');
        } else {
          log('Không tạo Alert mới: ' + JSON.stringify(j), 'warn');
        }
      });
    });
  }

  function demoFix() {
    if (!lastDemo) {
      toast('CHƯA CÓ CẢNH BÁO ĐỂ THU HỒI', 'Hãy bấm nút giả lập điểm < 3.0 trước, rồi mới sửa điểm.', 'Nút này sửa điểm của sinh viên vừa bị cảnh báo.', 'warning');
      return Promise.resolve();
    }
    var sid = lastDemo;
    return currentVersion(sid).then(function (v) {
      var body = { event_id: eid('fix'), event_type: 'GRADE_UPDATED', student_id: sid, course_id: COURSE, exam_type: EXAM, score: 8.0, version: v + 1 };
      return postGrade(body).then(function (r) {
        var j = r.json;
        if (j.alert_revoked) {
          log('REQ-03B: sửa điểm ' + sid + ' lên 8.0 (version ' + (v + 1) + ') -> ' + j.alert_id + ' ACTIVE → REVOKED sau ' + r.ms + ' ms', 'ok');
          toast('XỬ LÝ NGOẠI LỆ: THU HỒI CẢNH BÁO TỰ ĐỘNG (REQ-03)', 'Giảng viên vừa sửa điểm ' + COURSE + ' của ' + nameOf(sid) + ' lên 8.0. Hồ sơ 360 đã cập nhật và Alert ' + j.alert_id + ' chuyển sang REVOKED.',
            '⏱️ ' + r.ms + ' ms (mô phỏng). Tránh gây hoang mang cho cố vấn.', 'success');
        } else if (j.alert_updated) {
          log('Sửa điểm ' + sid + ': Alert được hạ mức (còn luật khác đúng).', 'warn');
          toast('ĐÃ HẠ MỨC CẢNH BÁO', 'Điểm đã sửa nhưng vẫn còn luật khác đúng nên Alert được hạ mức, không thu hồi.', '', 'warning');
        } else {
          log('Sửa điểm không đổi trạng thái Alert: ' + JSON.stringify(j), 'info');
        }
        lastSent = body;
      });
    });
  }

  // REQ-02 (vế "hoạt động học tập"): LMS báo sinh viên không hoạt động / hoạt động trở lại
  function demoLms(active) {
    var sid = lastDemo || '20210112';
    var body = active
      ? { event_id: eid('lms-back'), event_type: 'LMS_ACTIVITY', student_id: sid }
      : { event_id: eid('lms'), event_type: 'LMS_INACTIVITY', student_id: sid, days_inactive: 15 };
    var t0 = performance.now();
    return api('POST', '/api/v1/stream/lms', body).then(function (r) {
      var ms = Math.round(performance.now() - t0), j = r.json;
      lastSent = body;
      announce(sid);
      var what = active ? 'đăng nhập LMS trở lại (0 ngày không hoạt động)' : 'không hoạt động LMS 15 ngày (> 14 ngày, BR-02)';
      var result = j.queued ? 'engine đang tạm dừng, bản tin được xếp hàng'
        : j.alert_created ? 'tạo ' + j.alert_id + ' (' + j.severity + ', ' + j.rule + ')'
        : j.alert_revoked ? 'thu hồi ' + j.alert_id + ' (không còn luật nào đúng)'
        : j.alert_id ? j.alert_id + ' hiện ở mức ' + j.severity + ' (' + j.rule + ')'
        : 'không có cảnh báo';
      log('LMS: ' + sid + ' ' + what + ' -> ' + result + ' sau ' + ms + ' ms', 'ok');
      toast(active ? 'LMS: SINH VIÊN HOẠT ĐỘNG TRỞ LẠI' : 'LMS: PHÁT HIỆN VẮNG HỌC TẬP (BR-02)',
        nameOf(sid) + ' (' + sid + ') ' + what + '. Kết quả: ' + result + '.',
        '⏱️ ' + ms + ' ms (mô phỏng logic, không phải đo trên Kafka thật)', active ? 'success' : 'danger');
    });
  }

  function demoDuplicate() {
    if (!lastSent) { toast('CHƯA CÓ BẢN TIN', 'Hãy gửi một bản tin điểm trước.', '', 'warning'); return Promise.resolve(); }
    return postGrade(lastSent).then(function (r) {
      var j = r.json;
      log('REQ-03A: gửi lại bản tin ' + lastSent.event_id + ' -> is_duplicate=' + j.is_duplicate + ', alert_created=' + j.alert_created, j.is_duplicate ? 'ok' : 'bad');
      toast(j.is_duplicate ? 'BẢN TIN TRÙNG ĐÃ BỊ CHẶN' : 'KHÔNG PHÁT HIỆN TRÙNG', j.is_duplicate ? 'Cùng event_id chỉ được xử lý một lần: không sinh thêm cảnh báo.' : JSON.stringify(j), r.ms + ' ms', j.is_duplicate ? 'success' : 'danger');
    });
  }

  function demoStale() {
    if (!lastDemo) { toast('CHƯA CÓ SINH VIÊN', 'Hãy giả lập điểm < 3.0 rồi sửa điểm trước.', '', 'warning'); return Promise.resolve(); }
    var body = { event_id: eid('late'), event_type: 'GRADE_SUBMITTED', student_id: lastDemo, course_id: COURSE, exam_type: EXAM, score: 2.0, version: 1 };
    return postGrade(body).then(function (r) {
      var j = r.json;
      log('Bản tin version 1 đến muộn (event_id mới) -> is_stale=' + j.is_stale + ', alert_created=' + j.alert_created, j.is_stale ? 'ok' : 'warn');
      toast(j.is_stale ? 'BẢN TIN CŨ ĐẾN MUỘN ĐÃ BỊ BỎ QUA' : 'BẢN TIN ĐƯỢC ÁP DỤNG', j.is_stale ? 'Version 1 không mới hơn version hiện tại: không ghi đè điểm, không tạo lại cảnh báo.' : 'Chưa có version cao hơn nên bản tin vẫn hợp lệ.', r.ms + ' ms', j.is_stale ? 'success' : 'warning');
    });
  }

  function togglePause() {
    var next = paused ? 'RUNNING' : 'PAUSED';
    return api('POST', '/api/v1/admin/engine', { state: next }).then(function (r) {
      paused = next === 'PAUSED';
      $('tv3-pause').textContent = paused ? 'Chạy lại engine' : 'Tạm dừng engine';
      log(paused ? 'Engine TẠM DỪNG: vẫn nhận bản tin và xếp hàng.' : 'Engine chạy lại: xử lý bù ' + r.json.backlog_processed + ' bản tin.', paused ? 'warn' : 'ok');
    });
  }

  function burst() {
    burstRun += 1;
    var run = String(burstRun); while (run.length < 3) run = '0' + run;
    var msgs = [];
    for (var i = 0; i < 90; i++) {
      var n = String(i); while (n.length < 3) n = '0' + n;
      msgs.push({ event_id: eid('burst' + i), event_type: 'GRADE_SUBMITTED', student_id: '22' + run + n, course_id: COURSE, exam_type: EXAM, score: i % 10 === 0 ? 2.5 : 6.0, version: 1 });
    }
    for (var d = 0; d < 10; d++) msgs.push(msgs[d * 9]);   // 10 bản gửi lại
    var t0 = performance.now(), blocked = 0, created = 0, errors = 0;
    return msgs.reduce(function (p, m) {
      return p.then(function () {
        return api('POST', '/api/v1/stream/grades', m).then(function (r) {
          if (r.status !== 200) errors++; else { if (r.json.is_duplicate) blocked++; if (r.json.alert_created) created++; }
        });
      });
    }, Promise.resolve()).then(function () {
      var ms = Math.round(performance.now() - t0);
      log('Đợt ' + msgs.length + ' bản tin trong ' + ms + ' ms: chặn ' + blocked + ' bản trùng, tạo ' + created + ' Alert, lỗi ' + errors + '.', errors ? 'bad' : 'ok');
      toast('ĐỢT BẢN TIN HÀNG LOẠT ĐÃ XỬ LÝ', blocked + ' bản trùng bị chặn, ' + created + ' cảnh báo mới, ' + errors + ' lỗi.', 'Mô phỏng logic, không đo hiệu năng Kafka thật', errors ? 'danger' : 'success');
    });
  }

  function seed() {
    var seeds = [
      ['/api/v1/stream/lms', { event_id: 'SEED-LMS-1', event_type: 'LMS_INACTIVITY', student_id: '20210001', days_inactive: 17 }],
      ['/api/v1/stream/grades', { event_id: 'SEED-GRD-1', event_type: 'GRADE_SUBMITTED', student_id: '20210001', course_id: COURSE, exam_type: EXAM, score: 2.0, version: 1 }],
      ['/api/v1/stream/lms', { event_id: 'SEED-LMS-2', event_type: 'LMS_INACTIVITY', student_id: '20210045', days_inactive: 15 }],
      ['/api/v1/stream/grades', { event_id: 'SEED-GRD-3', event_type: 'GRADE_SUBMITTED', student_id: '20210112', course_id: 'IT4010', exam_type: EXAM, score: 2.0, version: 1 }]
    ];
    return seeds.reduce(function (p, s) { return p.then(function () { return api('POST', s[0], s[1]); }); }, Promise.resolve());
  }

  function resetAll() {
    return api('POST', '/api/v1/reset').then(function () { lastSent = null; lastDemo = null; paused = false; $('tv3-pause').textContent = 'Tạm dừng engine'; return seed(); })
      .then(function () { log('Đã đặt lại và nạp dữ liệu mẫu.', 'info'); return refresh(); });
  }

  // ------------------------------------------------------------------ bảng điều khiển
  function buildPanel() {
    if ($('tv3-panel')) return;
    var pane = $('tab-alerts');
    if (!pane) return;
    var card = document.createElement('div');
    card.className = 'card'; card.id = 'tv3-panel';
    card.innerHTML =
      '<div class="card-header"><div><h3>Điều khiển Mock API Cảnh báo nhanh (TV3)</h3>' +
      '<small>Gửi sự kiện thật tới Mock API; kết quả hiện ngay ở bảng bên dưới và trong nhật ký. Chỉ mô phỏng logic, không phải đo Kafka thật.</small></div></div>' +
      '<div class="tv3-btns">' +
      '<button class="btn btn-sm btn-primary" id="tv3-send">REQ-02: gửi điểm 2.0</button>' +
      '<button class="btn btn-sm btn-secondary" id="tv3-dup">REQ-03A: gửi lại bản tin trùng</button>' +
      '<button class="btn btn-sm btn-secondary" id="tv3-fix">REQ-03B: sửa điểm 8.0 (thu hồi)</button>' +
      '<button class="btn btn-sm btn-secondary" id="tv3-stale">Bản tin version cũ đến muộn</button>' +
      '<button class="btn btn-sm btn-primary" id="tv3-lms">REQ-02: LMS vắng 15 ngày (BR-02)</button>' +
      '<button class="btn btn-sm btn-secondary" id="tv3-lms-back">LMS: hoạt động trở lại</button>' +
      '<button class="btn btn-sm btn-secondary" id="tv3-pause">Tạm dừng engine</button>' +
      '<button class="btn btn-sm btn-secondary" id="tv3-burst">Đẩy đợt 100 bản tin (10 trùng)</button>' +
      '<button class="btn btn-sm btn-secondary" id="tv3-reset">Đặt lại &amp; nạp dữ liệu mẫu</button></div>' +
      '<div id="tv3-log"></div>';
    pane.insertBefore(card, pane.firstChild);
    var wire = function (id, fn) { $(id).addEventListener('click', function () { fn().catch(function (e) { log('Lỗi: ' + e, 'bad'); }); }); };
    wire('tv3-send', demoTrigger); wire('tv3-dup', demoDuplicate); wire('tv3-fix', demoFix);
    wire('tv3-stale', demoStale);
    wire('tv3-lms', function () { return demoLms(false); }); wire('tv3-lms-back', function () { return demoLms(true); }); wire('tv3-pause', togglePause); wire('tv3-burst', burst); wire('tv3-reset', resetAll);
  }

  // ------------------------------------------------------------------ kết nối
  function subscribe() {
    if (es) return;
    es = new EventSource(BASE + '/api/v1/alerts/stream');
    es.onopen = function () { setPill('on', 'Mock API: đã kết nối (đẩy tức thì)'); scheduleRefresh(); };
    es.onerror = function () { setPill('err', 'Mock API: mất kết nối, đang thử lại...'); };
    ['alert_created', 'alert_updated', 'alert_revoked', 'alert_resolved', 'reset'].forEach(function (k) {
      es.addEventListener(k, scheduleRefresh);
    });
  }

  function connect() {
    return api('GET', '/health').then(function (h) {
      connected = true; paused = h.json.services['SVC-04 Fast Alerting Engine'] === 'PAUSED';
      setPill('on', 'Mock API: đã kết nối');
      if (!started) { started = true; buildPanel(); if (paused) $('tv3-pause').textContent = 'Chạy lại engine'; }
      return api('GET', '/api/v1/alerts').then(function (a) {
        return (a.json.alerts_count === 0 ? seed() : Promise.resolve());
      }).then(function () { subscribe(); return refresh(); });
    }).catch(function () {
      connected = false;
      setPill('off', 'Mock API chưa chạy: giao diện chạy độc lập');
      setTimeout(connect, 5000);
    });
  }

  function init() {
    injectStyle();
    // Chặn hai nút giả lập của TV2 (bắt ở pha capture) khi API đang kết nối
    document.addEventListener('click', function (e) {
      if (!connected || !e.target.closest) return;
      var act = e.target.closest('.tv3-resolve');
      if (act) {
        e.stopImmediatePropagation(); e.preventDefault();
        if (currentRole() !== 'advisor') { log('Từ chối: chỉ Cố vấn học tập được xử lý cảnh báo (FR-15)', 'bad'); return; }
        api('POST', '/api/v1/alerts/' + act.getAttribute('data-id') + '/resolve').then(function () { log('Cố vấn xử lý xong ' + act.getAttribute('data-id') + ' -> RESOLVED', 'ok'); });
        return;
      }
      var id = e.target.closest('#btn-demo-trigger') ? 'trigger' : (e.target.closest('#btn-demo-revoke') ? 'revoke' : null);
      if (!id) return;
      e.stopImmediatePropagation(); e.preventDefault();
      if (currentRole() !== 'advisor') return;   // nút giả lập chỉ dành cho vai trò Cố vấn (demo)
      (id === 'trigger' ? demoTrigger() : demoFix()).catch(function (err) { log('Lỗi: ' + err, 'bad'); });
    }, true);
    // Đổi vai trò: app.js cập nhật body.dataset.role trước, sau đó vẽ lại bảng Alert theo quyền mới
    ['role-select', 'student-select'].forEach(function (id) {
      var sel = $(id);
      if (sel) sel.addEventListener('change', function () { setTimeout(function () { if (connected && lastData) renderAlerts(lastData); }, 0); });
    });
    connect();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
