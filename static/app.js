(() => {
  "use strict";

  // ------------------------------------------------------------------ constants

  const API = {
    data: "/api/data",
    progress: "/api/progress",
    activity: "/api/activity",
    schedule: "/api/schedule",
    update: "/api/update",
    reset: "/api/reset",
  };
  const STORAGE_KEY = "checklist-enem-2027:subject";
  const UPDATE_DISMISS_KEY = "checklist-enem-2027:update-dismissed";
  const PLANNER_HASH = "cronograma";
  const ACTION_PART = "action:";
  const TOPIC_PART = "topic:";

  const WEEKDAYS = [
    { key: "seg", name: "Segunda-feira", short: "Seg", long: "segunda-feira" },
    { key: "ter", name: "Terça-feira", short: "Ter", long: "terça-feira" },
    { key: "qua", name: "Quarta-feira", short: "Qua", long: "quarta-feira" },
    { key: "qui", name: "Quinta-feira", short: "Qui", long: "quinta-feira" },
    { key: "sex", name: "Sexta-feira", short: "Sex", long: "sexta-feira" },
    { key: "sab", name: "Sábado", short: "Sáb", long: "sábado" },
    { key: "dom", name: "Domingo", short: "Dom", long: "domingo" },
  ];
  const MONTHS_SHORT = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];
  const WEEKDAY_TOOLTIP = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"];

  const SUBJECT_COLORS = {
    matematica: "#1d4ed8",
    fisica: "#0369a1",
    quimica: "#7c3aed",
    biologia: "#15803d",
    historia: "#b45309",
    geografia: "#0f766e",
    filosofia: "#4f46e5",
    sociologia: "#be185d",
    linguagens: "#c2410c",
    redacao: "#b91c1c",
  };

  const CHECK_SVG = `<svg class="ic-check" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.3 4.3L19 7.2" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
  const DASH_SVG = `<svg class="ic-dash" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 12h12" fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="round"/></svg>`;
  const EXTERNAL_SVG = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 5h5v5M19 5l-8 8M10 6H6a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-4" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
  const INFO_SVG = `<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 11v5.5M12 7.6v.2" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>`;
  const ALERT_SVG = `<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 7.5v5.5M12 16.2v.2" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>`;
  const CHECK_CIRCLE_SVG = `<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M8 12.4l2.8 2.8L16 9.6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
  const CHEVRON_SVG = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>`;

  const ACTION_ICONS = {
    videoaula: `<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M10 8.4l6 3.6-6 3.6V8.4z" fill="currentColor"/></svg>`,
    material: `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 6.5C10.2 5.3 7.8 4.8 5 5v13c2.8-.2 5.2.3 7 1.5 1.8-1.2 4.2-1.7 7-1.5V5c-2.8-.2-5.2.3-7 1.5zM12 6.5v13" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/></svg>`,
    exercicios: `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8.5 6.5h11M8.5 12h11M8.5 17.5h11" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/><path d="M3.2 6.4l1.3 1.3 2.3-2.7M3.2 11.9l1.3 1.3 2.3-2.7M3.2 17.4l1.3 1.3 2.3-2.7" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
    provas: `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3h8l4 4v12a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M14 3v5h5M8.5 13h7M8.5 16.5h5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  };

  // ---------------------------------------------------------------------- dom

  const $ = (id) => document.getElementById(id);

  const el = {
    tabs: $("subject-tabs"),
    plannerTab: $("planner-tab"),
    panel: $("subject-panel"),
    plannerPanel: $("planner-panel"),
    loading: $("loading-panel"),
    error: $("error-panel"),
    errorMsg: $("error-message"),
    retry: $("retry-button"),
    overallPercent: $("overall-percent"),
    overallCount: $("overall-count"),
    overallContents: $("overall-contents"),
    overallFill: $("overall-fill"),
    overallBar: $("overall-progressbar"),
    saveStatus: $("save-status"),
    saveLabel: $("save-label"),
    subjectArea: $("subject-area"),
    subjectTitle: $("subject-title"),
    subjectMeta: $("subject-meta"),
    subjectFraction: $("subject-fraction"),
    subjectPercent: $("subject-percent"),
    subjectFill: $("subject-fill"),
    subjectBar: $("subject-progressbar"),
    subjectContents: $("subject-contents"),
    search: $("search-input"),
    filterGroup: $("filter-group"),
    expandAll: $("expand-all"),
    collapseAll: $("collapse-all"),
    summary: $("result-summary"),
    list: $("content-list"),
    empty: $("empty-state"),
    emptyTitle: $("empty-title"),
    emptyText: $("empty-text"),
    emptyAction: $("empty-action"),
    reset: $("reset-progress"),
    toastRegion: $("toast-region"),
    workspace: $("conteudo"),
    tabsBar: document.querySelector(".subject-bar"),
    filterButtons: Array.from($("filter-group").querySelectorAll(".seg-btn")),
    clearSchedule: $("clear-schedule"),
    plannedToday: $("planned-today"),
    scheduleTable: $("schedule-table"),
    calendarRange: $("calendar-range"),
    calendarStats: $("calendar-stats"),
    heatmapScroll: $("heatmap-scroll"),
    heatmap: $("heatmap"),
    calendarLegend: $("calendar-legend"),
    dayDetail: $("day-detail"),
    calTooltip: $("cal-tooltip"),
    updateWrap: $("update-banner-wrap"),
    updateBanner: $("update-banner"),
  };

  // -------------------------------------------------------------------- state

  const EMPTY_SET = new Set();

  const state = {
    data: null,
    subjects: [],
    contents: [],
    subjectsBySlug: new Map(),
    subjectRank: new Map(),
    contentsById: new Map(),
    partsByContent: new Map(),
    contentsBySubject: new Map(),
    done: new Map(),
    activeSubject: null,
    view: "subject",
    search: "",
    filter: "all",
    collapsed: new Set(),
    pending: 0,
    saveFailed: false,
    lastSavedAt: null,
    hasSavedThisSession: false,
    resetting: false,
    activity: [],
    activityKeys: new Set(),
    activityByDate: new Map(),
    schedule: new Map(),
    selectedDay: null,
    calendarWindow: null,
  };

  // ------------------------------------------------------------------ helpers

  function norm(text) {
    return String(text)
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase();
  }

  function esc(value) {
    return String(value ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  const fmt = (n) => Number(n).toLocaleString("pt-BR");
  const countLabel = (n, singular, plural) => `${fmt(n)} ${n === 1 ? singular : plural}`;
  const pctOf = (done, total) => (total > 0 ? Math.floor((done / total) * 100) : 0);
  const pad2 = (n) => String(n).padStart(2, "0");
  const subjColor = (slug) => SUBJECT_COLORS[slug] || "#17795a";

  function capitalize(text) {
    return text ? text.charAt(0).toUpperCase() + text.slice(1) : text;
  }

  function startOfDay(d) {
    return new Date(d.getFullYear(), d.getMonth(), d.getDate());
  }

  function toISODate(d) {
    return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`;
  }

  function parseISODate(iso) {
    const [y, m, d] = String(iso).split("-").map(Number);
    return new Date(y, (m || 1) - 1, d || 1);
  }

  function addDays(d, n) {
    return new Date(d.getFullYear(), d.getMonth(), d.getDate() + n);
  }

  function todayDate() {
    return startOfDay(new Date());
  }

  function weekdayIndex(d) {
    return (d.getDay() + 6) % 7; // 0 = segunda ... 6 = domingo
  }

  function formatLongDate(iso) {
    const formatted = new Intl.DateTimeFormat("pt-BR", {
      weekday: "long",
      day: "numeric",
      month: "long",
      year: "numeric",
    }).format(parseISODate(iso));
    return capitalize(formatted);
  }

  function formatShortDate(iso) {
    const d = parseISODate(iso);
    return `${pad2(d.getDate())}/${pad2(d.getMonth() + 1)}/${d.getFullYear()}`;
  }

  function prefersReducedMotion() {
    return !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  }

  function readHash() {
    try {
      return decodeURIComponent(window.location.hash.replace(/^#/, ""));
    } catch (_) {
      return window.location.hash.replace(/^#/, "");
    }
  }

  function checkboxBox() {
    return `<span class="checkbox-box" aria-hidden="true">${CHECK_SVG}${DASH_SVG}</span>`;
  }

  function getDone(cid) {
    return state.done.get(cid) || EMPTY_SET;
  }

  function ensureDone(cid) {
    let set = state.done.get(cid);
    if (!set) {
      set = new Set();
      state.done.set(cid, set);
    }
    return set;
  }

  function pruneIfEmpty(cid, set) {
    if (set.size === 0 && state.done.get(cid) === set) state.done.delete(cid);
  }

  function countDone(cid) {
    const set = state.done.get(cid);
    return set ? set.size : 0;
  }

  function totalParts(cid) {
    const parts = state.partsByContent.get(cid);
    return parts ? parts.length : 0;
  }

  function isComplete(cid) {
    const total = totalParts(cid);
    return total > 0 && countDone(cid) >= total;
  }

  function cardEl(cid) {
    return el.list.querySelector(`.card[data-cid="${CSS.escape(cid)}"]`);
  }

  function subjectName(slug) {
    const s = state.subjectsBySlug.get(slug);
    return s ? s.name : slug;
  }

  function subjectStats(slug) {
    let done = 0;
    let total = 0;
    let complete = 0;
    let contents = 0;
    for (const c of state.contentsBySubject.get(slug) || []) {
      const t = totalParts(c.id);
      const d = countDone(c.id);
      done += d;
      total += t;
      contents += 1;
      if (t > 0 && d >= t) complete += 1;
    }
    return { done, total, complete, contents };
  }

  function globalStats() {
    let done = 0;
    let total = 0;
    let complete = 0;
    for (const c of state.contents) {
      const t = totalParts(c.id);
      const d = countDone(c.id);
      done += d;
      total += t;
      if (t > 0 && d >= t) complete += 1;
    }
    return { done, total, complete, contents: state.contents.length };
  }

  function orderedSubjectSlugs(slugs) {
    return Array.from(slugs).sort(
      (a, b) => (state.subjectRank.get(a) ?? 99) - (state.subjectRank.get(b) ?? 99)
    );
  }

  // ------------------------------------------------------------ data loading

  function prepare(data) {
    state.data = data;
    state.subjects = data.subjects;
    state.contents = data.contents;
    state.subjectsBySlug = new Map(data.subjects.map((s) => [s.slug, s]));
    state.subjectRank = new Map(data.subjects.map((s, i) => [s.slug, i]));
    state.contentsById = new Map();
    state.partsByContent = new Map();
    state.contentsBySubject = new Map(data.subjects.map((s) => [s.slug, []]));

    for (const c of data.contents) {
      state.contentsById.set(c.id, c);
      const parts = [
        ...c.actions.map((a) => ACTION_PART + a.key),
        ...c.topics.map((_, i) => TOPIC_PART + i),
      ];
      state.partsByContent.set(c.id, parts);
      const bucket = state.contentsBySubject.get(c.subject);
      if (bucket) bucket.push(c);
    }
    // Os conteúdos são exibidos na ordem do PDF (campo "order" gerado por tools/build_data.py).
    for (const bucket of state.contentsBySubject.values()) {
      bucket.sort((a, b) => a.order - b.order);
    }
    state.done = new Map();
    state.selectedDay = toISODate(todayDate());
  }

  function applySnapshot(snapshot) {
    const next = new Map();
    const raw = (snapshot && snapshot.done) || {};
    for (const [cid, parts] of Object.entries(raw)) {
      const valid = state.partsByContent.get(cid);
      if (!valid || !Array.isArray(parts)) continue;
      const validSet = new Set(valid);
      const set = new Set(parts.filter((part) => validSet.has(part)));
      if (set.size > 0) next.set(cid, set);
    }
    state.done = next;
    if (snapshot && Object.prototype.hasOwnProperty.call(snapshot, "saved_at")) {
      state.lastSavedAt = snapshot.saved_at || state.lastSavedAt;
    }
  }

  // ------------------------------------------------------- activity (calendar)

  function indexActivityEvent(ev) {
    let day = state.activityByDate.get(ev.date);
    if (!day) {
      day = { total: 0, subjects: new Map() };
      state.activityByDate.set(ev.date, day);
    }
    let subj = day.subjects.get(ev.subject);
    if (!subj) {
      subj = { count: 0, contents: new Map() };
      day.subjects.set(ev.subject, subj);
    }
    subj.count += 1;
    subj.contents.set(ev.content_id, (subj.contents.get(ev.content_id) || 0) + 1);
    day.total += 1;
  }

  function addActivityEvent(ev) {
    if (!ev || typeof ev.date !== "string" || typeof ev.content_id !== "string" || typeof ev.part !== "string") {
      return false;
    }
    const content = state.contentsById.get(ev.content_id);
    if (!content) return false;
    const subject = ev.subject && state.subjectsBySlug.has(ev.subject) ? ev.subject : content.subject;
    const key = `${ev.date}|${ev.content_id}|${ev.part}`;
    if (state.activityKeys.has(key)) return false;
    const event = { date: ev.date, subject, content_id: ev.content_id, part: ev.part };
    state.activityKeys.add(key);
    state.activity.push(event);
    indexActivityEvent(event);
    return true;
  }

  function applyActivityList(list) {
    state.activity = [];
    state.activityKeys = new Set();
    state.activityByDate = new Map();
    for (const ev of Array.isArray(list) ? list : []) addActivityEvent(ev);
  }

  function mergeAdded(events) {
    let changed = false;
    for (const ev of events || []) {
      if (addActivityEvent(ev)) changed = true;
    }
    return changed;
  }

  // ------------------------------------------------------ schedule (planner)

  function applySchedule(days) {
    state.schedule = new Map();
    for (const d of WEEKDAYS) {
      const list = days && Array.isArray(days[d.key]) ? days[d.key] : [];
      state.schedule.set(d.key, new Set(list.filter((slug) => state.subjectsBySlug.has(slug))));
    }
  }

  function scheduleHas(dayKey, subject) {
    const set = state.schedule.get(dayKey);
    return !!(set && set.has(subject));
  }

  function cloneSchedule() {
    return new Map(Array.from(state.schedule.entries()).map(([k, v]) => [k, new Set(v)]));
  }

  // ------------------------------------------------------------------ render

  function renderTabs() {
    el.tabs.innerHTML = state.subjects
      .map(
        (s) => `
        <button type="button" class="tab" role="tab" id="tab-${esc(s.slug)}" data-subject="${esc(s.slug)}" aria-selected="false" aria-controls="subject-panel" tabindex="-1" style="--subj:${subjColor(s.slug)}">
          <span class="tab-main">
            <span class="tab-dot" aria-hidden="true"></span>
            <span class="tab-name">${esc(s.name)}</span>
            <span class="tab-done" aria-hidden="true">${CHECK_SVG}</span>
          </span>
          <span class="tab-progress" aria-hidden="true"><span class="tab-progress-fill" data-role="tab-fill"></span></span>
        </button>`
      )
      .join("");
    updateTabsSelection();
  }

  function updateTabsSelection() {
    for (const tab of el.tabs.querySelectorAll(".tab")) {
      const isActive = state.view === "subject" && tab.dataset.subject === state.activeSubject;
      const focusable =
        isActive || (state.view === "planner" && tab.dataset.subject === state.activeSubject);
      tab.setAttribute("aria-selected", String(isActive));
      tab.tabIndex = focusable ? 0 : -1;
      if (isActive) el.panel.setAttribute("aria-labelledby", tab.id);
    }
  }

  function syncViewUi() {
    const isPlanner = state.view === "planner";
    el.panel.hidden = isPlanner;
    el.plannerPanel.hidden = !isPlanner;
    el.plannerTab.classList.toggle("is-active", isPlanner);
    el.plannerTab.setAttribute("aria-pressed", String(isPlanner));
    if (isPlanner) el.plannerTab.setAttribute("aria-current", "page");
    else el.plannerTab.removeAttribute("aria-current");
    updateTabsSelection();
  }

  function refreshTabStats() {
    for (const tab of el.tabs.querySelectorAll(".tab")) {
      const slug = tab.dataset.subject;
      const subject = state.subjectsBySlug.get(slug);
      if (!subject) continue;
      const st = subjectStats(slug);
      const pct = pctOf(st.done, st.total);
      const fill = tab.querySelector('[data-role="tab-fill"]');
      if (fill) fill.style.width = `${pct}%`;
      tab.classList.toggle("is-complete", st.total > 0 && st.done >= st.total);
      const label = `${subject.name}: ${fmt(st.done)} de ${fmt(st.total)} itens concluídos (${pct}%)`;
      tab.title = label;
      tab.setAttribute("aria-label", label);
    }
  }

  function refreshGlobal() {
    const g = globalStats();
    const pct = pctOf(g.done, g.total);
    el.overallPercent.textContent = `${pct}%`;
    el.overallCount.textContent = `${fmt(g.done)} de ${fmt(g.total)} itens`;
    el.overallContents.textContent = `${fmt(g.complete)} de ${fmt(g.contents)} conteúdos concluídos`;
    el.overallFill.style.width = `${pct}%`;
    el.overallBar.setAttribute("aria-valuenow", String(pct));
  }

  function refreshSubjectHeader() {
    if (!state.activeSubject) return;
    const st = subjectStats(state.activeSubject);
    const pct = pctOf(st.done, st.total);
    el.subjectFraction.textContent = `${fmt(st.done)} de ${fmt(st.total)} itens`;
    el.subjectPercent.textContent = `${pct}%`;
    el.subjectFill.style.width = `${pct}%`;
    el.subjectBar.setAttribute("aria-valuenow", String(pct));
    el.subjectContents.textContent = `${fmt(st.complete)} de ${fmt(st.contents)} conteúdos concluídos`;
  }

  function refreshStats() {
    refreshGlobal();
    refreshTabStats();
    refreshSubjectHeader();
  }

  // -------------------------------------------------------------- card markup

  function noteClass(action) {
    const sources = action.links.map((l) => l.source);
    if (sources.includes("youtube_busca")) return "action-note note-warn";
    if (sources.includes("artigo_relacionado")) return "action-note note-info";
    return "action-note note-neutral";
  }

  function actionHtml(c, action, done) {
    const part = ACTION_PART + action.key;
    const checked = done.has(part);
    const links = action.links
      .map((link) => {
        const cls = link.source === "youtube_busca" ? "link-btn is-search" : "link-btn";
        return `<a class="${cls}" href="${esc(link.url)}" target="_blank" rel="noopener noreferrer" title="${esc(link.title || link.label)}"><span>${esc(link.label)}</span>${EXTERNAL_SVG}</a>`;
      })
      .join("");
    const note = action.note
      ? `<p class="${noteClass(action)}">${INFO_SVG}<span>${esc(action.note)}</span></p>`
      : "";
    const icon = ACTION_ICONS[action.key] || "";

    return `
      <li class="action${checked ? " is-done" : ""}" data-action-key="${esc(action.key)}">
        <button type="button" class="part-check" role="checkbox" aria-checked="${checked}" data-toggle="part" data-cid="${esc(c.id)}" data-part="${esc(part)}" aria-label="${esc(action.label)} — ${esc(c.title)}">
          ${checkboxBox()}
          <span class="action-info">
            <span class="action-label"><span class="action-icon" aria-hidden="true">${icon}</span><span>${esc(action.label)}</span></span>
            <span class="action-sub">${esc(action.sublabel || "")}</span>
          </span>
        </button>
        ${links ? `<div class="action-links">${links}</div>` : ""}
        ${note}
      </li>`;
  }

  function topicHtml(c, topic, index, done) {
    const part = TOPIC_PART + index;
    const checked = done.has(part);
    return `<li><button type="button" class="topic-chip" role="checkbox" aria-checked="${checked}" data-toggle="part" data-cid="${esc(c.id)}" data-part="${esc(part)}">${checkboxBox()}<span>${esc(topic)}</span></button></li>`;
  }

  function cardHtml(c) {
    const done = getDone(c.id);
    const total = totalParts(c.id);
    const n = done.size;
    const complete = n >= total && total > 0;
    const partial = n > 0 && !complete;
    const pct = pctOf(n, total);
    const actionsDone = c.actions.filter((a) => done.has(ACTION_PART + a.key)).length;
    const topicsDone = c.topics.filter((_, i) => done.has(TOPIC_PART + i)).length;
    const badgeState = complete ? "done" : partial ? "partial" : "todo";
    const badgeLabel = complete ? "Concluído" : partial ? "Em andamento" : "Não iniciado";
    const actionsHtml = c.actions.map((a) => actionHtml(c, a, done)).join("");
    const topicsHtml = c.topics.map((topic, i) => topicHtml(c, topic, i, done)).join("");

    return `
      <article class="card${complete ? " is-complete" : ""}" data-cid="${esc(c.id)}" data-order="${c.order}" aria-labelledby="title-${esc(c.id)}">
        <header class="card-head">
          <span class="card-order" aria-hidden="true">${pad2(c.order)}</span>
          <div class="card-titles">
            <h3 class="card-title" id="title-${esc(c.id)}">${esc(c.title)}</h3>
            <div class="card-meta">
              <span class="pill pill-page" title="Página do checklist no PDF">PDF p. ${esc(c.pdf_page)}</span>
              <span class="card-count" data-role="card-count">${n} de ${total} itens</span>
              <span class="badge" data-role="card-badge" data-state="${badgeState}">${badgeLabel}</span>
            </div>
          </div>
          <div class="card-actions">
            <button type="button" class="content-toggle" role="checkbox" aria-checked="${complete ? "true" : partial ? "mixed" : "false"}" data-toggle="content" data-cid="${esc(c.id)}" title="${complete ? "Desmarcar todos os itens deste conteúdo" : "Marcar todos os itens e concluir este conteúdo"}">
              ${checkboxBox()}<span data-role="content-label">${complete ? "Desmarcar conteúdo inteiro" : "Marcar conteúdo inteiro"}</span>
            </button>
            <button type="button" class="icon-btn collapse-btn" data-toggle="collapse" data-cid="${esc(c.id)}" aria-expanded="true" aria-controls="body-${esc(c.id)}" aria-label="Recolher ${esc(c.title)}" title="Recolher">
              ${CHEVRON_SVG}
            </button>
          </div>
        </header>
        <div class="card-body" id="body-${esc(c.id)}">
          <div class="progress-track card-track" role="progressbar" aria-label="Progresso de ${esc(c.title)}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${pct}" data-role="card-progress">
            <div class="progress-fill" data-role="card-fill" style="width:${pct}%"></div>
          </div>
          <section class="card-section" aria-label="Ações de estudo">
            <div class="section-head">
              <h4 class="section-title">Ações de estudo</h4>
              <span class="section-count" data-role="actions-count">${actionsDone}/${c.actions.length}</span>
            </div>
            <ul class="action-grid">${actionsHtml}</ul>
          </section>
          <section class="card-section" aria-label="Tópicos do conteúdo">
            <div class="section-head">
              <h4 class="section-title">Tópicos do conteúdo</h4>
              <span class="section-count" data-role="topics-count">${topicsDone}/${c.topics.length}</span>
            </div>
            <ul class="topic-list">${topicsHtml}</ul>
          </section>
        </div>
      </article>`;
  }

  function renderSubject(slug) {
    const subject = state.subjectsBySlug.get(slug);
    if (!subject) return;
    el.panel.style.setProperty("--subj", subjColor(slug));
    el.subjectArea.textContent = subject.area;
    el.subjectTitle.textContent = subject.name;
    el.subjectMeta.textContent = `Conteúdos na ordem do checklist do PDF · páginas ${String(subject.pages).replace("-", "–")}`;
    const contents = state.contentsBySubject.get(slug) || [];
    el.list.innerHTML = contents.map(cardHtml).join("");
    for (const c of contents) applyCollapse(c.id);
    refreshSubjectHeader();
    applyFilters();
  }

  function refreshCard(cid) {
    const card = cardEl(cid);
    if (!card) return;
    const c = state.contentsById.get(cid);
    if (!c) return;
    const done = getDone(cid);
    const total = totalParts(cid);
    const n = done.size;
    const complete = n >= total && total > 0;
    const partial = n > 0 && !complete;
    const pct = pctOf(n, total);

    card.classList.toggle("is-complete", complete);

    const toggle = card.querySelector('[data-toggle="content"]');
    if (toggle) {
      toggle.setAttribute("aria-checked", complete ? "true" : partial ? "mixed" : "false");
      toggle.title = complete
        ? "Desmarcar todos os itens deste conteúdo"
        : "Marcar todos os itens e concluir este conteúdo";
    }
    const label = card.querySelector('[data-role="content-label"]');
    if (label) label.textContent = complete ? "Desmarcar conteúdo inteiro" : "Marcar conteúdo inteiro";

    const count = card.querySelector('[data-role="card-count"]');
    if (count) count.textContent = `${n} de ${total} itens`;

    const badge = card.querySelector('[data-role="card-badge"]');
    if (badge) {
      badge.dataset.state = complete ? "done" : partial ? "partial" : "todo";
      badge.textContent = complete ? "Concluído" : partial ? "Em andamento" : "Não iniciado";
    }

    const fill = card.querySelector('[data-role="card-fill"]');
    if (fill) fill.style.width = `${pct}%`;
    const bar = card.querySelector('[data-role="card-progress"]');
    if (bar) bar.setAttribute("aria-valuenow", String(pct));

    for (const btn of card.querySelectorAll('[data-toggle="part"]')) {
      const isDone = done.has(btn.dataset.part);
      btn.setAttribute("aria-checked", String(isDone));
      const actionEl = btn.closest(".action");
      if (actionEl) actionEl.classList.toggle("is-done", isDone);
    }

    const actionsDone = c.actions.filter((a) => done.has(ACTION_PART + a.key)).length;
    const topicsDone = c.topics.filter((_, i) => done.has(TOPIC_PART + i)).length;
    const actionsCount = card.querySelector('[data-role="actions-count"]');
    const topicsCount = card.querySelector('[data-role="topics-count"]');
    if (actionsCount) actionsCount.textContent = `${actionsDone}/${c.actions.length}`;
    if (topicsCount) topicsCount.textContent = `${topicsDone}/${c.topics.length}`;
  }

  // ---------------------------------------------------------------- collapse

  function applyCollapse(cid) {
    const card = cardEl(cid);
    if (!card) return;
    const c = state.contentsById.get(cid);
    const collapsed = state.collapsed.has(cid);
    card.classList.toggle("is-collapsed", collapsed);
    const body = card.querySelector(".card-body");
    if (body) body.hidden = collapsed;
    const btn = card.querySelector('[data-toggle="collapse"]');
    if (btn && c) {
      btn.setAttribute("aria-expanded", String(!collapsed));
      btn.setAttribute("aria-label", `${collapsed ? "Expandir" : "Recolher"} ${c.title}`);
      btn.title = collapsed ? "Expandir" : "Recolher";
    }
  }

  function toggleCollapse(cid) {
    if (state.collapsed.has(cid)) state.collapsed.delete(cid);
    else state.collapsed.add(cid);
    applyCollapse(cid);
  }

  function setAllCollapsed(collapsed) {
    const contents = state.contentsBySubject.get(state.activeSubject) || [];
    for (const c of contents) {
      if (collapsed) state.collapsed.add(c.id);
      else state.collapsed.delete(c.id);
      applyCollapse(c.id);
    }
  }

  // ------------------------------------------------------------ search/filter

  function searchTerms() {
    return norm(state.search).split(/\s+/).filter(Boolean);
  }

  function matchesSearch(c, terms) {
    if (terms.length === 0) return true;
    const haystack = norm(`${c.title} ${c.topics.join(" ")}`);
    return terms.every((term) => haystack.includes(term));
  }

  function filterLabel(filter) {
    if (filter === "pending") return "pendentes";
    if (filter === "done") return "concluídos";
    return "todos";
  }

  function applyFilters() {
    if (!state.activeSubject) return;
    const contents = state.contentsBySubject.get(state.activeSubject) || [];
    const terms = searchTerms();
    const counts = { all: 0, pending: 0, done: 0 };
    let visible = 0;

    for (const c of contents) {
      const card = cardEl(c.id);
      const match = matchesSearch(c, terms);
      const complete = isComplete(c.id);
      if (match) {
        counts.all += 1;
        if (complete) counts.done += 1;
        else counts.pending += 1;
      }
      const show = match && (state.filter === "all" || (state.filter === "pending" ? !complete : complete));
      if (card) card.hidden = !show;
      if (show) visible += 1;
    }

    for (const btn of el.filterButtons) {
      const f = btn.dataset.filter;
      const active = f === state.filter;
      btn.classList.toggle("is-active", active);
      btn.setAttribute("aria-pressed", String(active));
      const countEl = btn.querySelector(".seg-count");
      if (countEl) countEl.textContent = fmt(counts[f] || 0);
    }

    const subject = state.subjectsBySlug.get(state.activeSubject);
    const total = contents.length;
    const query = state.search.trim();
    const filter = state.filter;

    if (visible === 0) {
      el.summary.textContent = query
        ? `Nenhum resultado para “${query}”`
        : "Nenhum conteúdo para exibir com o filtro atual";
    } else if (query) {
      el.summary.textContent = `Mostrando ${fmt(visible)} de ${fmt(total)} conteúdos para “${query}”`;
    } else if (filter === "all") {
      el.summary.textContent = `${countLabel(total, "conteúdo", "conteúdos")} · ${countLabel(counts.pending, "pendente", "pendentes")} · ${countLabel(counts.done, "concluído", "concluídos")}`;
    } else {
      el.summary.textContent = `Mostrando ${fmt(visible)} de ${fmt(total)} conteúdos · filtro: ${filterLabel(filter)}`;
    }

    const isEmpty = visible === 0;
    el.list.hidden = isEmpty;
    el.empty.hidden = !isEmpty;

    if (isEmpty) {
      let title = "Nenhum conteúdo encontrado";
      let text = "";
      const subjName = subject ? subject.name : "desta matéria";
      if (query && filter !== "all") {
        text = `Nenhum conteúdo ${filterLabel(filter)} de ${subjName} corresponde a “${query}”. Tente outro termo ou limpe a busca e os filtros.`;
      } else if (query) {
        text = `Nenhum conteúdo de ${subjName} corresponde a “${query}”. Tente outro termo ou limpe a busca.`;
      } else if (filter === "done") {
        title = "Nada por aqui ainda";
        text = `Nenhum conteúdo de ${subjName} foi concluído ainda. Marque todos os itens de um conteúdo para vê-lo aqui.`;
      } else if (filter === "pending") {
        title = "Tudo em dia!";
        text = `Todos os conteúdos de ${subjName} já foram concluídos.`;
      }
      el.emptyTitle.textContent = title;
      el.emptyText.textContent = text;
      el.emptyAction.textContent = "Limpar busca e filtros";
    }
  }

  function onSearchInput() {
    const value = el.search.value;
    const hadSearch = state.search.trim().length > 0;
    state.search = value;
    const hasSearch = value.trim().length > 0;
    if (!hadSearch && hasSearch) {
      // Ao iniciar uma busca, expande os cartões para mostrar os itens encontrados.
      setAllCollapsed(false);
    }
    applyFilters();
  }

  // -------------------------------------------------------------- save status

  let requestQueue = Promise.resolve();

  function updateSaveIndicator() {
    if (!el.saveStatus) return;
    let status = "saved";
    let label = "Salvo automaticamente";
    if (state.pending > 0) {
      status = "saving";
      label = "Salvando…";
    } else if (state.saveFailed) {
      status = "error";
      label = "Falha ao salvar";
    } else if (state.hasSavedThisSession) {
      label = "Progresso salvo";
    }
    el.saveStatus.dataset.state = status;
    el.saveLabel.textContent = label;

    if (state.lastSavedAt) {
      const date = new Date(state.lastSavedAt);
      if (!Number.isNaN(date.getTime())) {
        el.saveStatus.title = `Último salvamento: ${date.toLocaleString("pt-BR")}`;
      }
    } else {
      el.saveStatus.removeAttribute("title");
    }
  }

  function showToast(message, variant = "info") {
    const toast = document.createElement("div");
    toast.className = `toast toast-${variant}`;
    toast.setAttribute("role", variant === "error" ? "alert" : "status");
    const icon = variant === "error" ? ALERT_SVG : CHECK_CIRCLE_SVG;
    toast.innerHTML = `${icon}<span>${esc(message)}</span>`;
    el.toastRegion.appendChild(toast);
    window.requestAnimationFrame(() => toast.classList.add("is-visible"));
    window.setTimeout(() => {
      toast.classList.remove("is-visible");
      window.setTimeout(() => toast.remove(), 250);
    }, 4200);
  }

  function enqueueRequest(url, payload) {
    state.pending += 1;
    updateSaveIndicator();

    const run = async () => {
      try {
        const response = await fetch(url, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        let body = null;
        try {
          body = await response.json();
        } catch (_) {
          body = null;
        }
        if (!response.ok) {
          throw new Error((body && body.error) || `Erro HTTP ${response.status}`);
        }
        state.saveFailed = false;
        state.hasSavedThisSession = true;
        if (body && body.saved_at) state.lastSavedAt = body.saved_at;
        return body;
      } catch (error) {
        state.saveFailed = true;
        throw error;
      } finally {
        state.pending -= 1;
        updateSaveIndicator();
      }
    };

    const task = requestQueue.then(run, run);
    requestQueue = task.then(
      () => undefined,
      () => undefined
    );
    return task;
  }

  // ---------------------------------------------------------------- mutations

  function afterLocalToggle(cid) {
    refreshCard(cid);
    refreshStats();
    applyFilters();
  }

  function onProgressSaved(body) {
    if (mergeAdded(body && body.added) && state.view === "planner") {
      renderCalendarPanel();
    }
  }

  function togglePart(cid, part) {
    if (state.resetting) return;
    const validParts = state.partsByContent.get(cid);
    if (!validParts || !validParts.includes(part)) return;

    const set = ensureDone(cid);
    const nextDone = !set.has(part);
    if (nextDone) {
      set.add(part);
    } else {
      set.delete(part);
      pruneIfEmpty(cid, set);
    }
    afterLocalToggle(cid);

    enqueueRequest(API.progress, { content_id: cid, part, done: nextDone })
      .then(onProgressSaved)
      .catch(() => {
        // Reverte apenas esta marcação, caso o estado local ainda corresponda à tentativa que falhou.
        const current = state.done.get(cid);
        if (nextDone) {
          if (current && current.has(part)) {
            current.delete(part);
            pruneIfEmpty(cid, current);
          }
        } else if (!current || !current.has(part)) {
          ensureDone(cid).add(part);
        }
        afterLocalToggle(cid);
        showToast("Não foi possível salvar esta marcação. Verifique se o servidor local está rodando e tente novamente.", "error");
      });
  }

  function toggleContent(cid) {
    if (state.resetting) return;
    const parts = state.partsByContent.get(cid);
    if (!parts) return;

    const total = parts.length;
    const wasComplete = countDone(cid) >= total;
    const targetDone = !wasComplete;
    const previous = new Set(state.done.get(cid) || EMPTY_SET);

    if (targetDone) state.done.set(cid, new Set(parts));
    else state.done.delete(cid);
    afterLocalToggle(cid);

    enqueueRequest(API.progress, { content_id: cid, all: targetDone })
      .then(onProgressSaved)
      .catch(() => {
        if (previous.size > 0) state.done.set(cid, previous);
        else state.done.delete(cid);
        afterLocalToggle(cid);
        showToast(
          targetDone
            ? "Não foi possível marcar o conteúdo inteiro. Verifique se o servidor local está rodando e tente novamente."
            : "Não foi possível desmarcar o conteúdo inteiro. Verifique se o servidor local está rodando e tente novamente.",
          "error"
        );
      });
  }

  // ---------------------------------------------------- planner: weekly schedule

  function renderScheduleTable() {
    const todayIdx = weekdayIndex(todayDate());
    const head = `
      <thead>
        <tr>
          <th scope="col" class="sched-corner">Matéria</th>
          ${WEEKDAYS.map(
            (d, i) =>
              `<th scope="col" class="sched-day${i === todayIdx ? " is-today" : ""}"><abbr title="${d.name}">${d.short}</abbr></th>`
          ).join("")}
        </tr>
      </thead>`;

    const rows = state.subjects
      .map((s) => {
        const cells = WEEKDAYS.map((d) => {
          const on = scheduleHas(d.key, s.slug);
          const label = `${s.name} · ${d.name}: ${on ? "planejado (clique para remover)" : "não planejado (clique para planejar)"}`;
          return `<td class="sched-cell"><button type="button" class="plan-cell${on ? " is-on" : ""}" data-plan-day="${d.key}" data-plan-subject="${esc(s.slug)}" aria-pressed="${on}" aria-label="${esc(label)}" title="${esc(s.name)} · ${esc(d.name)}">${CHECK_SVG}</button></td>`;
        }).join("");
        return `
          <tr style="--subj:${subjColor(s.slug)}">
            <th scope="row" class="sched-subj"><span class="sched-subj-dot" aria-hidden="true"></span><span>${esc(s.name)}</span></th>
            ${cells}
          </tr>`;
      })
      .join("");

    el.scheduleTable.innerHTML = `
      <colgroup><col class="sched-col-subj"><col span="7"></colgroup>
      ${head}
      <tbody>${rows}</tbody>`;
    renderPlannedToday();
  }

  function updatePlanCell(btn, dayKey, subject) {
    const on = scheduleHas(dayKey, subject);
    const subjectNameText = subjectName(subject);
    const weekday = WEEKDAYS.find((d) => d.key === dayKey);
    if (!weekday) return;
    const label = `${subjectNameText} · ${weekday.name}: ${on ? "planejado (clique para remover)" : "não planejado (clique para planejar)"}`;
    btn.classList.toggle("is-on", on);
    btn.setAttribute("aria-pressed", String(on));
    btn.setAttribute("aria-label", label);
    btn.title = `${subjectNameText} · ${weekday.name}`;
  }

  function refreshScheduleCells() {
    for (const btn of el.scheduleTable.querySelectorAll(".plan-cell")) {
      updatePlanCell(btn, btn.dataset.planDay, btn.dataset.planSubject);
    }
    renderPlannedToday();
  }

  function renderPlannedToday() {
    const info = WEEKDAYS[weekdayIndex(todayDate())];
    const planned = orderedSubjectSlugs(state.schedule.get(info.key) || new Set());
    if (planned.length === 0) {
      el.plannedToday.innerHTML = `<span class="planned-today-label">Hoje, ${esc(info.long)}:</span> <span class="planned-none">nenhuma matéria planejada</span>`;
      return;
    }
    const chips = planned
      .map(
        (slug) =>
          `<span class="planned-chip"><span class="planned-chip-dot" aria-hidden="true" style="--c:${subjColor(slug)}"></span>${esc(subjectName(slug))}</span>`
      )
      .join("");
    el.plannedToday.innerHTML = `<span class="planned-today-label">Hoje, ${esc(info.long)}:</span> <span class="planned-today-chips">${chips}</span>`;
  }

  function toggleSchedule(dayKey, subject) {
    if (!state.schedule.has(dayKey) || !state.subjectsBySlug.has(subject)) return;
    const set = state.schedule.get(dayKey);
    const planned = !set.has(subject);
    if (planned) set.add(subject);
    else set.delete(subject);

    const btn = el.scheduleTable.querySelector(
      `.plan-cell[data-plan-day="${dayKey}"][data-plan-subject="${CSS.escape(subject)}"]`
    );
    if (btn) updatePlanCell(btn, dayKey, subject);
    renderPlannedToday();

    enqueueRequest(API.schedule, { weekday: dayKey, subject, planned }).catch(() => {
      const current = state.schedule.get(dayKey);
      const unchanged = current && current.has(subject) === planned;
      if (unchanged) {
        if (planned) current.delete(subject);
        else current.add(subject);
      }
      refreshScheduleCells();
      showToast("Não foi possível salvar o cronograma. Verifique se o servidor local está rodando e tente novamente.", "error");
    });
  }

  async function handleClearSchedule() {
    const hasAny = Array.from(state.schedule.values()).some((set) => set.size > 0);
    if (!hasAny) {
      showToast("O cronograma já está vazio.", "info");
      return;
    }
    const ok = window.confirm(
      "Limpar todo o cronograma semanal?\n\nO progresso do checklist e o histórico do calendário não serão afetados."
    );
    if (!ok) return;

    const previous = cloneSchedule();
    for (const set of state.schedule.values()) set.clear();
    refreshScheduleCells();

    try {
      const body = await enqueueRequest(API.schedule, { clear: true });
      applySchedule(body && body.days);
      refreshScheduleCells();
      showToast("Cronograma semanal limpo.", "success");
    } catch (_) {
      state.schedule = previous;
      refreshScheduleCells();
      showToast("Não foi possível limpar o cronograma. Verifique se o servidor local está rodando e tente novamente.", "error");
    }
  }

  // ------------------------------------------------------ planner: calendar

  function buildCalendarWindow() {
    const today = todayDate();
    const thisMonday = addDays(today, -weekdayIndex(today));
    const start = addDays(thisMonday, -52 * 7);
    const end = addDays(thisMonday, 6);
    const weeks = [];
    for (let w = 0; w < 53; w++) {
      const days = [];
      for (let d = 0; d < 7; d++) days.push(addDays(start, w * 7 + d));
      weeks.push(days);
    }
    return {
      todayISO: toISODate(today),
      startISO: toISODate(start),
      endISO: toISODate(end),
      weeks,
    };
  }

  function dayGradient(info) {
    const slugs = orderedSubjectSlugs(new Set(info.subjects.keys()));
    const colors = slugs.map((slug) => subjColor(slug));
    if (colors.length === 1) return colors[0];
    const step = 100 / colors.length;
    const stops = colors.map(
      (color, i) => `${color} ${(i * step).toFixed(2)}% ${((i + 1) * step).toFixed(2)}%`
    );
    return `linear-gradient(180deg, ${stops.join(", ")})`;
  }

  function dayAriaLabel(iso, info, todayISO) {
    const date = parseISODate(iso);
    const human = capitalize(
      new Intl.DateTimeFormat("pt-BR", {
        weekday: "long",
        day: "numeric",
        month: "long",
        year: "numeric",
      }).format(date)
    );
    let label = human;
    if (info) {
      const parts = orderedSubjectSlugs(new Set(info.subjects.keys())).map((slug) => {
        const subj = info.subjects.get(slug);
        return `${subjectName(slug)}: ${countLabel(subj.count, "item", "itens")}`;
      });
      label += ` — ${parts.join("; ")}`;
    } else {
      label += " — sem estudos registrados";
    }
    if (iso === todayISO) label += " (hoje)";
    return label;
  }

  function dayCellHtml(date, todayISO) {
    const iso = toISODate(date);
    if (iso > todayISO) return `<span class="cal-day is-future" aria-hidden="true"></span>`;
    const info = state.activityByDate.get(iso);
    const selected = iso === state.selectedDay;
    const classes = ["cal-day"];
    if (info) classes.push("has-activity");
    if (iso === todayISO) classes.push("is-today");
    if (selected) classes.push("is-selected");
    const style = info ? ` style="background:${dayGradient(info)}"` : "";
    return `<button type="button" class="${classes.join(" ")}" data-cal-date="${iso}" tabindex="${selected ? "0" : "-1"}" aria-pressed="${selected}" aria-label="${esc(dayAriaLabel(iso, info, todayISO))}"${style}></button>`;
  }

  function heatmapHtml(win) {
    const weekLabels = win.weeks.map((days, w) => {
      if (w === 0) return MONTHS_SHORT[days[0].getMonth()];
      for (const d of days) {
        if (d.getDate() === 1) return MONTHS_SHORT[d.getMonth()];
      }
      return "";
    });
    // Se o primeiro mês aparece por poucas semanas, omite o rótulo para não encostar no próximo.
    const firstLabel = weekLabels.findIndex((label) => label);
    if (firstLabel !== -1) {
      const nextLabel = weekLabels.findIndex((label, i) => label && i > firstLabel);
      if (nextLabel !== -1 && nextLabel - firstLabel < 3) weekLabels[firstLabel] = "";
    }
    const monthCells = weekLabels.map(
      (label) => `<span class="month-label">${label ? esc(label) : ""}</span>`
    );
    const cells = [];
    for (const days of win.weeks) {
      for (const d of days) cells.push(dayCellHtml(d, win.todayISO));
    }
    const dayLabels = ["Seg", "", "Qua", "", "Sex", "", ""]
      .map((text) => `<span>${text}</span>`)
      .join("");
    return `
      <div class="heatmap-months" aria-hidden="true">${monthCells.join("")}</div>
      <div class="heatmap-body">
        <div class="heatmap-days" aria-hidden="true">${dayLabels}</div>
        <div class="heatmap-grid" role="group" aria-label="Dias do calendário — use as setas do teclado para navegar">${cells.join("")}</div>
      </div>`;
  }

  function renderCalendarStats(win) {
    let total = 0;
    let days = 0;
    const subjects = new Set();
    for (const [iso, info] of state.activityByDate) {
      if (iso < win.startISO || iso > win.todayISO) continue;
      days += 1;
      total += info.total;
      for (const slug of info.subjects.keys()) subjects.add(slug);
    }

    let streak = 0;
    let cursor = parseISODate(win.todayISO);
    if (!state.activityByDate.has(toISODate(cursor))) cursor = addDays(cursor, -1);
    while (state.activityByDate.has(toISODate(cursor))) {
      streak += 1;
      cursor = addDays(cursor, -1);
    }

    el.calendarStats.innerHTML = `
      <div class="cal-stat"><span class="cal-stat-label">Itens concluídos</span><strong class="cal-stat-value">${fmt(total)}</strong></div>
      <div class="cal-stat"><span class="cal-stat-label">Dias com estudo</span><strong class="cal-stat-value">${fmt(days)}</strong></div>
      <div class="cal-stat"><span class="cal-stat-label">Matérias no período</span><strong class="cal-stat-value">${fmt(subjects.size)}</strong></div>
      <div class="cal-stat"><span class="cal-stat-label">Sequência atual</span><strong class="cal-stat-value">${fmt(streak)} ${streak === 1 ? "dia" : "dias"}</strong></div>`;
  }

  function renderCalendarLegend() {
    const items = state.subjects
      .map(
        (s) =>
          `<span class="legend-item"><span class="legend-swatch" aria-hidden="true" style="--c:${subjColor(s.slug)}"></span>${esc(s.name)}</span>`
      )
      .join("");
    el.calendarLegend.innerHTML =
      items +
      `<span class="legend-item legend-empty"><span class="legend-swatch" aria-hidden="true"></span>Sem estudo</span>`;
  }

  function renderDayDetail() {
    const iso = state.selectedDay;
    if (!iso) return;
    const todayIso = toISODate(todayDate());
    const yesterdayIso = toISODate(addDays(todayDate(), -1));
    const info = state.activityByDate.get(iso);
    const rel = iso === todayIso ? "Hoje" : iso === yesterdayIso ? "Ontem" : "";

    let body;
    if (!info) {
      body = `<p class="day-empty">${
        iso === todayIso
          ? "Nenhum item concluído hoje ainda. Marque uma ação de estudo ou um tópico em qualquer matéria para preencher o calendário."
          : "Nenhum item concluído neste dia."
      }</p>`;
    } else {
      const slugs = orderedSubjectSlugs(new Set(info.subjects.keys()));
      const blocks = slugs
        .map((slug) => {
          const subject = state.subjectsBySlug.get(slug);
          const subjInfo = info.subjects.get(slug);
          const cids = Array.from(subjInfo.contents.keys()).sort((a, b) => {
            const ca = state.contentsById.get(a);
            const cb = state.contentsById.get(b);
            return (ca ? ca.order : 999) - (cb ? cb.order : 999);
          });
          const chips = cids
            .map((cid) => {
              const content = state.contentsById.get(cid);
              const count = subjInfo.contents.get(cid);
              const title = content ? content.title : cid;
              return `<button type="button" class="day-content" data-jump-cid="${esc(cid)}" title="Abrir ${esc(title)} na aba ${esc(subject.name)}"><span>${esc(title)}</span>${count > 1 ? `<span class="day-content-count">${count}×</span>` : ""}</button>`;
            })
            .join("");
          return `
            <div class="day-subject" style="--subj:${subjColor(slug)}">
              <div class="day-subject-head">
                <span class="day-subject-dot" aria-hidden="true"></span>
                <strong class="day-subject-name">${esc(subject.name)}</strong>
                <span class="day-subject-count">${countLabel(subjInfo.count, "item", "itens")}</span>
              </div>
              <div class="day-contents">${chips}</div>
            </div>`;
        })
        .join("");
      body = `<div class="day-subjects">${blocks}</div>`;
    }

    const summary = info
      ? `${countLabel(info.total, "item concluído", "itens concluídos")} · ${countLabel(info.subjects.size, "matéria", "matérias")}`
      : "Sem estudos registrados";

    el.dayDetail.innerHTML = `
      <div class="day-detail-head">
        <div class="day-detail-date">
          ${rel ? `<span class="day-relative">${rel}</span>` : ""}
          <h4 class="day-detail-title">${esc(formatLongDate(iso))}</h4>
        </div>
        <span class="day-detail-summary">${summary}</span>
      </div>
      ${body}`;
  }

  function renderCalendarPanel() {
    const win = buildCalendarWindow();
    state.calendarWindow = win;
    if (!state.selectedDay || state.selectedDay < win.startISO || state.selectedDay > win.todayISO) {
      state.selectedDay = win.todayISO;
    }
    el.heatmap.innerHTML = heatmapHtml(win);
    el.calendarRange.textContent = `Últimos 12 meses · ${formatShortDate(win.startISO)} a ${formatShortDate(win.todayISO)} · cada quadradinho é um dia`;
    renderCalendarStats(win);
    renderCalendarLegend();
    renderDayDetail();
    hideTooltip();
    window.requestAnimationFrame(() => {
      el.heatmapScroll.scrollLeft = el.heatmapScroll.scrollWidth;
    });
  }

  function renderPlanner() {
    renderScheduleTable();
    renderCalendarPanel();
  }

  // -------------------------------------------------------- calendar tooltip

  function renderTooltipContent(iso) {
    const info = state.activityByDate.get(iso);
    const date = parseISODate(iso);
    const isToday = iso === toISODate(todayDate());
    const title = `${WEEKDAY_TOOLTIP[weekdayIndex(date)]}, ${date.getDate()} ${MONTHS_SHORT[date.getMonth()]} ${date.getFullYear()}${isToday ? " · hoje" : ""}`;
    if (!info) {
      return `<p class="cal-tooltip-title">${esc(title)}</p><p class="cal-tooltip-foot">Sem estudos registrados</p>`;
    }
    const slugs = orderedSubjectSlugs(new Set(info.subjects.keys()));
    const rows = slugs
      .map((slug) => {
        const subjInfo = info.subjects.get(slug);
        return `<li><span class="cal-tooltip-dot" aria-hidden="true" style="--c:${subjColor(slug)}"></span><span class="cal-tooltip-name">${esc(subjectName(slug))}</span><strong>${fmt(subjInfo.count)}</strong></li>`;
      })
      .join("");
    return `
      <p class="cal-tooltip-title">${esc(title)}</p>
      <ul class="cal-tooltip-list">${rows}</ul>
      <p class="cal-tooltip-foot">${countLabel(info.total, "item concluído", "itens concluídos")}</p>`;
  }

  function showTooltip(cell) {
    const iso = cell && cell.dataset ? cell.dataset.calDate : null;
    if (!iso) return;
    el.calTooltip.innerHTML = renderTooltipContent(iso);
    el.calTooltip.hidden = false;
    const rect = cell.getBoundingClientRect();
    const tw = el.calTooltip.offsetWidth;
    const th = el.calTooltip.offsetHeight;
    let left = rect.left + rect.width / 2 - tw / 2;
    left = Math.max(8, Math.min(left, window.innerWidth - tw - 8));
    let top = rect.top - th - 8;
    if (top < 8) top = rect.bottom + 8;
    top = Math.max(8, Math.min(top, window.innerHeight - th - 8));
    el.calTooltip.style.left = `${Math.round(left)}px`;
    el.calTooltip.style.top = `${Math.round(top)}px`;
  }

  function hideTooltip() {
    if (!el.calTooltip) return;
    el.calTooltip.hidden = true;
    el.calTooltip.innerHTML = "";
  }

  function selectDay(iso, opts = {}) {
    const target = el.heatmap.querySelector(`.cal-day[data-cal-date="${CSS.escape(iso)}"]`);
    if (!target) return;
    const prev = el.heatmap.querySelector(".cal-day.is-selected");
    if (prev && prev !== target) {
      prev.classList.remove("is-selected");
      prev.setAttribute("aria-pressed", "false");
      prev.tabIndex = -1;
    }
    state.selectedDay = iso;
    target.classList.add("is-selected");
    target.setAttribute("aria-pressed", "true");
    target.tabIndex = 0;
    renderDayDetail();
    if (opts.focus) target.focus({ preventScroll: false });
  }

  function onHeatmapKeydown(event) {
    const cell = event.target.closest(".cal-day[data-cal-date]");
    if (!cell) return;
    const currentIso = cell.dataset.calDate;
    const current = parseISODate(currentIso);
    const win = state.calendarWindow;
    if (!win) return;

    const clamp = (date) => {
      const iso = toISODate(date);
      if (iso > win.todayISO) return parseISODate(win.todayISO);
      if (iso < win.startISO) return parseISODate(win.startISO);
      return date;
    };

    if (event.key === "ArrowLeft") {
      event.preventDefault();
      selectDay(toISODate(clamp(addDays(current, -1))), { focus: true });
    } else if (event.key === "ArrowRight") {
      event.preventDefault();
      selectDay(toISODate(clamp(addDays(current, 1))), { focus: true });
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      selectDay(toISODate(clamp(addDays(current, -7))), { focus: true });
    } else if (event.key === "ArrowDown") {
      event.preventDefault();
      selectDay(toISODate(clamp(addDays(current, 7))), { focus: true });
    } else if (event.key === "Home") {
      event.preventDefault();
      selectDay(toISODate(addDays(current, -weekdayIndex(current))), { focus: true });
    } else if (event.key === "End") {
      event.preventDefault();
      selectDay(toISODate(clamp(addDays(current, 6 - weekdayIndex(current)))), { focus: true });
    }
  }

  // -------------------------------------------------- calendar day → checklist

  function goToContent(cid) {
    const content = state.contentsById.get(cid);
    if (!content) return;
    state.filter = "all";
    state.search = "";
    el.search.value = "";
    state.collapsed.delete(cid);

    if (state.view === "subject" && state.activeSubject === content.subject) {
      applyCollapse(cid);
      applyFilters();
    } else {
      selectSubject(content.subject, { noScroll: true });
    }

    const card = cardEl(cid);
    if (!card) return;
    window.requestAnimationFrame(() => {
      card.scrollIntoView({ behavior: prefersReducedMotion() ? "auto" : "smooth", block: "start" });
      card.classList.remove("is-flash");
      void card.offsetWidth;
      card.classList.add("is-flash");
      window.setTimeout(() => card.classList.remove("is-flash"), 1900);
    });
  }

  // -------------------------------------------------------------------- reset

  async function handleReset() {
    if (state.resetting) return;
    const ok = window.confirm(
      "Zerar todo o progresso e o histórico do calendário?\n\nTodas as marcações de estudo e os registros do calendário serão apagados e não poderão ser recuperados. O cronograma semanal será mantido."
    );
    if (!ok) return;

    state.resetting = true;
    el.reset.disabled = true;
    const originalLabel = el.reset.textContent;
    el.reset.textContent = "Zerando…";

    try {
      const body = await enqueueRequest(API.reset, { confirm: true });
      applySnapshot(body || { done: {} });
      applyActivityList(body && body.activity ? body.activity : []);
      refreshStats();
      if (state.activeSubject) {
        const contents = state.contentsBySubject.get(state.activeSubject) || [];
        for (const c of contents) refreshCard(c.id);
        applyFilters();
      }
      if (state.view === "planner") renderCalendarPanel();
      showToast("Progresso e calendário zerados com sucesso.", "success");
    } catch (_) {
      showToast("Não foi possível zerar o progresso. Verifique se o servidor local está rodando e tente novamente.", "error");
    } finally {
      state.resetting = false;
      el.reset.disabled = false;
      el.reset.textContent = originalLabel;
    }
  }

  // -------------------------------------------------------------- view switch

  function scrollWorkspaceIntoView() {
    const stickyOffset = el.tabsBar ? el.tabsBar.offsetHeight : 0;
    const target = el.workspace.getBoundingClientRect().top + window.scrollY - stickyOffset - 14;
    if (window.scrollY > target + 4) {
      window.scrollTo({ top: Math.max(0, target), behavior: "auto" });
    }
  }

  function scrollActiveTabIntoView(behavior = "auto") {
    if (!state.activeSubject) return;
    const activeTab = el.tabs.querySelector(`.tab[data-subject="${CSS.escape(state.activeSubject)}"]`);
    if (!activeTab || el.tabs.scrollWidth <= el.tabs.clientWidth + 1) return;
    const barRect = el.tabs.getBoundingClientRect();
    const tabRect = activeTab.getBoundingClientRect();
    if (tabRect.left < barRect.left || tabRect.right > barRect.right) {
      el.tabs.scrollBy({ left: tabRect.left - barRect.left - 16, behavior });
    }
  }

  function selectSubject(slug, opts = {}) {
    if (!state.subjectsBySlug.has(slug)) return;
    const prevView = state.view;
    const changedSubject = state.activeSubject !== slug;
    state.view = "subject";
    state.activeSubject = slug;

    if (!opts.skipStorage) {
      try {
        localStorage.setItem(STORAGE_KEY, slug);
      } catch (_) {
        /* localStorage indisponível */
      }
    }
    if (!opts.skipHash) {
      try {
        history.replaceState(null, "", `#${slug}`);
      } catch (_) {
        /* history indisponível */
      }
    }

    syncViewUi();
    scrollActiveTabIntoView(opts.focusTab ? "smooth" : "auto");

    if (changedSubject) {
      state.search = "";
      if (el.search) el.search.value = "";
      renderSubject(slug);
    }
    if (!opts.noScroll && (changedSubject || prevView !== "subject")) scrollWorkspaceIntoView();
    if (opts.focusTab) {
      const activeTab = el.tabs.querySelector(`.tab[data-subject="${CSS.escape(slug)}"]`);
      if (activeTab) activeTab.focus({ preventScroll: true });
    }
  }

  function openPlanner(opts = {}) {
    const wasPlanner = state.view === "planner";
    state.view = "planner";
    if (!opts.skipHash) {
      try {
        history.replaceState(null, "", `#${PLANNER_HASH}`);
      } catch (_) {
        /* history indisponível */
      }
    }
    syncViewUi();
    renderPlanner();
    if (!opts.noScroll && !wasPlanner) scrollWorkspaceIntoView();
  }

  function pickInitialSubject() {
    const hash = readHash();
    if (state.subjectsBySlug.has(hash)) return hash;
    try {
      const stored = localStorage.getItem(STORAGE_KEY);
      if (stored && state.subjectsBySlug.has(stored)) return stored;
    } catch (_) {
      /* localStorage indisponível */
    }
    return state.subjects[0].slug;
  }

  function handleHashChange() {
    const hash = readHash();
    if (hash === PLANNER_HASH) {
      if (state.view !== "planner") openPlanner();
    } else if (state.subjectsBySlug.has(hash) && (state.view !== "subject" || state.activeSubject !== hash)) {
      selectSubject(hash);
    }
  }

  // -------------------------------------------------------------------- events

  function bindEvents() {
    el.tabs.addEventListener("click", (event) => {
      const tab = event.target.closest(".tab");
      if (!tab || !el.tabs.contains(tab)) return;
      selectSubject(tab.dataset.subject);
    });

    el.tabs.addEventListener("keydown", (event) => {
      const tabs = Array.from(el.tabs.querySelectorAll(".tab"));
      const current = tabs.indexOf(document.activeElement);
      if (current === -1) return;
      let nextIndex = null;
      if (event.key === "ArrowRight") nextIndex = (current + 1) % tabs.length;
      else if (event.key === "ArrowLeft") nextIndex = (current - 1 + tabs.length) % tabs.length;
      else if (event.key === "Home") nextIndex = 0;
      else if (event.key === "End") nextIndex = tabs.length - 1;
      else return;
      event.preventDefault();
      const next = tabs[nextIndex];
      if (next) selectSubject(next.dataset.subject, { focusTab: true });
    });

    el.plannerTab.addEventListener("click", () => {
      openPlanner();
    });

    el.list.addEventListener("click", (event) => {
      const btn = event.target.closest("button[data-toggle]");
      if (!btn || !el.list.contains(btn)) return;
      const cid = btn.dataset.cid;
      const kind = btn.dataset.toggle;
      if (kind === "part") togglePart(cid, btn.dataset.part);
      else if (kind === "content") toggleContent(cid);
      else if (kind === "collapse") toggleCollapse(cid);
    });

    el.search.addEventListener("input", onSearchInput);

    for (const btn of el.filterButtons) {
      btn.addEventListener("click", () => {
        const filter = btn.dataset.filter;
        if (!["all", "pending", "done"].includes(filter)) return;
        state.filter = filter;
        applyFilters();
      });
    }

    el.expandAll.addEventListener("click", () => setAllCollapsed(false));
    el.collapseAll.addEventListener("click", () => setAllCollapsed(true));

    el.emptyAction.addEventListener("click", () => {
      state.search = "";
      el.search.value = "";
      state.filter = "all";
      applyFilters();
      el.search.focus();
    });

    el.reset.addEventListener("click", handleReset);
    el.retry.addEventListener("click", () => window.location.reload());

    // ----- cronograma
    el.scheduleTable.addEventListener("click", (event) => {
      const btn = event.target.closest(".plan-cell");
      if (!btn || !el.scheduleTable.contains(btn)) return;
      toggleSchedule(btn.dataset.planDay, btn.dataset.planSubject);
    });
    el.clearSchedule.addEventListener("click", handleClearSchedule);

    // ----- calendário
    el.heatmap.addEventListener("click", (event) => {
      const cell = event.target.closest(".cal-day[data-cal-date]");
      if (!cell) return;
      hideTooltip();
      selectDay(cell.dataset.calDate);
    });
    el.heatmap.addEventListener("keydown", onHeatmapKeydown);
    el.heatmap.addEventListener("mouseover", (event) => {
      const cell = event.target.closest(".cal-day[data-cal-date]");
      if (cell) showTooltip(cell);
    });
    el.heatmap.addEventListener("mouseout", (event) => {
      const cell = event.target.closest(".cal-day[data-cal-date]");
      if (cell) hideTooltip();
    });
    el.heatmap.addEventListener("focusin", (event) => {
      const cell = event.target.closest(".cal-day[data-cal-date]");
      if (cell) showTooltip(cell);
    });
    el.heatmap.addEventListener("focusout", () => hideTooltip());
    el.dayDetail.addEventListener("click", (event) => {
      const btn = event.target.closest("[data-jump-cid]");
      if (btn) goToContent(btn.dataset.jumpCid);
    });
    window.addEventListener("scroll", hideTooltip, true);
    window.addEventListener("resize", hideTooltip);

    window.addEventListener("hashchange", handleHashChange);
  }

  // ------------------------------------------------------------------- update
  function formatCommitDate(value) {
    if (!value) return "";
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return "";
    return new Intl.DateTimeFormat("pt-BR", { day: "2-digit", month: "short", year: "numeric" }).format(date);
  }

  function renderUpdateBanner(info) {
    const url = info.compare_url || info.latest_url || info.repo_url || "";
    const date = formatCommitDate(info.latest_date);
    const commitLine = info.latest_message
      ? `<p class="update-commit">Última mudança: <strong>${esc(info.latest_message)}</strong>${date ? ` · ${esc(date)}` : ""}</p>`
      : "";
    el.updateBanner.innerHTML = `
      <span class="update-icon" aria-hidden="true">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12M7.5 10.5L12 15l4.5-4.5M5 20h14"></path></svg>
      </span>
      <div class="update-text">
        <p class="update-title">Atualização disponível no GitHub${info.latest ? ` <span class="update-version">${esc(info.latest)}</span>` : ""}</p>
        <p class="update-desc">Feche este terminal com <kbd>Ctrl+C</kbd> e abra o <strong>iniciar.bat</strong> novamente para baixar a versão nova automaticamente. Seu progresso, calendário e cronograma são preservados.</p>
        ${commitLine}
      </div>
      <div class="update-actions">
        ${url ? `<a class="update-link" href="${esc(url)}" target="_blank" rel="noopener noreferrer">Ver no GitHub${EXTERNAL_SVG}</a>` : ""}
        <button type="button" class="update-dismiss" data-dismiss-update>Dispensar</button>
      </div>`;
    el.updateWrap.hidden = false;
    const dismissBtn = el.updateBanner.querySelector("[data-dismiss-update]");
    if (dismissBtn) {
      dismissBtn.addEventListener("click", () => {
        try {
          if (info.latest) window.localStorage.setItem(UPDATE_DISMISS_KEY, info.latest);
        } catch (_) {
          /* armazenamento indisponível: apenas oculta nesta visita */
        }
        el.updateWrap.hidden = true;
      });
    }
  }

  async function checkForUpdates() {
    try {
      const response = await fetch(API.update, { cache: "no-store" });
      if (!response.ok) return;
      const info = await response.json();
      if (!info || !info.update_available) return;
      let dismissed = null;
      try {
        dismissed = window.localStorage.getItem(UPDATE_DISMISS_KEY);
      } catch (_) {
        dismissed = null;
      }
      if (dismissed && dismissed === info.latest) return;
      renderUpdateBanner(info);
    } catch (error) {
      console.debug("Verificação de atualização indisponível:", error);
    }
  }

  // ---------------------------------------------------------------------- init

  async function init() {
    bindEvents();
    try {
      const [dataResponse, progressResponse, activityResponse, scheduleResponse] = await Promise.all([
        fetch(API.data, { cache: "no-store" }),
        fetch(API.progress, { cache: "no-store" }),
        fetch(API.activity, { cache: "no-store" }),
        fetch(API.schedule, { cache: "no-store" }),
      ]);
      if (!dataResponse.ok) throw new Error(`Falha ao carregar o checklist (HTTP ${dataResponse.status}).`);
      if (!progressResponse.ok) throw new Error(`Falha ao carregar o progresso (HTTP ${progressResponse.status}).`);
      if (!activityResponse.ok) throw new Error(`Falha ao carregar o calendário (HTTP ${activityResponse.status}).`);
      if (!scheduleResponse.ok) throw new Error(`Falha ao carregar o cronograma (HTTP ${scheduleResponse.status}).`);

      const [data, snapshot, activitySnapshot, scheduleSnapshot] = await Promise.all([
        dataResponse.json(),
        progressResponse.json(),
        activityResponse.json(),
        scheduleResponse.json(),
      ]);

      prepare(data);
      applySnapshot(snapshot);
      applyActivityList(activitySnapshot && activitySnapshot.activity);
      applySchedule(scheduleSnapshot && scheduleSnapshot.days);
      state.lastSavedAt = (snapshot && snapshot.saved_at) || null;

      el.loading.hidden = true;
      renderTabs();
      refreshStats();
      updateSaveIndicator();

      const initialHash = readHash();
      const initialSubject = pickInitialSubject();
      selectSubject(initialSubject, { skipHash: true, noScroll: true });
      if (initialHash === PLANNER_HASH) openPlanner({ noScroll: true });
      checkForUpdates();
    } catch (error) {
      console.error(error);
      el.loading.hidden = true;
      el.panel.hidden = true;
      el.plannerPanel.hidden = true;
      el.error.hidden = false;
      el.errorMsg.textContent =
        (error && error.message) || "Verifique se o servidor local está rodando e tente novamente.";
    }
  }

  init();
})();
