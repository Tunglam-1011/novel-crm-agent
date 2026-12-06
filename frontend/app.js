/* HookLab 钩子工坊 · front-end controller */

const VISUAL_STYLES = ["Q版古风漫画", "日系黑白", "国潮插画", "现代都市漫"];
const PANEL_OPTIONS = [3, 4, 5];

const STAGE_ICONS = {
  acquisition:
    '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 11v2a1 1 0 0 0 1 1h3l5 4V6L7 10H4a1 1 0 0 0-1 1z"/><path d="M16 9a4 4 0 0 1 0 6"/><path d="M19 6a8 8 0 0 1 0 12"/></svg>',
  recall:
    '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/></svg>',
  conversion:
    '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 7.5-2"/></svg>',
};

const ICON_CHECK =
  '<svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12l5 5 9-10"/></svg>';
const ICON_COPY =
  '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/></svg>';
const ICON_OK =
  '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M8 12l3 3 5-6"/></svg>';
const ICON_WARN =
  '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l9 16H3z"/><path d="M12 10v4M12 17h.01"/></svg>';

const EXTRA_LABELS = {
  estimated_duration: "预计时长",
  opening_3s_hook: "前 3 秒钩子",
  cover_line: "封面大字",
  interaction_question: "评论区互动问题",
  topic_tag: "话题标签",
  highlight_quote: "金句摘录",
  deep_link_tip: "落地页跳转",
  send_timing: "建议发送时段",
  benefit_hook: "回流福利",
  compliance_suffix: "合规后缀",
  button_text: "主按钮",
  secondary_button: "次按钮",
  next_chapter_preview: "下章预告",
  action_prompt: "行动按钮",
};

const state = {
  metadata: null,
  health: null,
  isDemoMode: false,
  view: "source",
  crmStage: "acquisition",
  selectedChannels: new Set(),
  visualStyle: "Q版古风漫画",
  panelCount: 4,
  activeSampleId: null,
  analysis: null,
  selectedClimaxIds: new Set(),
  selectedHookId: null,
  hookEdits: {},
  comicResult: null,
  copyResult: null,
  comicBusy: false,
  copyBusy: false,
  activePane: "comic",
  activeCopyChannelId: null,
  expandedPanelPrompts: new Set(),
  llmOverride: loadStoredConfig(),
};

const $ = (id) => document.getElementById(id);

/* ---------- Utilities ---------- */
function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

function loadStoredConfig() {
  try {
    const raw = sessionStorage.getItem("novel_crm_llm_override");
    return raw ? JSON.parse(raw) : { base_url: "", model: "", api_key: "" };
  } catch {
    return { base_url: "", model: "", api_key: "" };
  }
}

function saveStoredConfig(cfg) {
  state.llmOverride = cfg;
  try {
    sessionStorage.setItem("novel_crm_llm_override", JSON.stringify(cfg));
  } catch {
    /* storage may be unavailable */
  }
}

function getEffectiveLLMOverride() {
  const { base_url, model, api_key } = state.llmOverride || {};
  if (!base_url && !model && !api_key) return null;
  return { base_url: base_url || null, model: model || null, api_key: api_key || null };
}

function showToast(msg) {
  const el = $("toast");
  el.textContent = msg;
  el.classList.remove("hidden");
  el.style.animation = "none";
  void el.offsetWidth;
  el.style.animation = "";
  clearTimeout(showToast._t);
  showToast._t = setTimeout(() => el.classList.add("hidden"), 2400);
}

function showError(title, message) {
  $("error-title").textContent = title;
  $("error-message").textContent = message;
  $("error-banner").classList.remove("hidden");
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function hideError() {
  $("error-banner").classList.add("hidden");
}

function setBusy(text) {
  if (text) {
    $("busy-text").textContent = text;
    $("busy").classList.remove("hidden");
  } else {
    $("busy").classList.add("hidden");
  }
}

async function copyText(text, label = "内容") {
  try {
    await navigator.clipboard.writeText(text);
    showToast(`已复制${label}`);
  } catch {
    showToast("复制失败，请手动选中复制");
  }
}

async function apiPost(url, body) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    let msg = data.detail || `请求失败（HTTP ${res.status}）`;
    if (Array.isArray(msg)) msg = msg.map((d) => d.msg || JSON.stringify(d)).join("；");
    throw new Error(msg);
  }
  return data;
}

function stageSpec(stageId) {
  return (state.metadata?.crm_stages || []).find((s) => s.stage_id === stageId);
}

function channelSpec(channelId) {
  return (state.metadata?.channels || []).find((c) => c.channel_id === channelId);
}

/* ---------- Navigation ---------- */
function canEnter(view) {
  if (view === "source") return true;
  if (view === "plan") return Boolean(state.analysis);
  if (view === "output") return Boolean(state.comicResult || state.copyResult || state.comicBusy || state.copyBusy);
  return false;
}

function goTo(view) {
  if (!canEnter(view)) return;
  state.view = view;
  document.querySelectorAll(".view").forEach((v) => v.classList.toggle("is-active", v.id === `view-${view}`));
  refreshStepper();
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function refreshStepper() {
  const order = ["source", "plan", "output"];
  const currentIdx = order.indexOf(state.view);
  document.querySelectorAll(".step").forEach((btn) => {
    const v = btn.dataset.view;
    const idx = order.indexOf(v);
    btn.disabled = !canEnter(v);
    btn.classList.toggle("is-current", v === state.view);
    btn.classList.toggle("is-done", idx < currentIdx && canEnter(v));
  });
}

function updateModeChip(mode) {
  $("mode-chip").classList.toggle("hidden", mode !== "mock_preview");
}

function refreshLLMStatus() {
  const o = state.llmOverride || {};
  const local = (o.base_url || "").includes("localhost") || (o.base_url || "").includes("127.0.0.1");
  const configured = Boolean((o.api_key || "").trim() || local || state.health?.llm_configured);
  const model = (o.model || "").trim() || state.health?.default_model || "未命名模型";
  $("llm-dot").className = `dot ${configured ? "dot-ok" : "dot-warn"}`;
  $("llm-status-text").textContent = configured ? model : "未配置 API Key";
}

/* ---------- Source view ---------- */
function renderSampleTabs() {
  const box = $("sample-tabs");
  box.innerHTML = "";
  (state.metadata?.sample_novels || []).forEach((s) => {
    const b = document.createElement("button");
    b.type = "button";
    b.role = "tab";
    b.className = "sample-tab" + (s.id === state.activeSampleId ? " is-on" : "");
    b.textContent = s.label;
    b.addEventListener("click", () => fillSample(s));
    box.appendChild(b);
  });
}

function fillSample(sample) {
  state.activeSampleId = sample.id;
  $("novel-title").value = sample.title;
  $("novel-text").value = sample.text;
  $("genre-select").value = sample.genre;
  $("audience-select").value = sample.target_audience;
  $("format-select").value = sample.content_format;
  state.visualStyle = sample.visual_style;
  renderSampleTabs();
  renderStyleSeg();
  updateCharCount();
}

function updateCharCount() {
  $("text-char-count").textContent = `${$("novel-text").value.trim().length} 字`;
}

function renderJourney() {
  const box = $("journey");
  box.innerHTML = "";
  (state.metadata?.crm_stages || []).forEach((s) => {
    const b = document.createElement("button");
    b.type = "button";
    b.setAttribute("role", "radio");
    b.setAttribute("aria-checked", String(s.stage_id === state.crmStage));
    b.className = "j-node" + (s.stage_id === state.crmStage ? " is-on" : "");
    b.innerHTML = `<span class="j-dot">${STAGE_ICONS[s.stage_id] || ""}</span>
      <span class="j-name">${escapeHtml(s.stage_label)}</span>
      <span class="j-sub">${s.default_channels.length} 个渠道</span>`;
    b.addEventListener("click", () => selectStage(s.stage_id));
    box.appendChild(b);
  });

  const spec = stageSpec(state.crmStage);
  $("journey-detail").innerHTML = spec
    ? `<div><b>对谁说：</b>${escapeHtml(spec.target_segment)}</div>
       <div><b>怎么选钩子：</b>${escapeHtml(spec.hook_selection_rule)}</div>
       <div><b>漫画停在哪：</b>${escapeHtml(spec.comic_breakpoint_rule)}</div>`
    : "";
}

function selectStage(stageId) {
  state.crmStage = stageId;
  const spec = stageSpec(stageId);
  state.selectedChannels = new Set(spec ? spec.default_channels : []);
  renderJourney();
  renderChannelChips();
}

function renderChannelChips() {
  const box = $("channel-chips");
  box.innerHTML = "";
  (state.metadata?.channels || [])
    .filter((c) => c.stage === state.crmStage)
    .forEach((ch) => {
      const on = state.selectedChannels.has(ch.channel_id);
      const b = document.createElement("button");
      b.type = "button";
      b.className = "chip" + (on ? " is-on" : "");
      b.title = ch.description;
      b.setAttribute("aria-pressed", String(on));
      b.innerHTML = `${on ? `<span class="tick">${ICON_CHECK}</span>` : ""}${escapeHtml(ch.channel_name)}`;
      b.addEventListener("click", () => {
        if (on && state.selectedChannels.size === 1) {
          showToast("至少保留 1 个渠道");
          return;
        }
        on ? state.selectedChannels.delete(ch.channel_id) : state.selectedChannels.add(ch.channel_id);
        renderChannelChips();
      });
      box.appendChild(b);
    });
}

function renderSeg(boxId, options, current, onPick, labelFn = (x) => x) {
  const box = $(boxId);
  box.innerHTML = "";
  options.forEach((opt) => {
    const b = document.createElement("button");
    b.type = "button";
    b.className = opt === current ? "is-on" : "";
    b.textContent = labelFn(opt);
    b.addEventListener("click", () => onPick(opt));
    box.appendChild(b);
  });
}

function renderStyleSeg() {
  renderSeg("style-seg", VISUAL_STYLES, state.visualStyle, (v) => {
    state.visualStyle = v;
    renderStyleSeg();
  });
}

function renderPanelSeg() {
  renderSeg(
    "panel-seg",
    PANEL_OPTIONS,
    state.panelCount,
    (v) => {
      state.panelCount = v;
      renderPanelSeg();
    },
    (v) => `${v} 格`
  );
}

function collectInput() {
  return {
    novel_text: $("novel-text").value.trim(),
    novel_title: $("novel-title").value.trim() || null,
    genre: $("genre-select").value,
    target_audience: $("audience-select").value,
    crm_stage: state.crmStage,
    visual_style: state.visualStyle,
    panel_count: state.panelCount,
    content_format: $("format-select").value,
    llm_override: getEffectiveLLMOverride(),
  };
}

/* ---------- Stage 1 ---------- */
async function runAnalyze(useDemo) {
  hideError();
  const payload = collectInput();
  if (payload.novel_text.length < 50) {
    showError("字数不足", "请至少输入 50 字的小说片段，或点上方样章一键填充。");
    return;
  }
  state.isDemoMode = useDemo;
  setBusy(useDemo ? "载入离线演示数据" : "正在读小说、排爽点");
  try {
    const data = await apiPost(useDemo ? "/api/demo/analyze" : "/api/analyze", payload);
    state.analysis = data;
    state.comicResult = null;
    state.copyResult = null;
    state.hookEdits = {};
    state.expandedPanelPrompts.clear();
    $("comic-content").classList.add("hidden");
    $("comic-empty").textContent = "还没有生成漫画分镜。回到策划页点击“只做漫画”或“同时生成”。";
    $("comic-empty").classList.remove("hidden");
    $("copy-content").classList.add("hidden");
    $("copy-empty").textContent = "还没有生成 CRM 文案。回到策划页点击“只做文案”或“同时生成”。";
    $("copy-empty").classList.remove("hidden");
    setTrackDot("comic", "idle");
    setTrackDot("copy", "idle");
    const rec = data.climaxes.filter((c) => c.recommended_for_stage).map((c) => c.id);
    state.selectedClimaxIds = new Set(rec.length ? rec : [data.climaxes[0].id]);
    state.selectedHookId = data.hook_plans[0]?.id || null;
    updateModeChip(data.mode);
    renderPlan();
    goTo("plan");
  } catch (err) {
    showError("解析失败", err.message);
  } finally {
    setBusy(null);
  }
}

function roleClass(role) {
  if ((role || "").includes("主角")) return "r-hero";
  if ((role || "").includes("反派")) return "r-villain";
  return "r-side";
}

function renderPlan() {
  const d = state.analysis;
  if (!d) return;
  $("plan-heading").textContent = `《${d.inferred_title}》`;
  $("plan-summary").textContent = d.chapter_summary;
  $("plan-conflict").textContent = d.core_conflict;
  $("plan-model-tag").textContent = d.mode === "mock_preview" ? "离线演示" : d.model_used;
  const spec = stageSpec(d.crm_stage);
  $("hook-stage-tag").textContent = spec ? `面向 ${spec.stage_label}` : d.crm_stage;

  $("cast-list").innerHTML = d.characters
    .map(
      (c) => `<li>
        <span class="avatar ${roleClass(c.role)}">${escapeHtml((c.name || "?").slice(0, 1))}</span>
        <div>
          <div class="cast-name">${escapeHtml(c.name)}<span class="cast-role">${escapeHtml(c.role)}</span></div>
          <div class="cast-line">${escapeHtml(c.traits)}</div>
          <div class="cast-line">${escapeHtml(c.relationship)}</div>
        </div>
      </li>`
    )
    .join("");

  renderClimaxBoard();
  renderHooks();
}

function renderClimaxBoard() {
  const d = state.analysis;
  const board = $("climax-board");
  board.innerHTML = "";
  d.climaxes.forEach((c) => {
    const on = state.selectedClimaxIds.has(c.id);
    const li = document.createElement("li");
    li.className = "heat-item" + (on ? " is-on" : "");
    li.setAttribute("role", "checkbox");
    li.setAttribute("aria-checked", String(on));
    li.tabIndex = 0;
    li.innerHTML = `
      <span class="check">${ICON_CHECK}</span>
      <div>
        <div class="heat-title">${escapeHtml(c.title)}
          <span class="heat-cat">${escapeHtml(c.category)}</span>
          ${c.recommended_for_stage ? '<span class="heat-fit">契合本阶段</span>' : ""}
        </div>
        <div class="heat-bar"><span style="width:${Math.max(4, Math.min(100, c.score))}%"></span></div>
        <div class="heat-quote">“${escapeHtml(c.source_quote)}”</div>
        <div class="heat-reason">${escapeHtml(c.reason)}</div>
      </div>
      <div class="heat-score">${c.score}<small> 分</small></div>`;
    const toggle = () => {
      if (state.selectedClimaxIds.has(c.id)) {
        if (state.selectedClimaxIds.size === 1) {
          showToast("至少保留 1 个爽点");
          return;
        }
        state.selectedClimaxIds.delete(c.id);
      } else {
        state.selectedClimaxIds.add(c.id);
      }
      renderClimaxBoard();
    };
    li.addEventListener("click", toggle);
    li.addEventListener("keydown", (e) => {
      if (e.key === " " || e.key === "Enter") {
        e.preventDefault();
        toggle();
      }
    });
    board.appendChild(li);
  });
}

function stashHookEdits() {
  if (!state.selectedHookId) return;
  state.hookEdits[state.selectedHookId] = {
    opening_hook: $("edit-opening-hook").value,
    escalation: $("edit-escalation").value,
    cliffhanger: $("edit-cliffhanger").value,
  };
}

function renderHooks() {
  const d = state.analysis;
  const tabs = $("hook-tabs");
  tabs.innerHTML = "";
  d.hook_plans.forEach((p, i) => {
    const b = document.createElement("button");
    b.type = "button";
    b.setAttribute("role", "tab");
    b.className = "hook-tab" + (p.id === state.selectedHookId ? " is-on" : "");
    b.innerHTML = `<div class="hook-tab-name">${i === 0 ? "推荐 · " : ""}${escapeHtml(p.name)}</div>
      <div class="hook-tab-angle">${escapeHtml(p.angle)}</div>`;
    b.addEventListener("click", () => {
      stashHookEdits();
      state.selectedHookId = p.id;
      renderHooks();
    });
    tabs.appendChild(b);
  });

  const cur = d.hook_plans.find((p) => p.id === state.selectedHookId) || d.hook_plans[0];
  if (!cur) return;
  const edit = state.hookEdits[cur.id] || {};
  $("hook-fit").textContent = cur.why_fit_crm;
  $("edit-opening-hook").value = edit.opening_hook ?? cur.opening_hook;
  $("edit-escalation").value = edit.escalation ?? cur.escalation;
  $("edit-cliffhanger").value = edit.cliffhanger ?? cur.cliffhanger;
}

function confirmedHookAndClimaxes() {
  const d = state.analysis;
  const base = d.hook_plans.find((p) => p.id === state.selectedHookId) || d.hook_plans[0];
  const hook = {
    ...base,
    opening_hook: $("edit-opening-hook").value.trim() || base.opening_hook,
    escalation: $("edit-escalation").value.trim() || base.escalation,
    cliffhanger: $("edit-cliffhanger").value.trim() || base.cliffhanger,
  };
  return { hook, climaxes: d.climaxes.filter((c) => state.selectedClimaxIds.has(c.id)) };
}

/* ---------- Stage 2 ---------- */
function setTrackDot(track, status) {
  const cls = { idle: "dot-idle", run: "dot-run", ok: "dot-ok", err: "dot-warn" }[status];
  $(`${track}-state-dot`).className = `dot ${cls}`;
}

function setPane(pane) {
  state.activePane = pane;
  document.querySelectorAll(".out-tab").forEach((t) => {
    const on = t.dataset.pane === pane;
    t.classList.toggle("is-on", on);
    t.setAttribute("aria-selected", String(on));
  });
  $("pane-comic").classList.toggle("is-on", pane === "comic");
  $("pane-copy").classList.toggle("is-on", pane === "copy");
}

function buildComicRequest(extra = {}) {
  const input = collectInput();
  const { hook, climaxes } = confirmedHookAndClimaxes();
  return {
    novel_text: input.novel_text,
    novel_title: state.analysis.inferred_title,
    genre: input.genre,
    target_audience: input.target_audience,
    crm_stage: state.analysis.crm_stage,
    visual_style: input.visual_style,
    panel_count: input.panel_count,
    content_format: input.content_format,
    characters: state.analysis.characters,
    selected_hook: hook,
    selected_climaxes: climaxes,
    llm_override: input.llm_override,
    ...extra,
  };
}

function buildCopyRequest(stageId) {
  const input = collectInput();
  const { hook, climaxes } = confirmedHookAndClimaxes();
  const channels =
    stageId === state.crmStage ? Array.from(state.selectedChannels) : stageSpec(stageId)?.default_channels || [];
  return {
    novel_text: input.novel_text,
    novel_title: state.analysis.inferred_title,
    genre: input.genre,
    target_audience: input.target_audience,
    crm_stage: stageId,
    channels,
    content_format: input.content_format,
    core_conflict: state.analysis.core_conflict,
    selected_hook: hook,
    selected_climaxes: climaxes,
    llm_override: input.llm_override,
  };
}

async function runComic() {
  state.comicBusy = true;
  setTrackDot("comic", "run");
  $("comic-empty").textContent = "正在生成角色设定与分镜脚本…";
  if (!state.comicResult) $("comic-empty").classList.remove("hidden");
  try {
    const res = await apiPost(state.isDemoMode ? "/api/demo/comic" : "/api/generate/comic", buildComicRequest());
    state.comicResult = res;
    state.expandedPanelPrompts.clear();
    renderComic();
    setTrackDot("comic", "ok");
  } catch (err) {
    setTrackDot("comic", "err");
    $("comic-empty").textContent = "漫画分镜生成失败，可在策划页重试。";
    showError("漫画分镜生成失败", err.message);
  } finally {
    state.comicBusy = false;
    refreshStepper();
  }
}

async function runCopy(stageId) {
  state.copyBusy = true;
  setTrackDot("copy", "run");
  $("copy-empty").textContent = "正在按 CRM 阶段撰写各渠道文案…";
  if (!state.copyResult) $("copy-empty").classList.remove("hidden");
  $("copy-content").classList.toggle("is-loading", true);
  try {
    const res = await apiPost(state.isDemoMode ? "/api/demo/copy" : "/api/generate/copy", buildCopyRequest(stageId));
    state.copyResult = res;
    state.activeCopyChannelId = res.channel_copies[0]?.channel_id || null;
    renderCopy();
    setTrackDot("copy", "ok");
  } catch (err) {
    setTrackDot("copy", "err");
    $("copy-empty").textContent = "文案生成失败，可在策划页重试。";
    showError("CRM 文案生成失败", err.message);
  } finally {
    state.copyBusy = false;
    $("copy-content").classList.toggle("is-loading", false);
    refreshStepper();
  }
}

async function runTracks(doComic, doCopy, copyStage = null) {
  if (!state.analysis) return;
  hideError();
  stashHookEdits();
  const btns = [$("btn-run-both"), $("btn-run-comic-only"), $("btn-run-copy-only")];
  btns.forEach((b) => (b.disabled = true));
  if (doComic) state.comicBusy = true;
  if (doCopy) state.copyBusy = true;
  setPane(doComic ? "comic" : "copy");
  goTo("output");

  const jobs = [];
  if (doComic) jobs.push(runComic());
  if (doCopy) jobs.push(runCopy(copyStage || state.analysis.crm_stage));
  await Promise.all(jobs);
  btns.forEach((b) => (b.disabled = false));
  if (state.comicResult || state.copyResult) showToast("生成完成");
}

async function rewritePanel(idx) {
  if (!state.comicResult) return;
  hideError();
  setBusy(`正在重写第 ${idx} 格`);
  try {
    const req = buildComicRequest({
      panel_count: state.comicResult.panels.length,
      single_panel_index: idx,
      existing_character_lock: state.comicResult.character_lock,
      existing_panels: state.comicResult.panels,
    });
    state.comicResult = await apiPost(state.isDemoMode ? "/api/demo/comic" : "/api/generate/comic", req);
    state.expandedPanelPrompts.add(idx);
    renderComic();
    showToast(`第 ${idx} 格已更新`);
  } catch (err) {
    showError("单格重写失败", err.message);
  } finally {
    setBusy(null);
  }
}

/* ---------- Comic render ---------- */
const COLOR_WORDS = [
  [/正红|大红|朱|红/, "#c8283c"],
  [/金|鎏金/, "#d4a32a"],
  [/橙|烛/, "#ef8a2f"],
  [/玄|黑|墨/, "#1b1c22"],
  [/雪|霜|白/, "#eef0f4"],
  [/炭|灰/, "#4c505b"],
  [/青/, "#2f8088"],
  [/蓝/, "#2f5fbf"],
  [/粉/, "#f2a5b8"],
  [/紫/, "#7a52c0"],
  [/绿/, "#2f8f5b"],
];

function paletteSwatches(text) {
  const parts = String(text || "").split(/[+＋、，,\/]/).map((s) => s.trim()).filter(Boolean);
  return parts
    .slice(0, 4)
    .map((p) => {
      const hit = COLOR_WORDS.find(([re]) => re.test(p));
      const color = hit ? hit[1] : `hsl(${[...p].reduce((a, ch) => a + ch.charCodeAt(0), 0) % 360} 45% 55%)`;
      return `<span title="${escapeHtml(p)}" style="background:${color}"></span>`;
    })
    .join("");
}

function renderComic() {
  const d = state.comicResult;
  if (!d) return;
  $("comic-empty").classList.add("hidden");
  $("comic-content").classList.remove("hidden");
  $("comic-title").textContent = `${d.comic_title} · ${d.panels.length} 格`;
  $("comic-arc").textContent = d.story_arc_summary;
  $("comic-consistency").textContent = d.consistency_strategy;

  $("lock-cards").innerHTML = d.character_lock
    .map(
      (l) => `<article class="lock-card">
        <div class="lock-top">
          <span class="avatar ${roleClass(l.role)}">${escapeHtml((l.character_name || "?").slice(0, 1))}</span>
          <div><div class="cast-name">${escapeHtml(l.character_name)}</div><div class="cast-role">${escapeHtml(l.role)} · ${escapeHtml(l.color_palette)}</div></div>
          <div class="swatches">${paletteSwatches(l.color_palette)}</div>
        </div>
        <dl class="lock-attr"><dt>五官</dt><dd>${escapeHtml(l.appearance)}</dd></dl>
        <dl class="lock-attr"><dt>服饰</dt><dd>${escapeHtml(l.outfit)}</dd></dl>
        <dl class="lock-attr"><dt>发饰</dt><dd>${escapeHtml(l.hairstyle_accessories)}</dd></dl>
        <div class="anchor">${escapeHtml(l.fixed_prompt_anchor)}</div>
      </article>`
    )
    .join("");

  const page = $("comic-page");
  page.innerHTML = "";
  d.panels.forEach((p) => {
    const ref =
      p.phase2_spec?.reference_panel_index == null ? "定妆参考格" : `参考第 ${p.phase2_spec.reference_panel_index} 格生图`;
    const open = state.expandedPanelPrompts.has(p.panel_index);
    const el = document.createElement("article");
    el.className = "frame";
    el.innerHTML = `
      <div class="frame-art">
        <span class="frame-no">${String(p.panel_index).padStart(2, "0")}</span>
        <span class="frame-shot">${escapeHtml(p.shot_type)}</span>
        <div class="frame-action">${escapeHtml(p.action_description)}</div>
        <span class="frame-ref">PHASE 2 · ${ref}</span>
      </div>
      <div class="frame-caption">${escapeHtml(p.dialogue_caption)}</div>
      <div class="frame-meta">
        <div class="frame-title-row">
          <span class="frame-title">${escapeHtml(p.title)}</span>
        </div>
        <div class="frame-tags"><span>${escapeHtml(p.hook_role)}</span><span class="emo">${escapeHtml(p.emotion)}</span></div>
        <details ${open ? "open" : ""}>
          <summary>生图 Prompt</summary>
          <div class="prompt-box">${escapeHtml(p.image_prompt)}</div>
          <div class="prompt-box neg">Negative: ${escapeHtml(p.negative_prompt)}</div>
          <div class="frame-actions">
            <button type="button" class="btn btn-ghost btn-sm js-copy">复制 Prompt</button>
            <button type="button" class="btn btn-ghost btn-sm js-rewrite">重写这一格</button>
          </div>
        </details>
      </div>`;
    el.querySelector("details").addEventListener("toggle", (e) => {
      e.target.open ? state.expandedPanelPrompts.add(p.panel_index) : state.expandedPanelPrompts.delete(p.panel_index);
    });
    el.querySelector(".js-copy").addEventListener("click", () => copyText(p.image_prompt, `第 ${p.panel_index} 格 Prompt`));
    el.querySelector(".js-rewrite").addEventListener("click", () => rewritePanel(p.panel_index));
    page.appendChild(el);
  });
}

/* ---------- Copy render ---------- */
function renderCopy() {
  const d = state.copyResult;
  if (!d) return;
  $("copy-empty").classList.add("hidden");
  $("copy-content").classList.remove("hidden");

  renderSeg(
    "copy-stage-seg",
    (state.metadata?.crm_stages || []).map((s) => s.stage_id),
    d.crm_stage,
    (sid) => {
      if (state.copyBusy || sid === d.crm_stage) return;
      selectStage(sid);
      runCopy(sid);
    },
    (sid) => stageSpec(sid)?.stage_label || sid
  );

  $("copy-rationale").textContent = d.strategy_rationale;
  $("copy-cta").innerHTML = (d.cta_framework || []).map((s) => `<li>${escapeHtml(s)}</li>`).join("");

  const nav = $("channel-nav");
  nav.innerHTML = "";
  d.channel_copies.forEach((c) => {
    const ok = c.compliance?.passed !== false;
    const b = document.createElement("button");
    b.type = "button";
    b.className = "ch-item" + (c.channel_id === state.activeCopyChannelId ? " is-on" : "");
    b.innerHTML = `${escapeHtml(c.channel_name)}<span class="dot ${ok ? "dot-ok" : "dot-warn"}" title="${ok ? "校验通过" : "有提醒"}"></span>`;
    b.addEventListener("click", () => {
      state.activeCopyChannelId = c.channel_id;
      renderCopy();
    });
    nav.appendChild(b);
  });

  const item = d.channel_copies.find((c) => c.channel_id === state.activeCopyChannelId) || d.channel_copies[0];
  renderDevice(item);
  renderCopyFields(item);
}

function nowClock() {
  const t = new Date();
  return `${String(t.getHours()).padStart(2, "0")}:${String(t.getMinutes()).padStart(2, "0")}`;
}

function renderDevice(item) {
  const dev = $("device");
  if (!item) {
    dev.innerHTML = "";
    return;
  }
  const t = escapeHtml(item.title);
  const b = escapeHtml(item.body);
  const tags = escapeHtml((item.hashtags || []).join(" "));
  const ex = item.extra_fields || {};
  const book = escapeHtml(state.analysis?.inferred_title || "");
  const excerpt = escapeHtml(($("novel-text").value || "").slice(0, 220));
  let html;

  switch (item.channel_id) {
    case "douyin":
      html = `<div class="screen scr-video">
        <div class="v-hook"><mark>前3秒</mark> ${escapeHtml(ex.opening_3s_hook || item.title)}</div>
        <div class="v-side"><i></i>12.4w<i></i>8392<i></i>分享</div>
        <div class="v-user">@小说推文局</div>
        <div class="v-text">${t}</div>
        <div class="v-tags">${tags}</div>
      </div>`;
      break;
    case "xiaohongshu":
      html = `<div class="screen scr-note">
        <div class="note-cover">${escapeHtml(ex.cover_line || item.title)}</div>
        <div class="note-card"><div class="note-title">${t}</div><div class="note-body">${b}</div><div class="note-tags">${tags}</div></div>
      </div>`;
      break;
    case "app_push":
      html = `<div class="screen scr-lock">
        <div class="lock-time">${nowClock()}</div>
        <div class="lock-date">${escapeHtml(ex.send_timing || "睡前阅读高峰")}</div>
        <div class="notif"><div class="notif-head"><i></i>小说 App<span>现在</span></div>
          <div class="notif-title">${t}</div><div class="notif-body">${b}</div></div>
      </div>`;
      break;
    case "sms_community":
      html = `<div class="screen scr-sms">
        <div class="sms-top"><i></i><small>小说平台服务号</small></div>
        <div class="sms-thread"><div class="sms-stamp">今天 ${nowClock()}</div>
          <div class="bubble title">${t}</div><div class="bubble">${b}</div></div>
      </div>`;
      break;
    case "in_app_modal":
      html = `<div class="screen scr-modal">
        <div class="read-text">${excerpt}</div>
        <div class="modal-shade"><div class="inapp">
          <span class="inapp-badge">追更提醒</span>
          <div class="inapp-title">${t}</div>
          <div class="inapp-body">${b}</div>
          <div class="inapp-btn">${escapeHtml(ex.button_text || item.cta)}</div>
          <div class="inapp-sub">${escapeHtml(ex.secondary_button || "稍后再说")}</div>
        </div></div>
      </div>`;
      break;
    case "chapter_end_guide":
      html = `<div class="screen scr-read">
        <div class="read-text">${excerpt}</div>
        <div class="read-end">本 章 完</div>
        <div class="read-card"><div class="read-card-title">${t}</div><div class="read-card-body">${b}</div>
          <div class="read-cta">${escapeHtml(ex.action_prompt || item.cta)}</div></div>
      </div>`;
      break;
    default:
      html = `<div class="screen scr-feed"><div class="feed-card">
        <div class="feed-head"><i></i><div><b>书单研究所</b><small>刚刚 · 来自 ${book ? `《${book}》推文` : "推文"}</small></div></div>
        <div class="feed-title">${t}</div><div class="feed-body">${b}</div><div class="feed-tags">${tags}</div>
      </div></div>`;
  }
  dev.innerHTML = html;
}

function renderCopyFields(item) {
  const box = $("copy-fields");
  if (!item) {
    box.innerHTML = "";
    return;
  }
  const comp = item.compliance || { passed: true, char_counts: {}, warnings: [] };
  const spec = channelSpec(item.channel_id);
  const counts = comp.char_counts || {};
  const countHtml = [
    counts.title_chars != null ? `标题 ${counts.title_chars}${spec?.title_max_chars ? `/${spec.title_max_chars}` : ""}` : "",
    counts.body_chars != null ? `正文 ${counts.body_chars}${spec?.body_max_chars ? `/${spec.body_max_chars}` : ""}` : "",
    counts.button_chars != null ? `按钮 ${counts.button_chars}/8` : "",
  ]
    .filter(Boolean)
    .map((s) => `<span>${s}</span>`)
    .join("");

  const verdict = comp.passed
    ? `<div class="verdict ok">${ICON_OK}<span>字数与广告用语校验通过</span><span class="verdict-counts">${countHtml}</span></div>`
    : `<div class="verdict warn">${ICON_WARN}<span>${escapeHtml(comp.warnings.join("；"))}</span><span class="verdict-counts">${countHtml}</span></div>`;

  const extras = Object.entries(item.extra_fields || {});
  box.innerHTML = `
    ${verdict}
    <div class="field-card">
      <div class="field-card-head"><span class="setting-label">标题</span><button type="button" class="copy-btn" data-copy="title">${ICON_COPY}复制</button></div>
      <div class="field-card-text title">${escapeHtml(item.title)}</div>
    </div>
    <div class="field-card">
      <div class="field-card-head"><span class="setting-label">正文</span><button type="button" class="copy-btn" data-copy="body">${ICON_COPY}复制</button></div>
      <div class="field-card-text">${escapeHtml(item.body)}</div>
      ${item.hashtags?.length ? `<div class="hashtags">${item.hashtags.map((h) => `<span>${escapeHtml(h)}</span>`).join("")}</div>` : ""}
    </div>
    <div class="field-card">
      <div class="field-card-head"><span class="setting-label">行动引导 CTA</span><button type="button" class="copy-btn" data-copy="all">${ICON_COPY}复制整条</button></div>
      <div class="field-card-text">${escapeHtml(item.cta)}</div>
    </div>
    ${extras.length ? `<div class="extras">${extras.map(([k, v]) => `<div class="extra"><b>${escapeHtml(EXTRA_LABELS[k] || k)}</b>${escapeHtml(v)}</div>`).join("")}</div>` : ""}`;

  const full = [item.title, "", item.body, "", `CTA：${item.cta}`, (item.hashtags || []).join(" ")].filter(Boolean).join("\n");
  box.querySelectorAll(".copy-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const k = btn.dataset.copy;
      if (k === "title") copyText(item.title, "标题");
      else if (k === "body") copyText(item.body, "正文");
      else copyText(full, `${item.channel_name}整条文案`);
    });
  });
}

/* ---------- Export ---------- */
function download(name, content, type) {
  const url = URL.createObjectURL(new Blob([content], { type }));
  const a = document.createElement("a");
  a.href = url;
  a.download = name;
  a.click();
  URL.revokeObjectURL(url);
}

function exportComic() {
  if (!state.comicResult) return;
  download(`phase2-storyboard-${Date.now()}.json`, JSON.stringify(state.comicResult, null, 2), "application/json");
  showToast("已导出 Phase 2 JSON");
}

function exportCopy() {
  const r = state.copyResult;
  if (!r) return;
  const lines = [`# CRM 文案 · ${r.stage_label}`, "", `- 模式：${r.mode}`, `- 模型：${r.model_used}`, `- 策略：${r.strategy_rationale}`, ""];
  r.channel_copies.forEach((c) => {
    lines.push(`## ${c.channel_name}`, `**标题**：${c.title}`, "", c.body, "", `**CTA**：${c.cta}`);
    if (c.hashtags?.length) lines.push(`**标签**：${c.hashtags.join(" ")}`);
    lines.push("");
  });
  download(`crm-copy-${r.crm_stage}-${Date.now()}.md`, lines.join("\n"), "text/markdown");
  showToast("已导出 Markdown");
}

/* ---------- Config modal ---------- */
function openConfig() {
  $("cfg-base-url").value = state.llmOverride?.base_url || state.health?.default_base_url || "";
  $("cfg-model").value = state.llmOverride?.model || state.health?.default_model || "";
  $("cfg-api-key").value = state.llmOverride?.api_key || "";
  $("cfg-test-result").classList.add("hidden");
  $("config-modal").classList.remove("hidden");
}

function closeConfig() {
  $("config-modal").classList.add("hidden");
}

function readConfig() {
  return {
    base_url: $("cfg-base-url").value.trim(),
    model: $("cfg-model").value.trim(),
    api_key: $("cfg-api-key").value.trim(),
  };
}

async function testConfig() {
  const box = $("cfg-test-result");
  const cfg = readConfig();
  box.className = "cfg-result pending";
  box.textContent = "正在测试连接…";
  try {
    const res = await apiPost("/api/config/test", {
      llm_override: { base_url: cfg.base_url || null, model: cfg.model || null, api_key: cfg.api_key || null },
    });
    box.className = "cfg-result ok";
    box.textContent = `连接成功，${res.model} 返回：${res.reply}`;
  } catch (err) {
    box.className = "cfg-result err";
    box.textContent = `连接失败：${err.message}`;
  }
}

/* ---------- Init ---------- */
async function init() {
  try {
    const [h, m] = await Promise.all([fetch("/api/health"), fetch("/api/metadata")]);
    state.health = await h.json();
    state.metadata = await m.json();
  } catch {
    showError("初始化失败", "无法连接后端服务，请确认 FastAPI 已启动。");
    return;
  }

  refreshLLMStatus();
  selectStage("acquisition");
  renderStyleSeg();
  renderPanelSeg();
  const first = state.metadata?.sample_novels?.[0];
  if (first) fillSample(first);
  else renderSampleTabs();
  refreshStepper();

  $("novel-text").addEventListener("input", () => {
    updateCharCount();
    if (state.activeSampleId) {
      state.activeSampleId = null;
      renderSampleTabs();
    }
  });
  $("txt-upload").addEventListener("change", (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      $("novel-text").value = String(reader.result || "");
      $("novel-title").value = file.name.replace(/\.txt$/i, "");
      state.activeSampleId = null;
      renderSampleTabs();
      updateCharCount();
      showToast(`已导入 ${file.name}`);
    };
    reader.readAsText(file, "utf-8");
    e.target.value = "";
  });

  document.querySelectorAll(".step").forEach((b) => b.addEventListener("click", () => goTo(b.dataset.view)));
  document.querySelectorAll("[data-goto]").forEach((b) => b.addEventListener("click", () => goTo(b.dataset.goto)));
  document.querySelectorAll(".out-tab").forEach((b) => b.addEventListener("click", () => setPane(b.dataset.pane)));

  $("btn-analyze-live").addEventListener("click", () => runAnalyze(false));
  $("btn-analyze-demo").addEventListener("click", () => runAnalyze(true));
  $("btn-run-both").addEventListener("click", () => runTracks(true, true));
  $("btn-run-comic-only").addEventListener("click", () => runTracks(true, false));
  $("btn-run-copy-only").addEventListener("click", () => runTracks(false, true));
  $("btn-regen-comic").addEventListener("click", () => {
    if (!state.comicBusy) runComic();
  });
  $("btn-regen-copy").addEventListener("click", () => {
    if (!state.copyBusy) runCopy(state.copyResult?.crm_stage || state.crmStage);
  });
  $("btn-export-comic").addEventListener("click", exportComic);
  $("btn-export-copy").addEventListener("click", exportCopy);

  $("open-config-btn").addEventListener("click", openConfig);
  $("close-config-btn").addEventListener("click", closeConfig);
  $("config-modal").addEventListener("click", (e) => {
    if (e.target.id === "config-modal") closeConfig();
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeConfig();
  });
  $("error-open-config").addEventListener("click", openConfig);
  $("error-use-demo").addEventListener("click", () => {
    hideError();
    goTo("source");
    runAnalyze(true);
  });
  $("error-close").addEventListener("click", hideError);
  document.querySelectorAll(".preset").forEach((b) =>
    b.addEventListener("click", () => {
      $("cfg-base-url").value = b.dataset.url;
      $("cfg-model").value = b.dataset.model;
    })
  );
  $("btn-test-cfg").addEventListener("click", testConfig);
  $("btn-save-cfg").addEventListener("click", () => {
    saveStoredConfig(readConfig());
    refreshLLMStatus();
    closeConfig();
    showToast("已保存到当前标签页");
  });
  $("btn-clear-cfg").addEventListener("click", () => {
    saveStoredConfig({ base_url: "", model: "", api_key: "" });
    refreshLLMStatus();
    closeConfig();
    showToast("已清空，改用服务端 .env");
  });
}

document.addEventListener("DOMContentLoaded", init);
