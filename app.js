(function () {
  'use strict';
  document.documentElement.classList.add('js');

  var $ = function (id) { return document.getElementById(id); };
  var RM = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var J = window.JOBS || [], DAY = 864e5;
  var DIRS = ['游戏交互/UI', 'HMI/座舱 UX', '动效', '3D/技术美术', '产品/体验设计'];

  /* ---------- category icons & colors (same paths as the generator) ---------- */
  function svg(body) {
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + body + '</svg>';
  }
  var CAT_ICON = {
    '游戏交互/UI': svg('<rect x="2.5" y="6.5" width="19" height="11" rx="5.5"/><path d="M7 10v4M5 12h4"/><circle cx="15.3" cy="11" r=".95" fill="currentColor" stroke="none"/><circle cx="17.8" cy="13.6" r=".95" fill="currentColor" stroke="none"/>'),
    'HMI/座舱 UX': svg('<rect x="2.5" y="4.5" width="19" height="12" rx="2.8"/><path d="M8 21h8M12 16.5V21"/><path d="M6.5 11.6h3l1.5-2.6 2 5.2 1.5-2.6h3"/>'),
    '动效': svg('<path d="M3 12c3-7 6 7 9 0s6 7 9 0"/>'),
    '3D/技术美术': svg('<path d="M12 2.8 20 7.4v9.2L12 21.2 4 16.6V7.4L12 2.8Z"/><path d="M4 7.4 12 12l8-4.6M12 12v9.2"/>'),
    '产品/体验设计': svg('<path d="M12 19l7-7 3 3-7 7-3-3z"/><path d="M18 13l-1.5-7.5L2 2l3.5 14.5L13 18l5-5z"/><path d="M2 2l7.6 7.6"/><circle cx="11" cy="11" r="2"/>')
  };
  var CAT_COLOR = { '游戏交互/UI': '#2997ff', 'HMI/座舱 UX': '#64d2ff', '动效': '#ff9f0a', '3D/技术美术': '#30d158', '产品/体验设计': '#ff375f' };
  var CO_META = {
    'Riot Games': ['#2997ff', 'Ri'], 'Scopely': ['#30d158', 'Sc'], 'Roblox': ['#ff9f0a', 'Ro'],
    'Epic Games': ['#64d2ff', 'Ep'], 'Sony Interactive Entertainment': ['#ff375f', 'So'], 'Motional': ['#5e5ce6', 'Mo']
  };
  function coMeta(n) { return CO_META[n] || ['#8e8e93', String(n || '?').slice(0, 2)]; }
  var EXTERNAL = svg('<path d="M7 17 17 7M8 7h9v9"/>');

  /* ------------------------------ jobs data ------------------------------ */
  function region(l) {
    if (/China|上海|北京|广州|深圳|杭州|成都/.test(l)) return '中国';
    if (/Multiple/.test(l)) return '多地';
    if (/United States|USA|Canada|California|Pennsylvania|Carolina|CA -|US -/.test(l)) return '北美';
    if (/Spain|UK|Germany|France|Ireland/.test(l)) return '欧洲';
    if (/Japan|Australia|Malaysia|Singapore|Korea/.test(l)) return '亚太';
    if (/Brazil|Mexico/.test(l)) return '拉美';
    return '其他';
  }
  function startOfToday() { var d = new Date(); return Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()); }
  function dnum(s) { var p = String(s).split('-'); return Date.UTC(+p[0], +p[1] - 1, +p[2]); }
  var T0 = startOfToday();
  J.forEach(function (j) {
    j.region = region(j.location);
    j.age = Math.round((T0 - dnum(j.updated)) / DAY);
    j.st = j.age > 60 ? '下架' : j.age > 30 ? '待复核' : j.age <= 7 ? '新' : '有效';
  });
  var ST_CLASS = { '新': 's-new', '有效': 's-ok', '待复核': 's-chk', '下架': 's-off' };
  var ST_ORDER = { '新': 0, '有效': 1, '待复核': 2, '下架': 3 };

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }
  function fmtAge(a) { return a <= 0 ? '今天' : a + ' 天前'; }

  var snapAge = window.SNAP ? Math.round((T0 - dnum(window.SNAP.slice(0, 10))) / DAY) : 0;
  if (snapAge >= 2) {
    var staleEl = $('stale');
    if (staleEl) {
      staleEl.hidden = false;
      staleEl.textContent = '注意：这份快照抓取于 ' + window.SNAP + '（上海时间），已过去 ' + snapAge + ' 天。岗位可能已经关闭，请点开来源核对；状态按今天重新计算。';
    }
  }

  /* ------------------------------- filters ------------------------------- */
  var sortKey = 'updated', sortDir = 1; // updated asc = newest first
  var cur = [];

  function filt() {
    var dirs = [].map.call(document.querySelectorAll('#fDir input:checked'), function (i) { return i.value; });
    var c = $('fCity').value, s = $('fSen').value, a = +$('fAge').value, cr = $('fCred').value;
    var q = $('fQ').value.trim().toLowerCase(), ex = $('fEx').checked, off = $('fOff').checked;
    var out = J.filter(function (j) {
      if (dirs.indexOf(j.category) < 0) return false;
      if (c !== 'all' && j.region !== c) return false;
      if (s !== 'all' && j.seniority !== s) return false;
      if (j.age > a) return false;
      if (cr !== 'all' && j.credibility !== cr) return false;
      if (!ex && j.sample) return false;
      if (!off && j.st === '下架') return false;
      if (q && (j.company + ' ' + j.title).toLowerCase().indexOf(q) < 0) return false;
      return true;
    });
    if ($('fGrp').checked) {
      var seen = {}, res = [];
      out.forEach(function (j) {
        var k = j.group || j.id;
        if (seen[k]) { seen[k].n++; seen[k].locs.push(j.location); return; }
        var o = Object.assign({}, j, { n: 1, locs: [j.location] });
        seen[k] = o; res.push(o);
      });
      out = res;
    } else {
      out = out.map(function (j) { return Object.assign({}, j, { n: 1, locs: [j.location] }); });
    }
    out.sort(function (x, y) {
      if (x.sample !== y.sample) return x.sample ? 1 : -1;
      var r = 0;
      if (sortKey === 'updated' || sortKey === 'st') {
        r = sortKey === 'st' ? (ST_ORDER[x.st] - ST_ORDER[y.st]) || (x.age - y.age) : (x.age - y.age);
      } else if (sortKey === 'company') r = x.company.localeCompare(y.company, 'zh') || x.age - y.age;
      else if (sortKey === 'title') r = x.title.localeCompare(y.title, 'en');
      else if (sortKey === 'category') r = DIRS.indexOf(x.category) - DIRS.indexOf(y.category);
      else if (sortKey === 'seniority') r = x.seniority.localeCompare(y.seniority, 'zh');
      else if (sortKey === 'location') r = x.location.localeCompare(y.location, 'en');
      return r * sortDir || x.company.localeCompare(y.company, 'en');
    });
    return out;
  }

  function render() {
    cur = filt();
    var real = cur.filter(function (j) { return !j.sample; });
    var u = $('fGrp').checked ? '组' : '条';
    var m = [
      [cur.length, u + '（当前筛选）', 'accent'],
      [real.length, u + '真实岗位', ''],
      [real.filter(function (j) { return j.st === '新'; }).length, u + ' 7 天内更新', ''],
      [real.filter(function (j) { return j.st === '待复核' || j.st === '下架'; }).length, u + '需复核或已下架', ''],
      [cur.length - real.length, u + '示例数据', '']
    ];
    $('meters').innerHTML = m.map(function (x) {
      return '<div class="tool-stat ' + x[2] + '"><b>' + x[0] + '</b><span>' + x[1] + '</span></div>';
    }).join('');

    $('jobB').innerHTML = cur.length ? cur.map(function (j) {
      var cm = coMeta(j.company);
      var loc = j.n > 1 ? esc(j.locs[0]) + ' <span class="grpn">等 ' + j.n + ' 地</span>' : esc(j.location);
      var t = j.sample
        ? '<span class="exb">示例</span> ' + esc(j.title.replace(/^【示例】/, ''))
        : '<a class="t-link" href="' + esc(j.url) + '" target="_blank" rel="noopener">' + esc(j.title) + EXTERNAL + '</a>';
      var tsub = '<span class="t-sub">' + esc(j.category) + ' · ' + esc(j.seniority) + ' · ' + (j.n > 1 ? esc(j.locs[0]) + ' 等 ' + j.n + ' 地' : esc(j.location)) + '</span>';
      var tco = '<span class="t-co"><span class="co-avatar" style="--co:' + cm[0] + '">' + cm[1] + '</span>' + esc(j.company) + ' · ' + esc(j.updated) + ' · ' + fmtAge(j.age) + '</span>';
      var src = j.sample ? '示例数据（非真实岗位）' : 'A 官方 · Greenhouse';
      var cat = '<span class="cat-tag" style="--c:' + (CAT_COLOR[j.category] || '#8e8e93') + '">' + (CAT_ICON[j.category] || '') + esc(j.category) + '</span>';
      return '<tr class="' + (j.sample ? 'ex' : '') + '">' +
        '<td><span class="pill ' + ST_CLASS[j.st] + '">' + j.st + '</span></td>' +
        '<td><span class="co"><span class="co-avatar" style="--co:' + cm[0] + '" aria-hidden="true">' + cm[1] + '</span><span class="co-name">' + esc(j.company) + '</span></span></td>' +
        '<td class="t">' + tco + t + tsub + '</td>' +
        '<td>' + cat + '</td>' +
        '<td>' + esc(j.seniority) + '</td>' +
        '<td><span class="loc">' + loc + '<span class="region">' + esc(j.region) + '</span></span></td>' +
        '<td><span class="date-cell">' + esc(j.updated) + '<small>' + fmtAge(j.age) + '</small></span></td>' +
        '<td><span class="date-cell">' + esc(String(j.last_verified).split(' ')[0]) + (String(j.last_verified).indexOf(' ') > 0 ? '<small>' + esc(String(j.last_verified).split(' ')[1]) + '</small>' : '') + '</span></td>' +
        '<td class="small">' + esc(src) + '</td>' +
        '<td class="small">' + esc(j.referral || '无') + '</td></tr>';
    }).join('') : '<tr class="empty"><td colspan="10">没有符合条件的岗位。试试放宽地区或更新时间，或打开「显示示例数据」。</td></tr>';
  }

  ['fCity', 'fSen', 'fAge', 'fCred', 'fEx', 'fGrp', 'fOff'].forEach(function (id) {
    var el = $(id); if (el) el.addEventListener('change', render);
  });
  if ($('fQ')) $('fQ').addEventListener('input', render);
  if ($('fDir')) $('fDir').addEventListener('change', render);

  /* table sorting */
  var ths = document.querySelectorAll('#jobT th.sortable');
  [].forEach.call(ths, function (th) {
    function apply() {
      [].forEach.call(ths, function (x) { x.removeAttribute('aria-sort'); });
      th.setAttribute('aria-sort', sortDir === 1 ? 'ascending' : 'descending');
      render();
    }
    th.addEventListener('click', function () {
      var k = th.getAttribute('data-sort');
      if (sortKey === k) sortDir = -sortDir; else { sortKey = k; sortDir = 1; }
      apply();
    });
    th.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); th.click(); }
    });
    th.setAttribute('tabindex', '0');
    th.setAttribute('role', 'button');
  });
  var updTh = document.querySelector('#jobT th[data-sort="updated"]');
  if (updTh) updTh.setAttribute('aria-sort', 'ascending');

  /* --------------------------- CSV / brief / copy ------------------------ */
  function dl(name, text, type) {
    var b = new Blob([text], { type: type });
    var a = document.createElement('a');
    a.href = URL.createObjectURL(b); a.download = name;
    document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 600);
  }
  function csvq(v) {
    v = String(v == null ? '' : v);
    return /[",\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v;
  }
  if ($('csv')) $('csv').onclick = function () {
    var h = ['状态', '公司', '岗位', '方向', '资深度', '地点', '合并地点数', '首发', '更新', '来源链接', '来源', '可信度', '抓取时间', '最后核验', '内推', '是否示例'];
    var rows = cur.map(function (j) {
      return [j.st, j.company, j.title, j.category, j.seniority, j.locs.join(' / '), j.n, j.first_published, j.updated, j.url, j.source, j.credibility, j.fetched_at, j.last_verified, j.referral || '无', j.sample ? '是' : '否'];
    });
    dl('game-hmi-jobs-' + new Date().toISOString().slice(0, 10) + '.csv',
      '\ufeff' + [h].concat(rows).map(function (r) { return r.map(csvq).join(','); }).join('\n'), 'text/csv;charset=utf-8');
  };
  if ($('briefBtn')) $('briefBtn').onclick = function () {
    var real = cur.filter(function (j) { return !j.sample && j.st !== '下架'; });
    var d = new Date();
    var ds = d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
    var L = ['【游戏交互 / HMI 设计岗位日报 · ' + ds + '】（草稿，发布前逐条核对）', '',
      '今日筛选：' + real.length + ' 组岗位（已合并同岗多地），其中 7 天内更新 ' + real.filter(function (j) { return j.st === '新'; }).length + ' 组；待复核 ' + real.filter(function (j) { return j.st === '待复核'; }).length + ' 组。', ''];
    DIRS.forEach(function (dr) {
      var xs = real.filter(function (j) { return j.category === dr; });
      if (!xs.length) return;
      L.push('■ ' + dr + '（' + xs.length + '）');
      xs.slice(0, 8).forEach(function (j) {
        L.push('· ' + j.company + '｜' + j.title + '｜' + j.locs[0] + (j.n > 1 ? ' 等 ' + j.n + ' 地' : '') + '｜更新 ' + j.updated + (j.st === '待复核' ? '｜待复核' : ''));
        L.push('  来源：' + j.url);
      });
      if (xs.length > 8) L.push('  …另有 ' + (xs.length - 8) + ' 组，见完整表');
      L.push('');
    });
    L.push('说明：以上岗位均来自企业官方公开招聘页，抓取于 ' + (window.SNAP || '') + '（上海时间），请以来源页为准。本表不提供内推承诺，不收集任何个人信息。');
    $('briefOut').hidden = false; $('briefOut').textContent = L.join('\n'); $('copy').hidden = false;
  };
  if ($('copy')) $('copy').onclick = function () {
    var t = $('briefOut').textContent;
    var done = function () { $('copy').textContent = '已复制'; setTimeout(function () { $('copy').innerHTML = svg('<rect x="8.5" y="8.5" width="11.5" height="11.5" rx="2.5"/><path d="M15.5 8.5V6A2.5 2.5 0 0 0 13 3.5H6A2.5 2.5 0 0 0 3.5 6v7A2.5 2.5 0 0 0 6 15.5h2.5"/>') + '复制简报'; }, 1600); };
    (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).then(done, function () { dl('daily-brief.txt', t, 'text/plain;charset=utf-8'); });
  };
  render();

  /* --------------------------- branch flow diagram ----------------------- */
  var PATHS = {
    n: ['in', 'parse', 'gen', 'val', 'gate', 'out'],
    t: ['in', 'parse', 'gen', 'local', 'val', 'gate', 'out'],
    r: ['in', 'parse', 'gen', 'val', 'gate', 'regen', 'val', 'gate', 'out']
  };
  var NOTE = {
    n: '正常执行：来源清单先过 robots 审计 → 按每源 1 秒间隔抓取官方接口快照 → 远程模型把岗位标题归到五个方向 → 去重并判断过期 → 人只核对新增和状态变化 → 发布日更表和简报草稿。',
    t: '模型超时：归类请求失败时改用本地关键词规则（build_dataset.py 的正则，本站现有数据就是这样归类的），标记「待人工确认方向」，流程不中断。',
    r: '人工退回：核对时发现归类错误或岗位已关闭，只把这一条退回重核（重新抓来源、重新归类），其余条目照常发布；同一条退回 2 次就人工处理（退回机制参照方向 06 的 LangGraph interrupt 实测，本方向为设计，未单独实测）。'
  };
  var bsvg = document.querySelector('.branch-svg'), bc = 'n', timer = null;
  if (bsvg) {
    [].forEach.call(bsvg.querySelectorAll('.e'), function (e) {
      e.dataset.base = Array.prototype.filter.call(e.classList, function (c) { return c === 'n' || c === 't' || c === 'r'; }).join(' ');
    });
    var lit = function (b, upto) {
      var p = PATHS[b], n = (upto == null) ? p.length : upto;
      [].forEach.call(bsvg.querySelectorAll('.e'), function (e) { e.setAttribute('class', 'e ' + (e.dataset.base || '')); });
      [].forEach.call(bsvg.querySelectorAll('.nd'), function (g) { g.setAttribute('class', 'nd'); });
      for (var i = 0; i < n; i++) {
        var g = bsvg.querySelector('.nd[data-n="' + p[i] + '"]');
        if (g) g.setAttribute('class', 'nd lit' + ((p[i] === 'local' || p[i] === 'regen') ? ' warn' : '') + (i === n - 1 && upto != null ? ' cur' : ''));
        if (i > 0) {
          var e = bsvg.querySelector('.e[data-a="' + p[i - 1] + '"][data-b="' + p[i] + '"]');
          if (e) e.setAttribute('class', 'e ' + (e.dataset.base || '') + ' lit-' + b);
        }
      }
      $('branchNote').textContent = NOTE[b];
    };
    [].forEach.call(document.querySelectorAll('.flow-tabs button[data-b]'), function (btn) {
      btn.onclick = function () {
        clearInterval(timer); bc = btn.getAttribute('data-b');
        [].forEach.call(document.querySelectorAll('.flow-tabs button[data-b]'), function (x) {
          var on = x === btn; x.className = on ? 'on' : ''; x.setAttribute('aria-selected', on ? 'true' : 'false');
        });
        lit(bc);
      };
    });
    if ($('stepBtn')) $('stepBtn').onclick = function () {
      clearInterval(timer);
      if (RM) { lit(bc); return; }
      var k = 1; lit(bc, k);
      timer = setInterval(function () {
        k++; if (k > PATHS[bc].length) { clearInterval(timer); lit(bc); return; }
        lit(bc, k);
      }, 700);
    };
    lit('n');
  }

  /* ------------------------- GitHub projects controls -------------------- */
  var pchart = $('pchart');
  var cardsWrap = document.querySelector('.cards2');
  function applyProjectFilter(f) {
    [].forEach.call(document.querySelectorAll('.prow'), function (r) {
      r.classList.toggle('hide', f !== 'all' && r.getAttribute('data-status') !== f);
    });
    [].forEach.call(document.querySelectorAll('.pcard'), function (r) {
      r.classList.toggle('hide', f !== 'all' && r.getAttribute('data-status') !== f);
    });
  }
  [].forEach.call(document.querySelectorAll('[data-pfilter]'), function (btn) {
    btn.onclick = function () {
      [].forEach.call(document.querySelectorAll('[data-pfilter]'), function (x) { x.classList.toggle('on', x === btn); });
      applyProjectFilter(btn.getAttribute('data-pfilter'));
    };
  });
  [].forEach.call(document.querySelectorAll('[data-psort]'), function (btn) {
    btn.onclick = function () {
      [].forEach.call(document.querySelectorAll('[data-psort]'), function (x) { x.classList.toggle('on', x === btn); });
      var key = btn.getAttribute('data-psort');
      var cmp = function (a, b) { return key === 'stars' ? (+b.getAttribute('data-stars') - +a.getAttribute('data-stars')) || (+a.getAttribute('data-rank') - +b.getAttribute('data-rank')) : (+b.getAttribute('data-score') - +a.getAttribute('data-score')) || (+a.getAttribute('data-rank') - +b.getAttribute('data-rank')); };
      if (pchart) [].slice.call(pchart.children).sort(cmp).forEach(function (n) { pchart.appendChild(n); });
      if (cardsWrap) [].slice.call(cardsWrap.children).sort(cmp).forEach(function (n) { cardsWrap.appendChild(n); });
    };
  });
  /* deep-link to a project card and open it */
  function openHashCard() {
    var h = location.hash;
    if (!/^#r\d{2}$/.test(h)) return;
    var card = document.querySelector(h);
    if (!card) return;
    var details = card.querySelector('details');
    if (details) details.open = true;
    var f = document.querySelector('[data-pfilter="all"]');
    if (card.classList.contains('hide') && f) f.click();
    setTimeout(function () {
      var y = card.getBoundingClientRect().top + window.pageYOffset - 110;
      window.scrollTo({ top: y, behavior: 'instant' });
      card.classList.add('in');
      window.dispatchEvent(new Event('scroll'));
    }, 80);
  }
  window.addEventListener('hashchange', openHashCard);
  setTimeout(openHashCard, 120);

  /* copy command buttons + keep links inside summary from toggling */
  [].forEach.call(document.querySelectorAll('.copy-btn'), function (b) {
    b.addEventListener('click', function (e) {
      e.preventDefault(); e.stopPropagation();
      var cmd = b.parentNode.textContent.replace(b.textContent, '').trim();
      var ok = function () {
        var old = b.innerHTML; b.innerHTML = svg('<path d="M20 6 9 17l-5-5"/>');
        setTimeout(function () { b.innerHTML = old; }, 1500);
      };
      if (navigator.clipboard) navigator.clipboard.writeText(cmd).then(ok, function () {}); else ok();
    });
  });
  [].forEach.call(document.querySelectorAll('.pcard summary a'), function (a) {
    a.addEventListener('click', function (e) { e.stopPropagation(); });
  });

  /* ------------------------------ refs filter ---------------------------- */
  [].forEach.call(document.querySelectorAll('#refTools button[data-rcat]'), function (btn) {
    btn.onclick = function () {
      [].forEach.call(document.querySelectorAll('#refTools button[data-rcat]'), function (x) { x.classList.toggle('on', x === btn); });
      var c = btn.getAttribute('data-rcat');
      [].forEach.call(document.querySelectorAll('#refList .ref-item'), function (it) {
        it.classList.toggle('hide', c !== 'all' && it.getAttribute('data-rcat') !== c);
      });
    };
  });

  /* --------------------------- reveal on scroll -------------------------- */
  var pendingReveal = [].slice.call(document.querySelectorAll('.reveal, .card, .insight'));
  var pendingCounters = [].slice.call(document.querySelectorAll('[data-count]'));

  /* ------------------------------- count up ------------------------------ */
  function runCount(el) {
    var target = +el.getAttribute('data-count');
    if (RM) { el.textContent = target; return; }
    var start = Date.now(), dur = 900;
    function step() {
      var p = Math.min((Date.now() - start) / dur, 1);
      var e = 1 - Math.pow(1 - p, 4);
      el.textContent = Math.round(target * e);
      if (p < 1) setTimeout(step, 16); else el.textContent = target;
    }
    setTimeout(step, 16);
  }
  function revealTick() {
    var vh = window.innerHeight || 800;
    if (RM) {
      pendingReveal.forEach(function (el) { el.classList.add('in'); });
      pendingCounters.forEach(function (el) { el.textContent = el.getAttribute('data-count'); });
      pendingReveal = []; pendingCounters = [];
      return;
    }
    pendingReveal = pendingReveal.filter(function (el) {
      if (el.classList.contains('in')) return false;
      if (el.getBoundingClientRect().top < vh * 0.94) { el.classList.add('in'); return false; }
      return true;
    });
    pendingCounters = pendingCounters.filter(function (el) {
      if (el.dataset.counted) return false;
      if (el.getBoundingClientRect().top < vh * 0.96) { el.dataset.counted = '1'; runCount(el); return false; }
      return true;
    });
  }
  var lastReveal = 0, revealTimer = null;
  function queueReveal() {
    var now = Date.now();
    if (now - lastReveal >= 50) { lastReveal = now; revealTick(); }
    else if (!revealTimer) {
      revealTimer = setTimeout(function () { revealTimer = null; lastReveal = Date.now(); revealTick(); }, 70);
    }
  }
  window.addEventListener('scroll', queueReveal, { passive: true });
  window.addEventListener('resize', queueReveal);
  window.addEventListener('load', queueReveal);
  revealTick();
  setTimeout(revealTick, 120);
  setTimeout(revealTick, 400);
  setTimeout(revealTick, 1000);

  /* ----------------------- nav active + progress bar --------------------- */
  var navLinks = [].slice.call(document.querySelectorAll('.nav-links a'));
  var secIds = navLinks.map(function (a) { return a.getAttribute('href').slice(1); });
  var bar = $('progressBar');
  var ticking = false;
  function onScroll() {
    if (ticking) return; ticking = true;
    requestAnimationFrame(function () {
      ticking = false;
      var y = window.pageYOffset || document.documentElement.scrollTop;
      var max = document.documentElement.scrollHeight - window.innerHeight;
      if (bar) bar.style.transform = 'scaleX(' + (max > 0 ? Math.min(y / max, 1) : 0) + ')';
      var curId = '';
      for (var i = 0; i < secIds.length; i++) {
        var el = document.getElementById(secIds[i]);
        if (el && el.getBoundingClientRect().top <= 140) curId = secIds[i];
      }
      navLinks.forEach(function (a) {
        var on = a.getAttribute('href') === '#' + curId;
        a.classList.toggle('on', on);
        if (on) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
      });
    });
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', onScroll);
  onScroll();
})();
