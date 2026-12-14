/**
 * Student 360 & Fast Alerting Portal - Interactive Prototype (TV2, Hạng mục 4)
 * Môn: IT4350 - Kiến trúc Hệ thống Thông tin và Ứng dụng
 * Chủ đề VIII: Student 360 & Data Hub (Biến thể B: Cảnh báo nhanh)
 *
 * Prototype chạy độc lập (không cần server). Bên trong có một "engine" nhỏ mô phỏng đúng các luật đã chốt:
 *   - BR-01: điểm < 3.0 -> WARNING        - BR-02: không hoạt động LMS > 14 ngày HOẶC vắng > 3 buổi -> WARNING
 *   - BR-03: BR-01 và BR-02 cùng đúng -> CRITICAL   - BR-04: 3.0 <= điểm < 4.0 -> INFO
 *   - Mỗi sinh viên tối đa MỘT Alert ACTIVE (alert_key = student_id, ADR-02 mục 5.1); sự kiện mới chỉ nâng / hạ mức Alert đó.
 *   - Sửa điểm (version cao hơn): hết mọi luật -> REVOKED; còn luật khác -> hạ mức (ADR-02 mục 5.4, BPMN 2 mục 3.3).
 *   - Chống trùng theo event_id; bỏ qua bản tin version cũ đến muộn (REQ-03, NFR-04, NFR-05).
 *   - Alert đã RESOLVED không bị báo lại trừ khi nặng hơn (TC-12).
 *   - Phân quyền theo vai trò (FR-15) và nhật ký truy cập.
 * Khi chạy qua Mock API của TV3 (http://localhost:8000/ui/), ui_bridge.js nắm bảng Academic Alert và hai nút giả lập;
 * file này nhận biết điều đó qua phần tử #tv3-panel và không vẽ đè bảng Alert.
 *
 * Mọi con số độ trễ ở chế độ độc lập là giá trị MÔ PHỎNG, không phải số đo thực.
 */

document.addEventListener('DOMContentLoaded', () => {
  // ------------------------------------------------------------------ cấu hình luật (khớp bảng alert_rules của ADR-02)
  const RULES = { POOR: 3.0, NEAR: 4.0, INACTIVE_DAYS: 14, ABSENT: 3 };
  const SEV_RANK = { INFO: 1, WARNING: 2, CRITICAL: 3 };
  const RISK_LEVEL = { CRITICAL: 'CRITICAL', WARNING: 'HIGH', INFO: 'MEDIUM' };   // severity -> current_risk_level (schema DO-05)
  const ADVISOR = 'ThS. Nguyễn Văn Minh';
  const ASSIGNED_TOTAL = 120;   // số sinh viên cố vấn được phân công (dữ liệu mô phỏng)
  // Thống kê toàn trường cho Ban Giám hiệu (dữ liệu mô phỏng). Tổng 25.000 SV khớp giả định quy mô ~25.000 SV ở 01_vision_motivation.md mục 1.1.
  // [Khoa/Viện, số SV, CRITICAL, WARNING, INFO]
  const BOARD_ROWS = [['Viện CNTT & Truyền thông', 9200, 70, 150, 50], ['Viện Điện', 7300, 50, 110, 35],
                      ['Viện Cơ khí', 5300, 30, 75, 32], ['Viện Kinh tế & Quản lý', 3200, 15, 40, 18]];
  const BOARD_SUM = i => BOARD_ROWS.reduce((t, r) => t + r[i], 0);
  const BOARD_TOTAL = BOARD_SUM(1), BOARD_RISK = BOARD_SUM(2) + BOARD_SUM(3) + BOARD_SUM(4);
  const fmtInt = n => n.toLocaleString('vi-VN');
  const BOARD_RATE = (BOARD_RISK / BOARD_TOTAL * 100).toFixed(1) + '%';

  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const pad = (n, w = 2) => String(n).padStart(w, '0');
  const nowStr = () => { const d = new Date(); return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`; };
  const bridgeOn = () => !!$('tv3-panel');   // Mock API của TV3 đang nắm bảng Alert

  // ------------------------------------------------------------------ dữ liệu hồ sơ Student 360 (gom từ DO-01..DO-04)
  const students = {
    '20210001': {
      name: 'Nguyễn Văn An', classMajor: 'K66 - CNTT 01', cohort: 'K66', major: 'Công nghệ Thông tin (IT1)', advisor: ADVISOR,
      email: 'an.nv210001@sis.hust.edu.vn', phone: '0987.654.321',
      admScore: '28.5 / 30.0 (Khối A00)', school: 'THPT Chuyên Hà Nội - Amsterdam', rank: 'Top 5% Khóa',
      cpa: 2.15, gpa: 1.80, creditsAcc: 68, creditsDebt: 8,
      grades: [{ course: 'IT4350', courseName: 'Kiến trúc HTTT', exam: 'Giữa kỳ', score: 2.5, version: 1, eventId: 'GRD-IT4350-20210001-v1' }],
      lms: { daysInactive: 17, absent: 4, submitRate: '45% (Bỏ 2 bài gần nhất)', forum: '0 bài viết' },
      career: { status: 'Chưa đi thực tập', target: 'Software Engineering / Cloud', soft: 'Khá (Cần cải thiện giao tiếp)', alumniRate: '96% có việc làm trong 6 tháng' }
    },
    '20210045': {
      name: 'Trần Thị Bích', classMajor: 'K66 - KHMT 02', cohort: 'K66', major: 'Khoa học Máy tính (IT2)', advisor: ADVISOR,
      email: 'bich.tt210045@sis.hust.edu.vn', phone: '0912.345.678',
      admScore: '27.0 / 30.0 (Khối A01)', school: 'THPT Phan Đình Phùng, Hà Nội', rank: 'Top 20% Khóa',
      cpa: 2.28, gpa: 2.05, creditsAcc: 72, creditsDebt: 4,
      grades: [{ course: 'IT3040', courseName: 'Kỹ thuật lập trình', exam: 'Giữa kỳ', score: 3.0, version: 1, eventId: 'GRD-IT3040-20210045-v1' }],
      lms: { daysInactive: 15, absent: 3, submitRate: '48% (Bỏ 1 bài gần nhất)', forum: '1 bài viết' },
      career: { status: 'Đang tìm nơi thực tập', target: 'Data Engineering', soft: 'Tốt', alumniRate: '94% có việc làm trong 6 tháng' }
    },
    '20210112': {
      name: 'Lê Hoàng Cường', classMajor: 'K66 - HTTT 01', cohort: 'K66', major: 'Hệ thống Thông tin (IT-E10)', advisor: ADVISOR,
      email: 'cuong.lh210112@sis.hust.edu.vn', phone: '0868.112.233',
      admScore: '26.25 / 30.0 (Khối A00)', school: 'THPT Chuyên Lam Sơn, Thanh Hóa', rank: 'Top 30% Khóa',
      cpa: 2.45, gpa: 2.10, creditsAcc: 75, creditsDebt: 6,
      grades: [{ course: 'IT4010', courseName: 'Hệ thống thông tin quản lý', exam: 'Giữa kỳ', score: 2.0, version: 1, eventId: 'GRD-IT4010-20210112-v1' }],
      lms: { daysInactive: 3, absent: 1, submitRate: '70% (Chưa nộp bài tập lớn)', forum: '4 bài viết' },
      career: { status: 'Đã thực tập tại FPT Software', target: 'Business Analyst', soft: 'Khá', alumniRate: '92% có việc làm trong 6 tháng' }
    },
    '20210078': {
      name: 'Phan Thu Trang', classMajor: 'K66 - CNTT 02', cohort: 'K66', major: 'Công nghệ Thông tin (IT1)', advisor: ADVISOR,
      email: 'trang.pt210078@sis.hust.edu.vn', phone: '0975.210.078',
      admScore: '27.75 / 30.0 (Khối A00)', school: 'THPT Chuyên Nguyễn Trãi, Hải Dương', rank: 'Top 10% Khóa',
      cpa: 3.21, gpa: 3.35, creditsAcc: 74, creditsDebt: 0,
      grades: [{ course: 'IT4010', courseName: 'Hệ thống thông tin quản lý', exam: 'Kiểm tra', score: 8.0, version: 2, eventId: 'GRD-IT4010-20210078-v2' }],
      lms: { daysInactive: 1, absent: 0, submitRate: '100%', forum: '9 bài viết' },
      career: { status: 'Đang thực tập tại MISA', target: 'Product Analyst', soft: 'Tốt', alumniRate: '96% có việc làm trong 6 tháng' }
    },
    // Sinh viên của cố vấn khác: dùng để minh họa từ chối truy cập (FR-15)
    '20205562': {
      name: 'Vũ Đức Duy', classMajor: 'K65 - KTMT 01', cohort: 'K65', major: 'Kỹ thuật Máy tính (IT3)', advisor: 'TS. Lê Thu Hằng',
      email: 'duy.vd205562@sis.hust.edu.vn', phone: '0904.556.210',
      admScore: '27.5 / 30.0 (Khối A00)', school: 'THPT Chuyên Lê Hồng Phong, Nam Định', rank: 'Top 15% Khóa',
      cpa: 3.02, gpa: 3.10, creditsAcc: 104, creditsDebt: 0,
      grades: [{ course: 'IT4010', courseName: 'Hệ thống thông tin quản lý', exam: 'Kiểm tra', score: 8.0, version: 2, eventId: 'GRD-IT4010-20205562-v2' }],
      lms: { daysInactive: 1, absent: 0, submitRate: '95%', forum: '6 bài viết' },
      career: { status: 'Đang thực tập tại Viettel High Tech', target: 'Embedded Engineer', soft: 'Tốt', alumniRate: '93% có việc làm trong 6 tháng' }
    }
  };

  // Sinh viên dùng cho nút giả lập REQ-02 (đang học bình thường, chưa có cảnh báo). Tên khớp ui_bridge.js của TV3.
  const DEMO_POOL = [
    ['20210301', 'Đỗ Khánh Linh', 'K66 - CNTT 02', 'THPT Chu Văn An, Hà Nội'],
    ['20210302', 'Vũ Hải Nam', 'K66 - CNTT 03', 'THPT Chuyên Bắc Ninh'],
    ['20210303', 'Lý Thanh Tùng', 'K66 - KHMT 01', 'THPT Nguyễn Huệ, Hà Đông'],
    ['20210304', 'Phạm Minh Đức', 'K66 - HTTT 02', 'THPT Trần Phú, Hải Phòng'],
    ['20210305', 'Hoàng Thị Lan', 'K66 - CNTT 01', 'THPT Lam Sơn, Thanh Hóa']
  ];
  let demoIdx = 0;
  function makeDemoStudent() {
    const id = DEMO_POOL[demoIdx % DEMO_POOL.length][0];
    demoIdx += 1;
    return ensureDemoStudent(id);
  }
  // Tạo hồ sơ mẫu (phần batch: tuyển sinh, việc làm) cho sinh viên demo; nameHint do ui_bridge.js gửi sang khi chạy qua Mock API
  function ensureDemoStudent(id, nameHint) {
    const p = DEMO_POOL.find(x => x[0] === id);
    const [name, cls, school] = p ? [p[1], p[2], p[3]] : [nameHint || `Sinh viên ${id}`, 'K66 - CNTT 01', 'THPT Kim Liên, Hà Nội'];
    if (!students[id]) {
      const local = name.split(' ').pop().toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace('đ', 'd');
      students[id] = {
        name, classMajor: cls, cohort: 'K66', major: 'Công nghệ Thông tin (IT1)', advisor: ADVISOR,
        email: `${local}.${id.slice(2)}@sis.hust.edu.vn`, phone: `09${id.slice(-2)}.481.${id.slice(-3)}`,
        admScore: '26.75 / 30.0 (Khối A00)', school, rank: 'Top 25% Khóa',
        cpa: 2.96, gpa: 3.05, creditsAcc: 70, creditsDebt: 0,
        grades: [],
        lms: { daysInactive: 2, absent: 1, submitRate: '88%', forum: '3 bài viết' },
        career: { status: 'Chưa đi thực tập', target: 'Backend Developer', soft: 'Khá', alumniRate: '96% có việc làm trong 6 tháng' }
      };
    }
    return id;
  }

  // ------------------------------------------------------------------ Academic Alert (DO-06)
  const alerts = [
    {
      id: 'ALT-20261118-001', timestamp: '2026-11-18 10:00:02', studentId: '20210001', severity: 'CRITICAL', status: 'ACTIVE', latency: 1.8,
      triggers: [], history: [{ at: '2026-11-18 10:00:02', by: 'Fast Alerting Engine', text: 'Tạo ACTIVE / CRITICAL' }]
    },
    {
      id: 'ALT-20261118-002', timestamp: '2026-11-18 09:42:15', studentId: '20210045', severity: 'WARNING', status: 'ACTIVE', latency: 2.4,
      triggers: [], history: [{ at: '2026-11-18 09:42:15', by: 'Fast Alerting Engine', text: 'Tạo ACTIVE / WARNING (bộ hẹn giờ BR-02)' }]
    },
    {
      id: 'ALT-20261118-003', timestamp: '2026-11-18 08:15:40', studentId: '20210112', severity: 'WARNING', status: 'ACTIVE', latency: 1.6,
      triggers: [], history: [{ at: '2026-11-18 08:15:40', by: 'Fast Alerting Engine', text: 'Tạo ACTIVE / WARNING' }]
    },
    {
      id: 'ALT-20261117-009', timestamp: '2026-11-17 14:20:10', studentId: '20210078', severity: 'WARNING', status: 'REVOKED', latency: 1.2,
      triggers: [{ rule: 'BR-01', text: 'Điểm kiểm tra IT4010 = 2.0 (< 3.0)' }],
      history: [{ at: '2026-11-17 14:20:10', by: 'Fast Alerting Engine', text: 'Tạo ACTIVE / WARNING' },
                { at: '2026-11-17 14:21:02', by: 'Fast Alerting Engine', text: 'REVOKED: giảng viên sửa điểm IT4010 từ 2.0 thành 8.0 (version 2)' }]
    },
    {
      id: 'ALT-20261110-004', timestamp: '2026-11-10 16:05:31', studentId: '20210045', severity: 'INFO', status: 'RESOLVED', latency: 2.0,
      triggers: [{ rule: 'BR-04', text: 'Điểm kiểm tra IT3040 = 3.5 (sát ngưỡng 3.0–4.0)' }],
      resolvedBy: ADVISOR, resolvedAt: '2026-11-12 09:30:00', action: 'Gặp trực tiếp tại văn phòng cố vấn',
      history: [{ at: '2026-11-10 16:05:31', by: 'Fast Alerting Engine', text: 'Tạo ACTIVE / INFO' },
                { at: '2026-11-12 09:30:00', by: ADVISOR, text: 'RESOLVED: đã gặp trực tiếp, sinh viên cam kết ôn lại chương 3' }]
    }
  ];
  let alertSeq = 10;
  const processedEventIds = new Set(Object.values(students).flatMap(s => s.grades.map(g => g.eventId)));
  const auditLog = [];

  // ------------------------------------------------------------------ engine luật BR-01..BR-04
  function evaluate(sid) {
    const s = students[sid];
    const triggers = [];
    s.grades.forEach(g => {
      if (g.score < RULES.POOR) triggers.push({ rule: 'BR-01', text: `Điểm ${g.exam.toLowerCase()} ${g.course} = ${g.score.toFixed(1)} (< ${RULES.POOR.toFixed(1)})` });
      else if (g.score < RULES.NEAR) triggers.push({ rule: 'BR-04', text: `Điểm ${g.exam.toLowerCase()} ${g.course} = ${g.score.toFixed(1)} (sát ngưỡng ${RULES.POOR.toFixed(1)}–${RULES.NEAR.toFixed(1)})` });
    });
    if (s.lms.daysInactive > RULES.INACTIVE_DAYS || s.lms.absent > RULES.ABSENT) {
      const parts = [];
      if (s.lms.daysInactive > RULES.INACTIVE_DAYS) parts.push(`không hoạt động LMS ${s.lms.daysInactive} ngày (> ${RULES.INACTIVE_DAYS})`);
      if (s.lms.absent > RULES.ABSENT) parts.push(`vắng ${s.lms.absent} buổi (> ${RULES.ABSENT})`);
      triggers.push({ rule: 'BR-02', text: parts.join(', ') });
    }
    const has = r => triggers.some(t => t.rule === r);
    let severity = null;
    if (has('BR-01') && has('BR-02')) { severity = 'CRITICAL'; triggers.unshift({ rule: 'BR-03', text: 'Đồng thời điểm kém và bỏ học LMS' }); }
    else if (has('BR-01') || has('BR-02')) severity = 'WARNING';
    else if (has('BR-04')) severity = 'INFO';
    return { severity, triggers };
  }

  const activeAlertOf = sid => alerts.find(a => a.studentId === sid && a.status === 'ACTIVE');
  const simLatency = () => +(1.2 + Math.random() * 1.4).toFixed(1);   // giá trị mô phỏng

  // So kết quả luật với Alert hiện có: tạo mới / nâng mức / hạ mức / thu hồi (ADR-02 mục 5.1, 5.4)
  function reconcile(sid, cause) {
    const res = evaluate(sid);
    const cur = activeAlertOf(sid);
    const at = nowStr();
    if (!res.severity) {
      if (!cur) return { kind: 'none' };
      cur.status = 'REVOKED';
      cur.history.push({ at, by: 'Fast Alerting Engine', text: `REVOKED: ${cause}` });
      return { kind: 'revoked', alert: cur };
    }
    if (cur) {
      const before = cur.severity;
      cur.triggers = res.triggers;
      cur.severity = res.severity;
      if (before === res.severity) { cur.history.push({ at, by: 'Fast Alerting Engine', text: `Cập nhật lý do, giữ ${before}: ${cause}` }); return { kind: 'unchanged', alert: cur }; }
      const up = SEV_RANK[res.severity] > SEV_RANK[before];
      cur.history.push({ at, by: 'Fast Alerting Engine', text: `${up ? 'Nâng' : 'Hạ'} mức ${before} → ${res.severity}: ${cause}` });
      return { kind: up ? 'upgraded' : 'downgraded', alert: cur, before };
    }
    // TC-12: Alert đã RESOLVED không báo lại nếu mức không nặng hơn
    const lastResolved = alerts.filter(a => a.studentId === sid && a.status === 'RESOLVED').sort((a, b) => b.timestamp.localeCompare(a.timestamp))[0];
    if (lastResolved && SEV_RANK[res.severity] <= SEV_RANK[lastResolved.severity]) return { kind: 'suppressed', alert: lastResolved };
    const d = new Date();
    alertSeq += 1;
    const a = {
      id: `ALT-${d.getFullYear()}${pad(d.getMonth() + 1)}${pad(d.getDate())}-${pad(alertSeq, 3)}`, timestamp: at, studentId: sid,
      severity: res.severity, status: 'ACTIVE', latency: simLatency(), triggers: res.triggers,
      history: [{ at, by: 'Fast Alerting Engine', text: `Tạo ACTIVE / ${res.severity}: ${cause}` }]
    };
    alerts.unshift(a);
    return { kind: 'created', alert: a };
  }

  // SVC-02: nhận Grade Event (DO-03) -> kiểm tra trùng & version -> cập nhật hồ sơ (SVC-03) -> đánh giá luật (SVC-04)
  function ingestGrade(evt) {
    if (processedEventIds.has(evt.event_id)) return { kind: 'duplicate' };
    const s = students[evt.student_id];
    let g = s.grades.find(x => x.course === evt.course_id && x.exam === evt.exam_type);
    if (g && evt.version <= g.version) { processedEventIds.add(evt.event_id); return { kind: 'stale', current: g.version }; }
    processedEventIds.add(evt.event_id);
    const old = g ? g.score : null;
    if (!g) { g = { course: evt.course_id, courseName: evt.course_name, exam: evt.exam_type, score: evt.score, version: evt.version, eventId: evt.event_id }; s.grades.push(g); }
    else Object.assign(g, { score: evt.score, version: evt.version, eventId: evt.event_id });
    const cause = old === null
      ? `${evt.exam_type} ${evt.course_id} = ${evt.score.toFixed(1)} (event ${evt.event_id})`
      : `giảng viên sửa điểm ${evt.exam_type.toLowerCase()} ${evt.course_id} từ ${old.toFixed(1)} thành ${evt.score.toFixed(1)} (version ${evt.version})`;
    return reconcile(evt.student_id, cause);
  }

  // Khởi tạo lý do cho các Alert đang ACTIVE từ chính engine (để dữ liệu mẫu luôn khớp luật)
  alerts.filter(a => a.status === 'ACTIVE').forEach(a => { const r = evaluate(a.studentId); a.triggers = r.triggers; a.severity = r.severity; });

  // ------------------------------------------------------------------ vai trò & phân quyền (FR-15)
  const ROLES = {
    advisor: { label: 'Cố vấn học tập', user: ADVISOR, avatar: '👨‍🏫', sub: 'Cố vấn học tập Viện CNTT', tabs: ['dashboard', 'profile', 'alerts'] },
    student: { label: 'Sinh viên', user: 'Nguyễn Văn An', avatar: '👨‍🎓', sub: 'Sinh viên K66 - CNTT 01 (20210001)', self: '20210001', tabs: ['profile', 'alerts'] },
    board: { label: 'Ban Giám hiệu', user: 'PGS. Trần Quốc Bảo', avatar: '🏛️', sub: 'Phó Hiệu trưởng phụ trách đào tạo', tabs: ['dashboard'] }
  };
  let role = 'advisor';

  function canView(sid) {
    const s = students[sid];
    if (!s) return { ok: false, why: 'không tìm thấy MSSV trong Student 360' };
    if (role === 'advisor') return s.advisor === ADVISOR ? { ok: true } : { ok: false, why: `sinh viên do ${s.advisor} phụ trách, không thuộc danh sách được phân công` };
    if (role === 'student') return sid === ROLES.student.self ? { ok: true } : { ok: false, why: 'sinh viên chỉ được xem hồ sơ của chính mình' };
    return { ok: false, why: 'Ban Giám hiệu chỉ xem số liệu tổng hợp' };
  }
  function audit(sid, ok, why) {
    auditLog.unshift({ at: nowStr(), user: ROLES[role].user, role: ROLES[role].label, sid, ok, why });
    renderAudit();
  }

  // ------------------------------------------------------------------ điều hướng tab
  const tabTitles = {
    dashboard: { title: 'Dashboard Giám Sát Học Vụ & Cảnh Báo Sớm', subtitle: 'Hệ thống tích hợp dữ liệu tập trung Student 360 & Động cơ cảnh báo nhanh thời gian thực' },
    profile: { title: 'Hồ Sơ Toàn Diện Sinh Viên (Student 360 Profile)', subtitle: 'Hợp nhất từ 4 nguồn: Tuyển sinh, Quản lý điểm, LMS Học tập & Việc làm cựu sinh viên' },
    alerts: { title: 'Trung Tâm Cảnh Báo Nhanh (Fast Alerting Engine)', subtitle: 'Đánh giá quy tắc theo Biến thể B (mục tiêu SLA < 30 giây) & xử lý ngoại lệ — prototype kiểm chứng logic, độ trễ là giá trị mô phỏng' }
  };
  function showTab(tab) {
    document.querySelectorAll('.nav-item').forEach(n => n.classList.toggle('active', n.getAttribute('data-tab') === tab));
    document.querySelectorAll('.tab-pane').forEach(p => p.classList.toggle('active', p.id === `tab-${tab}`));
    $('page-title').innerText = tabTitles[tab].title;
    $('page-subtitle').innerText = tabTitles[tab].subtitle;
  }
  document.querySelectorAll('.nav-item').forEach(item => item.addEventListener('click', () => showTab(item.getAttribute('data-tab'))));

  // ------------------------------------------------------------------ hiển thị
  const sevBadge = sev => `<span class="badge ${sev === 'CRITICAL' ? 'badge-danger' : sev === 'WARNING' ? 'badge-warning' : 'badge-info'}">${esc(sev)}</span>`;
  const reasonText = a => a.triggers.map(t => `${t.text} (${t.rule})`).join('; ');

  function renderKpis() {
    const atRisk = Object.keys(students).filter(sid => students[sid].advisor === ADVISOR && activeAlertOf(sid));
    const active = alerts.filter(a => a.status === 'ACTIVE' && students[a.studentId].advisor === ADVISOR);
    const latest = alerts.filter(a => students[a.studentId].advisor === ADVISOR).sort((a, b) => b.timestamp.localeCompare(a.timestamp))[0];
    if (role === 'board') {
      $('kpi-total-label').innerText = 'Tổng Sinh Viên Toàn Trường';
      $('kpi-total').innerText = fmtInt(BOARD_TOTAL);
      $('kpi-total-sub').innerText = '↑ 100% hồ sơ từ Tuyển sinh (mô phỏng)';
      $('kpi-risk-count').innerText = fmtInt(BOARD_RISK);
      $('kpi-risk-sub').innerText = `Chiếm ${BOARD_RATE} tổng số (toàn trường, mô phỏng)`;
    } else {
      $('kpi-total-label').innerText = 'Sinh Viên Được Phân Công';
      $('kpi-total').innerText = String(ASSIGNED_TOTAL);
      $('kpi-total-sub').innerText = `Cố vấn: ${ADVISOR}`;
      if (!bridgeOn()) {
        $('kpi-risk-count').innerText = String(atRisk.length);
        $('kpi-risk-sub').innerText = `Chiếm ${(atRisk.length / ASSIGNED_TOTAL * 100).toFixed(1)}% số được phân công`;
      }
    }
    if (!bridgeOn()) {
      const n = role === 'board' ? fmtInt(BOARD_RISK) : active.length;
      $('kpi-active-alerts').innerText = String(n);
      $('alert-counter').innerText = String(role === 'student' ? alerts.filter(a => a.status === 'ACTIVE' && a.studentId === ROLES.student.self).length : active.length);
    }
    if (role === 'board') { $('kpi-latency').innerText = '2.1s'; $('kpi-latency-sub').innerText = 'Trung vị toàn trường trong tháng (mô phỏng)'; return; }
    $('kpi-latency').innerText = latest ? `${latest.latency.toFixed(1)}s` : '—';
    $('kpi-latency-sub').innerText = latest ? `Alert gần nhất ${latest.id} (mô phỏng)` : '';
  }

  function renderRiskTable() {
    const tbody = $('risk-students-tbody');
    if (role === 'board') {
      $('risk-card-title').innerText = 'Thống Kê Cảnh Báo Toàn Trường (chỉ số tổng hợp — FR-15)';
      $('risk-thead').innerHTML = '<tr><th>Khoa / Viện</th><th>Số SV</th><th>CRITICAL</th><th>WARNING</th><th>INFO</th><th>Tỷ lệ có nguy cơ</th></tr>';
      tbody.innerHTML = BOARD_ROWS.map(r => `<tr><td><strong>${r[0]}</strong></td><td>${fmtInt(r[1])}</td><td>${r[2]}</td><td>${r[3]}</td><td>${r[4]}</td><td>${((r[2] + r[3] + r[4]) / r[1] * 100).toFixed(1)}%</td></tr>`).join('') +
        `<tr><td><strong>Toàn trường</strong></td><td><strong>${fmtInt(BOARD_TOTAL)}</strong></td><td><strong>${BOARD_SUM(2)}</strong></td><td><strong>${BOARD_SUM(3)}</strong></td><td><strong>${BOARD_SUM(4)}</strong></td><td><strong>${BOARD_RATE}</strong></td></tr>`;
      return;
    }
    $('risk-card-title').innerText = 'Danh Sách Sinh Viên Cần Chú Ý Trong Kỳ (Trích xuất từ Student 360)';
    $('risk-thead').innerHTML = '<tr><th>Mã SV</th><th>Họ và Tên</th><th>Lớp / Ngành</th><th>CPA</th><th>Hoạt động LMS</th><th>Môn có nguy cơ</th><th>Mức Độ Cảnh Báo</th><th>Thao tác</th></tr>';
    const list = Object.keys(students).filter(sid => students[sid].advisor === ADVISOR && activeAlertOf(sid))
      .sort((a, b) => SEV_RANK[activeAlertOf(b).severity] - SEV_RANK[activeAlertOf(a).severity]);
    tbody.innerHTML = list.length ? '' : '<tr><td colspan="8"><small class="text-muted">Không có sinh viên nào đang có cảnh báo ACTIVE.</small></td></tr>';
    list.forEach(sid => {
      const s = students[sid], a = activeAlertOf(sid);
      const courses = s.grades.filter(g => g.score < RULES.NEAR).map(g => `${g.course} (${g.exam}: ${g.score.toFixed(1)})`).join(', ') || '—';
      const tr = document.createElement('tr');
      tr.innerHTML = `
        <td><code>${sid}</code></td><td><strong>${esc(s.name)}</strong></td><td>${esc(s.classMajor)}</td>
        <td><strong class="${s.cpa < 2.5 ? 'text-danger' : ''}">${s.cpa.toFixed(2)}</strong></td>
        <td><small class="${s.lms.daysInactive > RULES.INACTIVE_DAYS || s.lms.absent > RULES.ABSENT ? 'text-danger' : 'text-muted'}">${s.lms.daysInactive} ngày không đăng nhập, vắng ${s.lms.absent} buổi</small></td>
        <td><span class="tag">${esc(courses)}</span></td>
        <td>${sevBadge(a.severity)}</td>
        <td><button class="btn btn-sm btn-secondary" data-view="${sid}">Xem 360</button></td>`;
      tbody.appendChild(tr);
    });
  }

  function renderAlertsTable() {
    if (bridgeOn()) return;   // Mock API (TV3) đang vẽ bảng này
    const tbody = $('alerts-tbody');
    let list = alerts.slice().sort((a, b) => b.timestamp.localeCompare(a.timestamp));
    if (role === 'student') list = list.filter(a => a.studentId === ROLES.student.self);
    if (role === 'advisor') list = list.filter(a => students[a.studentId].advisor === ADVISOR);
    tbody.innerHTML = '';
    list.forEach(a => {
      const s = students[a.studentId];
      let statusBadge = '<span class="badge badge-danger">ACTIVE</span>';
      let reason = esc(reasonText(a));
      if (a.status === 'REVOKED') {
        statusBadge = '<span class="badge badge-revoked">REVOKED</span>';
        reason = `<span class="revoked-text">${reason}</span>`;
      } else if (a.status === 'RESOLVED') {
        statusBadge = '<span class="badge badge-success">RESOLVED</span>';
      }
      const last = a.history[a.history.length - 1];
      const canAct = role === 'advisor' && s.advisor === ADVISOR;
      const actions = a.status === 'ACTIVE' && canAct
        ? `<button class="btn btn-sm btn-secondary" data-view="${a.studentId}">Xem 360</button>
           <button class="btn btn-sm btn-primary" data-resolve="${a.id}">Xử Lý</button>`
        : a.status === 'RESOLVED' ? `<small class="text-muted">Xử lý bởi ${esc(a.resolvedBy)}<br>${esc(a.resolvedAt)}</small>`
        : a.status === 'REVOKED' ? '<small class="text-muted">Tự thu hồi khi đính chính điểm</small>'
        : '<small class="text-muted">Cố vấn đang theo dõi</small>';
      const tr = document.createElement('tr');
      if (a.status === 'REVOKED') tr.className = 'row-revoked';
      tr.innerHTML = `
        <td><code>${a.id}</code></td><td><small>${a.timestamp}</small></td>
        <td><strong>${esc(s.name)}</strong> (<code>${a.studentId}</code>)</td>
        <td>${sevBadge(a.severity)}</td>
        <td>${reason}<div class="history-line">↳ ${esc(last.at.slice(11))} · ${esc(last.by)}: ${esc(last.text)}</div></td>
        <td><strong class="text-success">${a.latency.toFixed(1)} giây</strong></td>
        <td>${statusBadge}</td>
        <td class="actions-cell">${actions}</td>`;
      tbody.appendChild(tr);
    });
    const scope = role === 'student' ? alerts.filter(a => a.studentId === ROLES.student.self) : alerts;
    $('active-badge-count').innerText = scope.filter(a => a.status === 'ACTIVE').length;
    $('revoked-badge-count').innerText = scope.filter(a => a.status === 'REVOKED').length;
    $('resolved-badge-count').innerText = scope.filter(a => a.status === 'RESOLVED').length;
  }

  let currentProfileId = '20210001';
  function renderProfile(sid) {
    const p = students[sid];
    currentProfileId = sid;
    $('profile-denied').style.display = 'none';
    $('profile-content').style.display = '';
    const a = activeAlertOf(sid);
    $('profile-name').textContent = p.name;
    const tag = $('profile-risk-tag');
    if (a) {
      const label = { CRITICAL: 'NGUY CƠ RẤT CAO', WARNING: 'NGUY CƠ', INFO: 'CẦN THEO DÕI' }[a.severity];
      tag.textContent = `${label} · ${a.severity} (${a.triggers.map(t => t.rule).join(' + ')})`;
      tag.className = `badge ${a.severity === 'CRITICAL' ? 'badge-danger' : a.severity === 'WARNING' ? 'badge-warning' : 'badge-info'}`;
    } else { tag.textContent = 'BÌNH THƯỜNG · không có cảnh báo ACTIVE'; tag.className = 'badge badge-success'; }
    $('profile-id').textContent = sid;
    const set = (k, v) => document.querySelectorAll(`[data-f="${k}"]`).forEach(el => { el.textContent = v; });
    set('cohort', p.cohort); set('major', p.major); set('email', p.email); set('phone', p.phone); set('advisor', p.advisor);
    set('admScore', p.admScore); set('school', p.school); set('rank', p.rank);
    $('profile-cpa').textContent = `${p.cpa.toFixed(2)} / 4.0`;
    $('profile-cpa').className = p.cpa < 2.5 ? 'text-danger' : 'text-success';
    set('gpa', p.gpa.toFixed(2)); set('credits', `${p.creditsAcc} / ${p.creditsDebt} tín chỉ`);
    renderGrades(p.grades);
    const absent = p.lms.absent > RULES.ABSENT;
    renderLastLogin(p.lms.daysInactive, false);
    $('profile-absent').textContent = `${p.lms.absent} buổi${absent ? ' (BR-02: > 3 buổi)' : ''}`;
    $('profile-absent').className = absent ? 'text-danger' : '';
    set('submitRate', p.lms.submitRate); set('forum', p.lms.forum);
    set('careerStatus', p.career.status); set('target', p.career.target); set('soft', p.career.soft); set('alumniRate', p.career.alumniRate);
    $('profile-alert-line').innerHTML = a
      ? `Cảnh báo hiện tại: <code>${a.id}</code> ${sevBadge(a.severity)} — ${esc(reasonText(a))}`
      : 'Không có cảnh báo ACTIVE. ' + (alerts.some(x => x.studentId === sid) ? `Lịch sử: ${alerts.filter(x => x.studentId === sid).map(x => `${x.id} (${x.status})`).join(', ')}` : '');
    $('profile-actions').style.display = role === 'advisor' ? '' : 'none';
    $('profile-search-input').value = sid;
    overlayLive(sid);
  }

  function renderGrades(list, liveCourses) {
    $('profile-grades').innerHTML = list.length ? list.map(g => {
      const cls = g.score < RULES.POOR ? 'text-danger' : g.score < RULES.NEAR ? 'text-warning' : 'text-success';
      const note = g.score < RULES.POOR ? 'BR-01' : g.score < RULES.NEAR ? 'BR-04' : 'Đạt';
      const src = liveCourses && liveCourses.has(`${g.course}|${g.exam}`) ? ' · API' : '';
      return `<li><span>${g.course} (${esc(g.courseName)}) · ${esc(g.exam)}:</span> <strong class="${cls}">${g.score.toFixed(1)} <small>v${g.version} · ${note}${src}</small></strong></li>`;
    }).join('') : '<li><span>Điểm học phần trong kỳ:</span> <strong>Chưa có sự kiện điểm</strong></li>';
  }
  function renderLastLogin(days, live) {
    const inactive = days > RULES.INACTIVE_DAYS;
    $('profile-lastlogin').textContent = `${days} ngày không hoạt động${inactive ? ' (BR-02: > 14 ngày)' : ''}${live ? ' · API' : ''}`;
    $('profile-lastlogin').className = inactive ? 'text-danger' : '';
  }

  // ------------------------------------------------------------------ Hồ sơ 360 nối Mock API (REQ-01)
  // Khi chạy qua Mock API (http://localhost:8000/ui/): điểm, số ngày không hoạt động LMS và Academic Alert lấy từ API
  // (nhánh Stream: EXT-04, EXT-03). Tuyển sinh, việc làm (nhánh Batch: EXT-01, EXT-02) chưa có mock nên vẫn là dữ liệu mẫu.
  // Khi API không chạy: giữ nguyên dữ liệu tĩnh như cũ.
  const API_BASE = location.pathname.indexOf('/ui') === 0 ? '' : (window.MOCK_API_BASE || 'http://localhost:8000');
  const COURSE_NAMES = { IT4350: 'Kiến trúc HTTT', IT4010: 'Hệ thống thông tin quản lý', IT3040: 'Kỹ thuật lập trình' };
  const EXAM_VI = { QUIZ: 'Kiểm tra', MIDTERM: 'Giữa kỳ', FINAL: 'Cuối kỳ' };   // exam_type của DO-03 -> nhãn hiển thị
  let liveSeq = 0;
  function setSourceMode(mode, sid) {
    const live = mode === 'live';
    $('src-grade').textContent = live ? 'Stream · EXT-04 · Mock API' : 'Stream · EXT-04 (CDC)';
    $('src-lms').textContent = live ? 'Stream · EXT-03 · Mock API' : 'Stream · EXT-03 (Webhook)';
    const note = $('profile-live-note');
    if (mode === 'live') {
      note.className = 'profile-live-note live';
      note.innerHTML = `🔗 <strong>Dữ liệu sống từ Mock API</strong> (cập nhật ${nowStr().slice(11)}): điểm học phần, số ngày không hoạt động LMS và cảnh báo lấy từ <code>GET /api/v1/students/${esc(sid)}/profile</code> và <code>GET /api/v1/alerts</code>. ` +
        'Tuyển sinh, việc làm, CPA/GPA, tỷ lệ nộp bài, số buổi vắng: <em>dữ liệu mẫu</em> (nhánh Batch SVC-01 chưa có mock).';
    } else if (mode === 'empty') {
      note.className = 'profile-live-note';
      note.innerHTML = `🔗 Mock API đang chạy nhưng chưa có sự kiện nào của <code>${esc(sid)}</code>: hồ sơ đang hiện <em>dữ liệu mẫu</em>.`;
    } else if (mode === 'err') {
      note.className = 'profile-live-note';
      note.innerHTML = '⚠️ Không đọc được Mock API: hồ sơ đang hiện <em>dữ liệu mẫu</em>.';
    } else {
      note.className = 'profile-live-note';
      note.innerHTML = 'Chế độ độc lập: toàn bộ hồ sơ là <em>dữ liệu mẫu</em>. Mở <code>http://localhost:8000/ui/</code> (chạy Mock API) để điểm, LMS và cảnh báo lấy từ API.';
    }
  }
  function overlayLive(sid) {
    if (!bridgeOn()) { setSourceMode('off', sid); return; }
    const my = ++liveSeq;
    const get = path => fetch(API_BASE + path).then(r => r.json());
    Promise.all([get(`/api/v1/students/${encodeURIComponent(sid)}/profile?optional=1`), get('/api/v1/alerts')])
      .then(([prof, al]) => {
        if (my !== liveSeq || sid !== currentProfileId || $('profile-content').style.display === 'none') return;
        applyLive(sid, prof, al.alerts || []);
      })
      .catch(() => { if (my === liveSeq) setSourceMode('err', sid); });
  }
  function applyLive(sid, prof, apiAlerts) {
    const mine = apiAlerts.filter(a => a.student_id === sid);
    if (prof.exists === false && !mine.length) { setSourceMode('empty', sid); return; }
    // Điểm: mỗi bài thi (course_id, exam_type) là một bản ghi riêng; bản API ghi đè bản tĩnh cùng môn + cùng bài, bài mới thì thêm vào
    const merged = students[sid].grades.map(g => ({ ...g }));
    const liveCourses = new Set();
    (prof.grades || []).forEach(x => {
      const exam = EXAM_VI[x.exam_type] || EXAM_VI.MIDTERM;
      liveCourses.add(`${x.course_id}|${exam}`);
      const g = merged.find(m => m.course === x.course_id && m.exam === exam);
      if (g) Object.assign(g, { score: x.score, version: x.version });
      else merged.push({ course: x.course_id, courseName: COURSE_NAMES[x.course_id] || x.course_id, exam, score: x.score, version: x.version });
    });
    renderGrades(merged, liveCourses);
    if (prof.exists !== false) renderLastLogin((prof.lms || {}).days_inactive || 0, true);
    // Cảnh báo: mỗi sinh viên tối đa 1 Alert ACTIVE (ADR-02 mục 5.1)
    const act = mine.find(a => a.status === 'ACTIVE');
    const tag = $('profile-risk-tag');
    if (act) {
      const label = { CRITICAL: 'NGUY CƠ RẤT CAO', WARNING: 'NGUY CƠ', INFO: 'CẦN THEO DÕI' }[act.severity];
      tag.textContent = `${label} · ${act.severity} (${act.rule})`;
      tag.className = `badge ${act.severity === 'CRITICAL' ? 'badge-danger' : act.severity === 'WARNING' ? 'badge-warning' : 'badge-info'}`;
      $('profile-alert-line').innerHTML = `Cảnh báo hiện tại: <code>${esc(act.alert_id)}</code> ${sevBadge(act.severity)} — ${esc(act.reason)}`;
    } else {
      tag.textContent = 'BÌNH THƯỜNG · không có cảnh báo ACTIVE'; tag.className = 'badge badge-success';
      $('profile-alert-line').innerHTML = 'Không có cảnh báo ACTIVE.' + (mine.length ? ` Lịch sử: ${mine.map(a => `<code>${esc(a.alert_id)}</code> (${esc(a.status)})`).join(', ')}` : '');
    }
    setSourceMode('live', sid);
  }
  // ui_bridge.js báo dữ liệu API vừa đổi -> vẽ lại hồ sơ đang mở
  document.addEventListener('mockapi:changed', e => {
    // Sinh viên có Alert trên API nhưng chưa có trong dữ liệu mẫu (vd. demo từ lần mở trang trước): tạo hồ sơ mẫu
    // để chọn được ở ô "Đăng nhập với tư cách sinh viên"
    const list = (e.detail && e.detail.students) || [];
    let added = false;
    list.forEach(x => { if (!students[x.sid]) { ensureDemoStudent(x.sid, x.name); added = true; } });
    if (added && role === 'student') fillStudentSelect();
    if (role !== 'board' && $('profile-content').style.display !== 'none') overlayLive(currentProfileId);
  });
  // ui_bridge.js báo sinh viên vừa dùng trong kịch bản demo -> tab Hồ sơ 360 mở sẵn sinh viên đó (vai trò Cố vấn)
  document.addEventListener('mockapi:demo-student', e => {
    const { sid, name } = e.detail || {};
    if (!sid || role !== 'advisor') return;
    ensureDemoStudent(sid, name);
    renderProfile(sid);
  });

  function openProfile(sid, fromSearch) {
    const r = canView(sid);
    if (fromSearch || !r.ok) audit(sid, r.ok, r.ok ? 'xem hồ sơ' : r.why);
    if (!r.ok) {
      $('profile-content').style.display = 'none';
      $('profile-denied').style.display = '';
      $('profile-denied-text').textContent = `Truy cập hồ sơ ${sid} bị từ chối: ${r.why}. Lần truy cập này đã được ghi vào nhật ký kiểm toán.`;
      showTab('profile');
      return;
    }
    renderProfile(sid);
    showTab('profile');
  }

  function renderAudit() {
    const box = $('audit-log');
    box.innerHTML = auditLog.length ? auditLog.slice(0, 6).map(e =>
      `<li><small>${e.at}</small> · ${esc(e.user)} (${esc(e.role)}) → <code>${esc(e.sid)}</code> · ${e.ok ? '<span class="text-success">CHO PHÉP</span>' : `<span class="text-danger">TỪ CHỐI</span> — ${esc(e.why)}`}</li>`).join('')
      : '<li><small class="text-muted">Chưa có lượt tra cứu nào.</small></li>';
  }

  function renderAll() { renderKpis(); renderRiskTable(); renderAlertsTable(); if (role !== 'board' && $('profile-content').style.display !== 'none') renderProfile(currentProfileId); }

  // ------------------------------------------------------------------ toast (thay cho alert() của trình duyệt)
  function showToast(title, message, sub, type = 'danger') {
    const t = document.createElement('div');
    t.className = `toast toast-${type}`;
    t.innerHTML = `<div class="toast-icon">${type === 'danger' ? '🚨' : type === 'warning' ? '⚠️' : type === 'info' ? 'ℹ️' : '✅'}</div>
      <div class="toast-body"><strong>${esc(title)}</strong><p>${esc(message)}</p><small>${esc(sub)}</small></div>`;
    $('toast-container').appendChild(t);
    setTimeout(() => { t.style.opacity = '0'; t.style.transition = 'opacity 0.5s ease'; setTimeout(() => t.remove(), 500); }, 6000);
  }

  // ------------------------------------------------------------------ nút giả lập nguồn dữ liệu
  let lastEvent = null, lastDemoSid = null;
  const COURSE = { id: 'IT4350', name: 'Kiến trúc HTTT' };

  // REQ-02: Grading System phát điểm giữa kỳ 2.0 cho một sinh viên đang học bình thường
  $('btn-demo-trigger').addEventListener('click', () => {
    const sid = makeDemoStudent();
    const evt = { event_id: `GRD-${COURSE.id}-${sid}-v1`, event_type: 'GRADE_SUBMITTED', student_id: sid, course_id: COURSE.id, course_name: COURSE.name, exam_type: 'Giữa kỳ', score: 2.0, version: 1 };
    const r = ingestGrade(evt);
    lastEvent = evt; lastDemoSid = sid;
    renderAll();
    if (r.kind === 'created') {
      showToast('PHÁT HIỆN CẢNH BÁO HỌC VỤ MỚI',
        `${students[sid].name} (${sid}) vừa nhận điểm giữa kỳ ${COURSE.id} = 2.0. Fast Alerting Engine áp luật BR-01 và tạo ${r.alert.id} (${r.alert.severity}).`,
        `⏱️ Từ sự kiện đến UI: ${r.alert.latency.toFixed(1)} giây (mô phỏng) · Email nhắc tới ${students[sid].email} đã xếp hàng`, 'danger');
    } else {
      showToast('ĐÃ CẬP NHẬT CẢNH BÁO', `Sinh viên ${sid} đã có cảnh báo ACTIVE: không tạo bản ghi mới (${r.kind}).`, 'Mỗi sinh viên tối đa 1 Alert ACTIVE', 'warning');
    }
  });

  // REQ-03 (A): mạng chập chờn, Grading System gửi lại đúng bản tin vừa rồi
  $('btn-demo-duplicate').addEventListener('click', () => {
    if (bridgeOn()) { $('tv3-dup').click(); return; }
    if (!lastEvent) { showToast('CHƯA CÓ BẢN TIN ĐỂ GỬI LẠI', 'Hãy bấm "Giả lập: Điểm giữa kỳ < 3.0" trước.', 'Nút này gửi lại đúng bản tin điểm gần nhất', 'warning'); return; }
    const before = alerts.length;
    const r = ingestGrade(lastEvent);
    renderAll();
    showToast('BẢN TIN TRÙNG ĐÃ BỊ CHẶN (REQ-03)',
      `event_id ${lastEvent.event_id} đã được xử lý trước đó: ${r.kind === 'duplicate' ? 'is_duplicate = true' : r.kind}. Số Alert: ${before} → ${alerts.length}.`,
      'Không tạo cảnh báo mới, không ghi đè hồ sơ, không gửi thêm email', 'success');
  });

  // REQ-03 (B): giảng viên đính chính điểm của sinh viên vừa bị cảnh báo
  $('btn-demo-revoke').addEventListener('click', () => {
    const sid = lastDemoSid && activeAlertOf(lastDemoSid) ? lastDemoSid : null;
    if (!sid) { showToast('CHƯA CÓ CẢNH BÁO ĐỂ THU HỒI', 'Hãy bấm "Giả lập: Điểm giữa kỳ < 3.0" trước; nút này sửa điểm của chính sinh viên vừa bị cảnh báo.', 'Muốn xem trường hợp hạ mức, dùng kịch bản ở tab Cảnh báo nhanh', 'warning'); return; }
    applyCorrection(sid, COURSE.id, 8.0);
  });

  function applyCorrection(sid, course, score) {
    const g = students[sid].grades.find(x => x.course === course);
    const evt = { event_id: `GRD-${course}-${sid}-v${g.version + 1}`, event_type: 'GRADE_UPDATED', student_id: sid, course_id: course, course_name: g.courseName, exam_type: g.exam, score, version: g.version + 1 };
    const old = g.score;
    const r = ingestGrade(evt);
    lastEvent = evt;
    renderAll();
    const name = `${students[sid].name} (${sid})`;
    if (r.kind === 'revoked') {
      showToast('THU HỒI CẢNH BÁO TỰ ĐỘNG (REQ-03)', `Giảng viên sửa điểm ${course} của ${name} từ ${old.toFixed(1)} thành ${score.toFixed(1)}. Không còn luật nào đúng nên ${r.alert.id} chuyển ACTIVE → REVOKED; hồ sơ 360 đã nhận điểm mới.`,
        `⏱️ Thu hồi sau ${simLatency().toFixed(1)} giây (mô phỏng)`, 'success');
    } else if (r.kind === 'downgraded') {
      showToast('HẠ MỨC CẢNH BÁO, KHÔNG THU HỒI (REQ-03)', `Điểm ${course} của ${name} sửa từ ${old.toFixed(1)} thành ${score.toFixed(1)}. ${r.alert.id} hạ ${r.before} → ${r.alert.severity} vì vẫn còn: ${reasonText(r.alert)}.`,
        'Đúng bảng chuyển trạng thái ADR-02 mục 5.4', 'warning');
    } else {
      showToast('ĐÃ ÁP DỤNG ĐIỂM ĐÍNH CHÍNH', `Kết quả: ${r.kind}.`, '', 'info');
    }
  }

  // Kịch bản bổ sung ở tab Cảnh báo nhanh
  $('btn-scn-downgrade').addEventListener('click', () => {
    const a = activeAlertOf('20210001');
    if (!a || a.severity !== 'CRITICAL') { showToast('KỊCH BẢN ĐÃ CHẠY', 'Cảnh báo của Nguyễn Văn An đã được hạ mức. Tải lại trang để chạy lại từ đầu.', '', 'info'); return; }
    applyCorrection('20210001', 'IT4350', 8.0);
  });
  $('btn-scn-stale').addEventListener('click', () => {
    const g = students['20210001'].grades.find(x => x.course === 'IT4350');
    if (g.version < 2) { showToast('CHƯA CÓ PHIÊN BẢN MỚI', 'Hãy chạy kịch bản "Sửa điểm An 2.5 → 8.0" trước để có version 2.', '', 'warning'); return; }
    const evt = { event_id: 'GRD-IT4350-20210001-late-v1', event_type: 'GRADE_SUBMITTED', student_id: '20210001', course_id: 'IT4350', course_name: g.courseName, exam_type: g.exam, score: 2.5, version: 1 };
    const r = ingestGrade(evt);
    renderAll();
    showToast('BẢN TIN CŨ ĐẾN MUỘN ĐÃ BỊ BỎ QUA', `Bản tin version 1 (điểm 2.5) đến sau version ${g.version}: ${r.kind === 'stale' ? 'is_stale = true' : r.kind}. Điểm vẫn là ${g.score.toFixed(1)}, cảnh báo không đổi.`, 'NFR-05: không để điểm cũ ghi đè điểm mới', 'success');
  });
  $('btn-scn-lms').addEventListener('click', () => {
    const s = students['20210112'];
    if (s.lms.daysInactive > RULES.INACTIVE_DAYS) { showToast('KỊCH BẢN ĐÃ CHẠY', 'Lê Hoàng Cường đã ở mức CRITICAL. Tải lại trang để chạy lại.', '', 'info'); return; }
    s.lms.daysInactive = 15;
    const r = reconcile('20210112', 'bộ hẹn giờ BR-02 phát hiện 15 ngày không hoạt động LMS');
    renderAll();
    showToast('BỘ HẸN GIỜ BR-02: NÂNG MỨC CẢNH BÁO', `Lê Hoàng Cường (20210112) không hoạt động LMS 15 ngày, đang có điểm IT4010 = 2.0 → ${r.alert.id} ${r.before} → ${r.alert.severity} (BR-03). Không tạo bản ghi trùng.`, 'FR-08, FR-09', 'danger');
  });

  // ------------------------------------------------------------------ xử lý cảnh báo của Cố vấn (FR-14)
  let resolvingId = null;
  function openResolve(alertId) {
    const a = alerts.find(x => x.id === alertId);
    resolvingId = alertId;
    $('modal-alert-info').innerHTML = `<code>${a.id}</code> ${sevBadge(a.severity)} — <strong>${esc(students[a.studentId].name)}</strong> (${a.studentId})<br><small>${esc(reasonText(a))}</small>`;
    $('modal-note').value = `Đã gặp ${students[a.studentId].name} tại văn phòng cố vấn; thống nhất kế hoạch ôn tập và theo dõi lại sau 2 tuần.`;
    $('resolve-modal').classList.add('open');
  }
  $('modal-cancel').addEventListener('click', () => $('resolve-modal').classList.remove('open'));
  $('modal-confirm').addEventListener('click', () => {
    const a = alerts.find(x => x.id === resolvingId);
    if (a && a.status === 'ACTIVE') {
      const at = nowStr(), action = $('modal-action').value;
      Object.assign(a, { status: 'RESOLVED', resolvedBy: ADVISOR, resolvedAt: at, action });
      a.history.push({ at, by: ADVISOR, text: `RESOLVED (${action}): ${$('modal-note').value}` });
      renderAll();
      showToast('ĐÃ ĐÓNG CẢNH BÁO (RESOLVED)', `${a.id} của ${students[a.studentId].name} chuyển ACTIVE → RESOLVED.`, `Ghi nhận: ${ADVISOR}, ${at}`, 'success');
    }
    $('resolve-modal').classList.remove('open');
  });

  // Ủy quyền click cho các nút được vẽ động
  document.addEventListener('click', e => {
    const v = e.target.closest('[data-view]');
    if (v) { openProfile(v.getAttribute('data-view'), false); return; }
    const r = e.target.closest('[data-resolve]');
    if (r) openResolve(r.getAttribute('data-resolve'));
  });

  // Tra cứu theo MSSV (FR-06) có kiểm tra quyền (FR-15)
  $('profile-search').addEventListener('submit', e => {
    e.preventDefault();
    const sid = $('profile-search-input').value.trim();
    if (sid) openProfile(sid, true);
  });

  $('btn-email').addEventListener('click', () => {
    const s = students[currentProfileId];
    showToast('ĐÃ XẾP HÀNG EMAIL MỜI TƯ VẤN', `Gửi tới ${s.email}.`, 'SVC-05 Notification: tối đa 1 thư nhắc / giờ / sinh viên (NFR-07)', 'success');
  });
  $('btn-appointment').addEventListener('click', () => {
    const a = activeAlertOf(currentProfileId);
    if (a) openResolve(a.id);
    else showToast('ĐÃ TẠO LỊCH HẸN', `Hẹn tư vấn với ${students[currentProfileId].name}: Thứ Năm 09:30, phòng 802 nhà B1.`, 'Không có cảnh báo ACTIVE cần đóng', 'success');
  });

  // ------------------------------------------------------------------ đổi vai trò (FR-15)
  // Vai trò Sinh viên: chọn đăng nhập với tư cách sinh viên nào (mặc định 20210001).
  // Danh sách lấy từ chính Student 360, nên sinh viên demo (vd. Đỗ Khánh Linh 20210301) xuất hiện sau khi đã chạy demo.
  function setStudentSelf(sid) {
    const s = students[sid];
    if (!s) return;
    ROLES.student.self = sid;
    ROLES.student.user = s.name;
    ROLES.student.sub = `Sinh viên ${s.classMajor} (${sid})`;
    document.body.dataset.studentId = sid;
  }
  function fillStudentSelect() {
    const sel = $('student-select');
    sel.innerHTML = Object.keys(students).sort()
      .map(sid => `<option value="${sid}">${esc(students[sid].name)} (${sid})</option>`).join('');
    sel.value = ROLES.student.self;
  }

  function applyRole() {
    const R = ROLES[role];
    $('user-name').innerText = R.user; $('user-sub').innerText = R.sub; $('user-avatar').innerText = R.avatar;
    document.querySelectorAll('.nav-item').forEach(n => { n.style.display = R.tabs.includes(n.getAttribute('data-tab')) ? '' : 'none'; });
    document.body.dataset.role = role;
    $('student-switch').style.display = role === 'student' ? '' : 'none';
    if (role === 'student') { fillStudentSelect(); renderProfile(R.self); audit(R.self, true, 'xem hồ sơ của chính mình'); }
    renderAll();
    showTab(R.tabs[0]);
  }

  $('role-select').addEventListener('change', e => {
    role = e.target.value;
    applyRole();
    showToast(`ĐANG XEM VỚI VAI TRÒ: ${ROLES[role].label.toUpperCase()}`,
      role === 'advisor' ? 'Thấy toàn bộ sinh viên được phân công, có quyền xử lý cảnh báo.'
        : role === 'student' ? `Chỉ thấy hồ sơ và cảnh báo của chính mình (${ROLES.student.self}).`
        : 'Chỉ thấy số liệu tổng hợp toàn trường, không xem được hồ sơ cá nhân.',
      'FR-15 · Phân quyền theo vai trò', 'info');
  });

  $('student-select').addEventListener('change', e => {
    setStudentSelf(e.target.value);
    applyRole();
    showToast('ĐÃ ĐỔI SINH VIÊN ĐĂNG NHẬP', `${ROLES.student.user} (${ROLES.student.self}): chỉ thấy hồ sơ và cảnh báo của chính mình.`, 'FR-15 · Phân quyền theo vai trò', 'info');
  });

  // ------------------------------------------------------------------ khởi tạo
  document.body.dataset.role = role;
  document.body.dataset.studentId = ROLES.student.self;
  renderProfile('20210001');
  renderAudit();
  renderAll();
  // Khi Mock API kết nối (ui_bridge.js chèn #tv3-panel), vẽ lại số liệu phần còn lại cho khớp
  // và đếm "Sinh viên có nguy cơ" theo chính bảng Alert do Mock API trả về.
  const syncRiskFromBridge = () => {
    if (!bridgeOn() || role === 'board') return;
    const ids = new Set([...$('alerts-tbody').querySelectorAll('tr')]
      .filter(tr => /ACTIVE/.test(tr.cells[6] ? tr.cells[6].innerText : ''))
      .map(tr => (tr.cells[2].querySelector('code') || {}).innerText));
    $('kpi-risk-count').innerText = String(ids.size);
    $('kpi-risk-sub').innerText = 'Đếm theo Alert ACTIVE từ Mock API';
  };
  const obs = new MutationObserver(() => { if (bridgeOn()) { obs.disconnect(); renderKpis(); syncRiskFromBridge(); } });
  obs.observe(document.body, { childList: true, subtree: true });
  new MutationObserver(syncRiskFromBridge).observe($('alerts-tbody'), { childList: true });
});
