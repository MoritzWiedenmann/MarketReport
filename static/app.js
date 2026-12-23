const $ = (selector, root = document) => root.querySelector(selector);
const main = $('main'),
  dialog = $('dialog');
const kinds = {
  policy: ['Politik & Regulierung', 'landmark'],
  tender: ['Ausschreibungen', 'clipboard-list'],
  offer: ['Opportunities', 'briefcase-business'],
  lost: ['Verlorene Angebote', 'circle-x'],
};
const sources = ['policy', 'tender', 'offer'];
const pages = {
  overview: ['Übersicht', 'layout-dashboard'],
  reports: ['Berichte', 'files'],
  data: ['Datenquellen', 'database'],
};
const statuses = {
  policy: [],
  tender: ['Relevant', 'Prüfen', 'Nicht relevant'],
  offer: ['Gewonnen', 'Verloren', 'Offen'],
};
const escape = (value) => String(value ?? '').replace(/[&<>"']/g, (c) => `&#${c.charCodeAt()};`);
const icon = (name, size = 18) =>
  `<svg class="icon" width="${size}" height="${size}" aria-hidden="true"><use href="/static/icons.svg#${name}"/></svg>`;
const tile = (kind) => `<span class="tile ${kind}">${icon(kinds[kind][1], 20)}</span>`;
const button = (action, label, cls = '', args = '') =>
  `<button type="button" class="${cls}" data-action="${action}" ${args}>${label}</button>`;
const iconBtn = (action, symbol, name) =>
  button(action, icon(symbol, 20), 'icon-btn', `aria-label="${name}" title="${name}"`);
const stamp = (date) => date.split('-').reverse().join('.');
const monthName = (month) =>
  new Date(`${month}-01T12:00:00`).toLocaleDateString('de-DE', { month: 'long', year: 'numeric' });
const now = new Date();
let month = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`;
let mode = localStorage.getItem('markt-mode') === 'own' ? 'own' : 'demo';
let data,
  page,
  requestVersion = 0,
  timer;
let filter = 'all',
  search = '',
  limit = 7;
const isDemo = () => mode === 'demo';
const monthButton = () =>
  button('month', `${icon('calendar-days')} ${monthName(month)} ${icon('chevron-down', 16)}`, 'btn month');
const generateButton = () => button('generate', `${icon('sparkles')} Bericht erstellen`, 'btn primary');
const addButton = () => button('add', `${icon('plus')} Eintrag hinzufügen`, 'btn primary');
const importButton = () => button('import', `${icon('upload')} CSV importieren`, 'btn');

async function api(path, body, method = body ? 'POST' : 'GET') {
  const res = await fetch('/api/' + path, {
    method,
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });
  const result = await res.json();
  if (!res.ok) throw new Error(result.error || 'Anfrage fehlgeschlagen.');
  return result;
}
function toast(text) {
  clearTimeout(timer);
  $('#toast').textContent = text;
  timer = setTimeout(() => ($('#toast').textContent = ''), 4300);
}
function fail(error) {
  const msg = error.name === 'TypeError' ? 'Anfrage fehlgeschlagen. Bitte Verbindung prüfen.' : error.message;
  if (dialog.open) $('.error', dialog).textContent = msg;
  else toast(msg);
}
function resetFilters() {
  filter = 'all';
  search = '';
  limit = 7;
}
async function load() {
  const version = ++requestVersion;
  const next = await api(`overview?mode=${mode}&month=${month}`);
  if (version !== requestVersion) return;
  data = next;
  const hash = location.hash.slice(1);
  page = Object.hasOwn(pages, hash) ? hash : 'overview';
  $('nav').innerHTML = Object.entries(pages)
    .map(
      ([id, [title, symbol]]) =>
        `<a href="#${id}" ${page === id ? 'aria-current="page"' : ''}>${icon(symbol)}${title}</a>`,
    )
    .join('');
  $('#tools').innerHTML =
    button(
      'mode',
      `<i class="dot"></i>${isDemo() ? 'Demodaten' : 'Eigene Daten'}${icon('chevron-down', 15)}`,
      'mode',
    ) + iconBtn('help', 'circle-help', 'Hilfe');
  if (page === 'reports') return renderReports();
  if (page === 'data') {
    main.innerHTML = `<div class="page-head"><h1>Datenquellen</h1><div class="actions">${importButton()}${addButton()}</div></div>
      <p class="notice">${icon('info')}${isDemo() ? 'Du siehst fiktive Beispieldaten. Neue Einträge und Importe landen getrennt unter „Eigene Daten“.' : 'Bei Änderungen wird der Marktbericht des jeweiligen Monats automatisch aktualisiert.'}</p>
      <div class="section-head"><h2>Einträge</h2>${monthButton()}</div>${feed()}`;
  } else {
    main.innerHTML = `<section class="hero">
        <div class="eyebrow">Energiewirtschaft</div><h1>Marktübersicht</h1>
        <div class="actions">${monthButton()}${generateButton()}</div></section>
      <section class="stats" aria-label="Kennzahlen">${Object.keys(kinds).map(metric).join('')}</section>
      <div class="dashboard">${feed()}<aside>${outcomes()}${topics()}</aside></div>`;
  }
  renderRows();
}

function sparkline(key, series) {
  const min = Math.min(...series),
    range = Math.max(...series) - min;
  const ys = series.map((v) => (range ? 39 - ((v - min) * 32) / range : 24));
  let d = `M1 ${ys[0]}`;
  for (let i = 1; i < ys.length; i++) {
    const x = 1 + i * 22;
    d += ` C${x - 12} ${ys[i - 1]} ${x - 10} ${ys[i]} ${x} ${ys[i]}`;
  }
  return `<svg class="spark" viewBox="0 0 115 52" role="img" aria-label="Letzte sechs Monate: ${series.join(', ')}">
    <defs><linearGradient id="${key}" x2="0" y2="1"><stop stop-color="currentColor" stop-opacity=".22"/><stop offset="1" stop-color="currentColor" stop-opacity="0"/></linearGradient></defs>
    <path d="${d}V52H1Z" fill="url(#${key})"/><path d="${d}" fill="none" stroke="currentColor" stroke-width="2.3" stroke-linecap="round"/></svg>`;
}
function metric(key) {
  const series = data.history.map((m) => m[key]),
    value = series.at(-1),
    diff = value - series.at(-2);
  const good = key === 'lost' ? diff < 0 : diff > 0;
  const change = diff
    ? `<b class="${good ? 'green' : 'red'}">${icon(diff > 0 ? 'trending-up' : 'trending-down', 16)} ${diff > 0 ? '+' : ''}${diff}</b>`
    : '<b>±0</b>';
  return button(
    'metric',
    `<span class="metric-label">${tile(key)}${kinds[key][0]}</span>
    <strong>${value}</strong>${sparkline(key, series)}<span class="change">${change} zum Vormonat</span>`,
    `metric panel ${key}`,
    `data-key="${key}"`,
  );
}
function outcomes() {
  const colors = ['#0a9a77', '#f17c70', '#e2e8e8'];
  const totals = statuses.offer.map((s) => data.entries.filter((e) => e.status === s).length);
  const sum = totals.reduce((a, b) => a + b, 0);
  let offset = 0;
  const arcs = totals
    .map((n, i) => {
      if (!n) return '';
      const size = (n / sum) * 100,
        gap = n === sum ? 0 : Math.min(1.1, size / 3);
      const arc = `<circle cx="60" cy="60" r="52" pathLength="100" fill="none" stroke="${colors[i]}" stroke-width="14" stroke-dasharray="${size - gap} 100" stroke-dashoffset="${-offset - gap / 2}"/>`;
      offset += size;
      return arc;
    })
    .join('');
  return `<section class="panel outcomes"><h2>Angebotsstatus</h2>
    <div class="chart"><div class="ring"><svg viewBox="0 0 120 120" aria-hidden="true">${arcs || '<circle cx="60" cy="60" r="52" fill="none" stroke="#e2e8e8" stroke-width="14"/>'}</svg><div><strong>${sum}</strong>Angebote</div></div>
      <div class="legend">${totals.map((n, i) => button('outcome', `<i class="dot status-${i}"></i>${statuses.offer[i]}<b>${n}</b>`, '', `data-key="${statuses.offer[i]}"`)).join('')}</div></div>
    ${button('losses', `Verlorene Angebote ansehen ${icon('arrow-right', 17)}`, 'loss-link')}
  </section>`;
}
function topics() {
  const counts = new Map();
  for (const e of data.entries) counts.set(e.topic, (counts.get(e.topic) || 0) + 1);
  if (!counts.size) return '';
  const sorted = [...counts].sort((a, b) => b[1] - a[1]);
  return `<section class="panel topics"><h2>Top-Themen</h2>${sorted
    .slice(0, 5)
    .map(
      ([name, n]) =>
        `<div>${escape(name)} <b>${n}</b></div><progress max="${sorted[0][1]}" value="${n}"></progress>`,
    )
    .join('')}</section>`;
}

function feed() {
  const options = {
    all: 'Alle Quellen',
    ...Object.fromEntries(sources.map((k) => [k, kinds[k][0]])),
    ...Object.fromEntries([...statuses.offer, ...statuses.tender].map((s) => [s, s])),
  };
  return `<section class="feed panel" id="feed"><div class="section-head">
    <h2>${page === 'data' ? 'Datenbestand' : 'Aktuelle Meldungen'}</h2><div class="actions">
    ${iconBtn('search', 'search', 'Einträge durchsuchen')}<label class="select">${icon('list-filter', 16)}<select aria-label="Einträge filtern" id="filter">
    ${Object.entries(options)
      .map(([key, label]) => `<option value="${key}" ${filter === key ? 'selected' : ''}>${label}</option>`)
      .join('')}</select>${icon('chevron-down', 15)}</label>
    </div></div><input type="search" id="search" placeholder="Titel, Quelle oder Inhalt durchsuchen …" value="${escape(search)}" aria-label="Suchbegriff" ${search ? '' : 'hidden'}><div id="rows"></div></section>`;
}
function badge(status) {
  if (!status) return '';
  const color = ['Relevant', 'Gewonnen'].includes(status)
    ? 'green'
    : status === 'Verloren'
      ? 'red'
      : status === 'Prüfen'
        ? 'gold'
        : 'gray';
  return `<span class="badge ${color}">${escape(status)}</span>`;
}
function renderRows() {
  const matches = data.entries
    .map((row, i) => ({ ...row, index: i }))
    .filter(
      (r) =>
        (filter === 'all' || r.kind === filter || r.status === filter) &&
        Object.values(r).join(' ').toLowerCase().includes(search.trim().toLowerCase()),
    );
  const rows = matches
    .slice(0, limit)
    .map((r) =>
      button(
        'entry',
        `${tile(r.kind)}
    <span class="row-body"><strong>${escape(r.title)}</strong><span class="meta"><span class="${r.kind}">${kinds[r.kind][0]}</span><span class="source">${escape(r.source)}</span>${badge(r.status)}</span>
    ${filter === 'Verloren' ? `<span class="excerpt">${escape(r.content)}<br><b>Absagegrund:</b> ${escape(r.reason || 'Nicht dokumentiert')}</span>` : ''}</span>
    <time>${stamp(r.date)}</time>${icon('chevron-right', 17)}`,
        'row',
        `data-index="${r.index}"`,
      ),
    )
    .join('');
  const empty = data.entries.length
    ? 'Keine passenden Einträge.'
    : 'Für diesen Monat liegen keine Einträge vor.';
  $('#rows').innerHTML = rows
    ? rows +
      (matches.length > limit
        ? button('more', `Weitere anzeigen (${matches.length - limit}) ${icon('chevron-down', 16)}`, 'more')
        : '')
    : `<div class="empty">${icon('inbox', 32)}<p>${empty}</p>${data.entries.length ? button('clear', 'Filter zurücksetzen', 'btn') : isDemo() ? monthButton() : addButton()}</div>`;
}
function applyFilter(value) {
  resetFilters();
  filter = value;
  $('#filter').value = value;
  $('#search').value = '';
  $('#search').hidden = true;
  renderRows();
  $('#feed').scrollIntoView({ behavior: 'smooth', block: 'start' });
}

function popup(title, body, submitLabel, onSubmit) {
  dialog.className = '';
  dialog.innerHTML = `<form><div class="dialog-head"><h2 id="dialog-title">${escape(title)}</h2>${iconBtn('close', 'x', 'Schließen')}</div>
    ${body}<p role="alert" class="error"></p>
    ${submitLabel ? `<footer>${button('close', 'Abbrechen', 'btn')}<button class="btn primary" type="submit">${submitLabel}</button></footer>` : ''}</form>`;
  if (!dialog.open) dialog.showModal();
  dialog.scrollTop = 0;
  $('form', dialog).onsubmit = async (event) => {
    event.preventDefault();
    if (!onSubmit) return;
    const submit = $('[type=submit]', dialog);
    submit.disabled = true;
    try {
      await onSubmit(new FormData(event.target));
    } catch (error) {
      fail(error);
    } finally {
      submit.disabled = false;
    }
  };
}
function pickMonth(year = Number(month.slice(0, 4))) {
  const names = Array.from({ length: 12 }, (_, i) => `${year}-${String(i + 1).padStart(2, '0')}`);
  popup(
    'Zeitraum auswählen',
    `<div class="year">${iconBtn('prev', 'chevron-left', 'Vorheriges Jahr')}<b>${year}</b>${iconBtn('next', 'chevron-right', 'Nächstes Jahr')}</div>
    <div class="months">${names.map((m) => button('choose', monthName(m).split(' ')[0], m === month ? 'selected' : '', `data-key="${m}"`)).join('')}</div>
    ${button('choose', 'Aktueller Monat', 'more', `data-key="${data.today.slice(0, 7)}"`)}`,
  );
  $('[data-action=prev]', dialog).onclick = () => pickMonth(Math.max(1000, year - 1));
  $('[data-action=next]', dialog).onclick = () => pickMonth(Math.min(9999, year + 1));
}
function chooseMode() {
  popup(
    'Datenbereich wählen',
    ['demo', 'own']
      .map((key, i) =>
        button(
          'switch',
          `${icon(i ? 'database' : 'layers-3', 22)}<span><b>${i ? 'Eigene Daten' : 'Demodaten'}</b><small>${i ? 'Deine Einträge, Importe und Marktberichte' : 'Fiktive Beispiele aus sechs Monaten'}</small></span>${mode === key ? icon('check') : ''}`,
          'option',
          `data-key="${key}"`,
        ),
      )
      .join(''),
  );
}
async function switchMode(key, newMonth) {
  mode = key;
  month = newMonth;
  localStorage.setItem('markt-mode', mode);
  dialog.close();
  resetFilters();
  await load();
}
function help() {
  popup(
    'MarktRadar nutzen',
    `<h3>1. Eigene Daten erfassen</h3><p>Füge unter „Datenquellen“ Einträge hinzu oder importiere eine CSV-Datei. Der Schalter oben trennt Demodaten von eigenen Daten.</p>
    <h3>2. Monat auswerten</h3><p>Die Kennzahlen vergleichen die Einträge mit dem Vormonat. Die Kurven zeigen sechs Monatswerte. Wähle eine Karte, um die Meldungen zu filtern. Bei verlorenen Angeboten siehst du Leistungen und Absagegründe.</p>
    <h3>3. Berichte verwenden</h3><p>Für eigene Daten entsteht automatisch ein Bericht je Monat. „Bericht erstellen“ speichert zusätzlich den aktuellen Stand der ausgewählten Quellen. Gespeicherte Kopien ändern sich nicht, auch wenn du Einträge löschst.</p>
    <p class="notice">Daten liegen in der lokalen Serverdatenbank. Es gibt keine Live-Abfrage externer Quellen und keine Benutzertrennung.</p>`,
  );
}
function detail(row, showKind = false) {
  return `<article><div class="meta">${showKind ? `<span class="${row.kind}">${kinds[row.kind][0]}</span>` : ''}<time>${stamp(row.date)}</time>${badge(row.status)}</div>
    <h3>${escape(row.title)}</h3><div class="sub">${escape(row.source)} · ${escape(row.topic)}</div>
    <p>${escape(row.content)}</p>${row.status === 'Verloren' ? `<p class="reason"><b>Absagegrund:</b> ${escape(row.reason || 'Nicht dokumentiert')}</p>` : ''}</article>`;
}
function showEntry(index) {
  const row = data.entries[index];
  popup(
    'Eintragsdetails',
    detail(row, true) +
      (isDemo()
        ? ''
        : `<footer>${button('delete-entry', `${icon('trash-2')} Löschen`, 'btn danger', `data-index="${index}"`)}${button('edit', `${icon('pencil')} Bearbeiten`, 'btn primary', `data-index="${index}"`)}</footer>`),
  );
}
function editEntry(r = {}) {
  const field = (name, title, max, area = false) =>
    `<label>${title}${area ? `<textarea name="${name}" rows="3" maxlength="${max}" ${name === 'reason' ? '' : 'required'}>${escape(r[name])}</textarea>` : `<input name="${name}" value="${escape(r[name])}" maxlength="${max}" required>`}</label>`;
  const defaultDate = month === data.today.slice(0, 7) ? data.today : month + '-01';
  popup(
    r.id ? 'Eintrag bearbeiten' : 'Eintrag hinzufügen',
    `${isDemo() ? '<p class="notice">Wird unter „Eigene Daten“ gespeichert.</p>' : ''}
    <div class="pair"><label>Datenquelle<select name="kind">${sources.map((k) => `<option value="${k}" ${r.kind === k ? 'selected' : ''}>${kinds[k][0]}</option>`).join('')}</select></label>
    <label>Datum<input type="date" name="date" required value="${r.date || defaultDate}" min="1000-01-01" max="9999-12-31"></label></div>
    ${field('title', 'Titel', 180)}<div class="pair">${field('source', 'Quelle / Auftraggeber', 150)}${field('topic', 'Thema', 100)}</div>
    <label id="status">Ergebnis<select name="status"></select></label>
    ${field('content', 'Inhalt / angebotene Leistungen', 5000, true)}${field('reason', 'Absagegrund (optional)', 1000, true)}`,
    'Speichern',
    async (form) => {
      const obj = Object.fromEntries(form);
      const result = r.id ? await api(`entries/${r.id}`, obj, 'PUT') : await api('entries', obj);
      await switchMode('own', obj.date.slice(0, 7));
      toast(
        result.skipped
          ? 'Identischer Eintrag bereits vorhanden.'
          : 'Eintrag gespeichert. Monatsbericht aktualisiert.',
      );
    },
  );
  const status = $('[name=status]'),
    reason = $('[name=reason]'),
    kind = $('[name=kind]');
  function updateReason() {
    reason.disabled = reason.parentElement.hidden = status.value !== 'Verloren';
  }
  function updateKind() {
    status.disabled = $('#status').hidden = kind.value === 'policy';
    status.innerHTML = statuses[kind.value]
      .map((s) => `<option ${s === r.status ? 'selected' : ''}>${s}</option>`)
      .join('');
    updateReason();
  }
  status.onchange = updateReason;
  kind.onchange = updateKind;
  updateKind();
}
function upload() {
  popup(
    'CSV importieren',
    `<p>Importiere bis zu 2.000 Einträge als UTF-8 mit Komma oder Semikolon. Die Vorlage zeigt alle drei Datentypen.</p>
    ${button('template', `${icon('download')} CSV-Vorlage herunterladen`, 'btn')}
    <label>CSV-Datei<input type="file" name="file" accept=".csv,text/csv" required></label>
    <p class="notice">Die Daten ergänzen „Eigene Daten“. Identische Zeilen werden übersprungen, bei Fehlern wird nichts importiert. Geänderte Zeilen sind neue Einträge.</p>`,
    'Importieren',
    async (form) => {
      const file = form.get('file');
      if (file.size > 4 * 1024 * 1024) throw new Error('Bitte eine Datei bis 4 MiB auswählen.');
      let csv;
      try {
        csv = new TextDecoder('utf-8', { fatal: true }).decode(await file.arrayBuffer());
      } catch {
        throw new Error('Bitte die Datei in UTF-8 speichern.');
      }
      const res = await api('import', { csv });
      await switchMode('own', res.month);
      toast(`${res.added} importiert · ${res.skipped} Duplikate übersprungen`);
    },
  );
}
function download(name, content, type) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([content], { type }));
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
function template() {
  const rows = [
    'date;kind;title;source;topic;content;status;reason',
    `${data.today};policy;Netzentgelte;Beispielbehörde;Regulierung;Neue Tarifvorgaben im Entwurf;;`,
    `${data.today};tender;Netzplanung;Beispielstadt;Netze;Planung eines Umspannwerks;Relevant;`,
    `${data.today};offer;Wärmeplanung;Musterwerke;Wärme;Wärmeatlas und Potenzialanalyse;Verloren;Preisabstand zum Bestbieter`,
  ];
  download('MarktRadar-Vorlage.csv', '\ufeff' + rows.join('\r\n'), 'text/csv;charset=utf-8');
}
function generate() {
  if (!data.entries.length) {
    popup(
      'Bericht erstellen',
      `<p>Für ${monthName(month)} liegen keine Daten vor. Wähle einen anderen Monat oder füge eigene Daten hinzu.</p><footer>${monthButton()}${addButton()}</footer>`,
    );
    return;
  }
  popup(
    'Bericht erstellen',
    `<div class="sub">${monthName(month)} · ${isDemo() ? 'Demodaten' : 'Eigene Daten'}</div>
    <label>Berichtstitel<input required name="title" maxlength="180" value="Marktbericht ${monthName(month)}"></label>
    <h3>Datenquellen</h3>${sources
      .map((k) => {
        const n = data.entries.filter((e) => e.kind === k).length;
        return `<label class="option">${tile(k)}<span>${kinds[k][0]} (${n})</span><input type="checkbox" name="kinds" value="${k}" ${n ? 'checked' : 'disabled'}></label>`;
      })
      .join('')}<p>Der Bericht wird als unveränderliche Kopie unter „Berichte“ gespeichert.</p>`,
    `${icon('sparkles')} Bericht erstellen`,
    async (form) => {
      const res = await api('reports', {
        mode,
        month,
        title: form.get('title'),
        kinds: form.getAll('kinds'),
      });
      await load();
      await showReport(res.id);
    },
  );
}
function renderReports() {
  main.innerHTML = `<div class="page-head"><h1>Berichte</h1><div class="actions">${monthButton()}${generateButton()}</div></div>
    <p class="notice">${icon('info')} ${isDemo() ? 'Du siehst Berichte aus fiktiven Demodaten.' : 'Monatsberichte aktualisieren sich automatisch. Manuell erstellte Kopien bleiben unverändert.'}</p>
    <section class="panel feed"><div class="section-head"><h2>Alle Berichte</h2></div>${
      data.reports
        .map((r) =>
          button(
            'report',
            `<span class="tile policy">${icon('file-text', 21)}</span><span class="row-body"><strong>${escape(r.title)}</strong><span class="meta">${monthName(r.month)} · ${r.automatic ? 'Automatisch' : 'Gespeicherte Kopie'}</span></span><time>${new Date(r.updated).toLocaleDateString('de-DE')}</time>${icon('chevron-right')}`,
            'row',
            `data-index="${r.id}"`,
          ),
        )
        .join('') || '<div class="empty">Noch keine Berichte in diesem Datenbereich.</div>'
    }</section>`;
}
async function showReport(id) {
  const r = await api(`reports/${id}?mode=${mode}`);
  const label = `${monthName(r.month)} · ${r.mode === 'demo' ? 'Fiktive Demodaten' : 'Eigene Daten'} · Stand: ${new Date(r.updated).toLocaleString('de-DE')}`;
  const sections = [
    ['Verlorene Angebote', (e) => e.status === 'Verloren'],
    ['Politik & Regulierung', (e) => e.kind === 'policy'],
    ['Ausschreibungs-Screening', (e) => e.kind === 'tender'],
    ['Gewonnene und offene Angebote', (e) => e.kind === 'offer' && e.status !== 'Verloren'],
  ]
    .map(([name, test]) => [name, r.entries.filter(test)])
    .filter(([, items]) => items.length);
  popup(
    r.title,
    `<div class="sub">${label}</div><div class="actions report-tools">${button('print', `${icon('printer')} Drucken`, 'btn')}
    ${button('download', `${icon('download')} Textdatei`, 'btn')}${r.automatic ? '' : iconBtn('delete-report', 'trash-2', 'Kopie löschen')}</div>
    <p class="summary">${escape(r.summary)}</p>${sections.map(([name, items]) => `<h2>${name} (${items.length})</h2>${items.map((e) => detail(e)).join('')}`).join('')}`,
  );
  dialog.className = 'report';
  $('[data-action=download]').onclick = () => {
    const lines = [r.title, label, r.summary];
    for (const [name, items] of sections) {
      lines.push(`${name} (${items.length})`);
      for (const e of items)
        lines.push(
          [
            `${stamp(e.date)} · ${e.title}`,
            [e.source, e.topic, e.status].filter(Boolean).join(' · '),
            e.content,
            e.status === 'Verloren' ? `Absagegrund: ${e.reason || 'Nicht dokumentiert'}` : '',
          ]
            .filter(Boolean)
            .join('\n'),
        );
    }
    download(`Marktbericht-${r.month}.txt`, lines.join('\n\n'), 'text/plain;charset=utf-8');
  };
  if (!r.automatic)
    $('[data-action=delete-report]').onclick = () => confirmDelete(`reports/${id}?mode=${mode}`, r.title);
}
function confirmDelete(path, title) {
  popup(
    'Endgültig löschen?',
    `<p>„${escape(title)}“ wird gelöscht. Andere gespeicherte Kopien bleiben erhalten.</p>`,
    'Löschen',
    async () => {
      await api(path, undefined, 'DELETE');
      dialog.close();
      await load();
      toast('Gelöscht.');
    },
  );
}
const actions = {
  close: () => dialog.close(),
  mode: chooseMode,
  help,
  month: () => pickMonth(),
  generate,
  import: upload,
  template,
  switch: ({ key }) => switchMode(key, data.today.slice(0, 7)),
  choose: ({ key }) => switchMode(mode, key),
  add: () => editEntry(),
  edit: ({ index }) => editEntry(data.entries[index]),
  entry: ({ index }) => showEntry(index),
  'delete-entry': ({ index }) => {
    const r = data.entries[index];
    confirmDelete(`entries/${r.id}`, r.title);
  },
  metric: ({ key }) => applyFilter(key === 'lost' ? 'Verloren' : key),
  outcome: ({ key }) => applyFilter(key),
  losses: () => applyFilter('Verloren'),
  clear: () => applyFilter('all'),
  more: () => {
    limit += 12;
    renderRows();
  },
  search: () => {
    const field = $('#search');
    field.hidden = !field.hidden;
    if (field.hidden) {
      search = field.value = '';
      renderRows();
    } else field.focus();
  },
  report: ({ index }) => showReport(index),
  print: () => window.print(),
  retry: () => start(),
};
document.addEventListener('click', async (event) => {
  const btn = event.target.closest('[data-action]');
  if (!btn) return;
  try {
    await actions[btn.dataset.action]?.(btn.dataset);
  } catch (error) {
    fail(error);
  }
});
main.addEventListener('input', (event) => {
  if (event.target.id === 'search') {
    search = event.target.value;
    limit = 7;
    renderRows();
  }
  if (event.target.id === 'filter') {
    filter = event.target.value;
    limit = 7;
    renderRows();
  }
});
function start() {
  dialog.close();
  resetFilters();
  window.scrollTo(0, 0);
  load().catch((error) => {
    main.innerHTML = `<div class="empty">Daten konnten nicht geladen werden. ${button('retry', 'Erneut versuchen', 'btn')}</div>`;
    fail(error);
  });
}
window.addEventListener('hashchange', start);
start();

// Print a normal document flow so browsers can paginate long modal reports.
window.addEventListener('beforeprint', () => {
  if (!dialog.open || !dialog.classList.contains('report')) return;
  const copy = document.createElement('section');
  copy.id = 'printout';
  copy.className = 'report';
  copy.append($('form', dialog).cloneNode(true));
  document.body.append(copy);
});
window.addEventListener('afterprint', () => $('#printout')?.remove());
