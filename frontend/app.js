const VISUAL_STYLES = ["Q版古风漫画", "日系黑白", "国潮插画", "现代都市漫"];

const state = {
  metadata: null,
  health: null,
  isDemoMode: false,
  crmStage: "acquisition",
  selectedChannels: new Set(),
  visualStyle: "Q版古风漫画",
  analysis: null,
  selectedClimaxIds: new Set(),
  selectedHookId: null,
  comicResult: null,
  copyResult: null,
  activeCopyChannelId: null,
  copyPreviewStage: "acquisition",
  expandedPanelPrompts: new Set(),
  llmOverride: loadStoredConfig(),
};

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
    // ignore storage errors
  }
}

function getEffectiveLLMOverride() {
  const { base_url, model, api_key } = state.llmOverride || {};
  if (!base_url && !model && !api_key) return null;
  return {
    base_url: base_url || null,
    model: model || null,
    api_key: api_key || null,
  };
}

function showToast(msg) {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.classList.remove("hidden");
  clearTimeout(showToast._timer);
  showToast._timer = setTimeout(() => el.classList.add("hidden"), 2600);
}

function showError(title, message) {
  document.getElementById("error-title").textContent = title;
  document.getElementById("error-message").textContent = message;
  document.getElementById("error-banner").classList.remove("hidden");
}

function hideError() {
  document.getElementById("error-banner").classList.add("hidden");
}

async function copyText(text, label = "内容") {
  try {
    await navigator.clipboard.writeText(text);
    showToast(`已复制${label}`);
  } catch {
    showToast("复制失败，请手动选中复制");
  }
}

function updateCharCounter() {
  const len = document.getElementById("novel-text").value.trim().length;
  document.getElementById("text-char-count").textContent = `${len} 字`;
}

function setWorkflowStatus(text, dotClass = "idle", activeNode = 1, doneUpTo = 0) {
  document.getElementById("workflow-status-text").textContent = text;
  const dot = document.querySelector("#workflow-status-pill .status-dot");
  dot.className = `status-dot ${dotClass}`;

  document.querySelectorAll("#workflow-nodes .wf-node").forEach((node) => {
    const num = Number(node.dataset.node);
    node.classList.remove("active", "done");
    if (num <= doneUpTo) node.classList.add("done");
    else if (num === activeNode) node.classList.add("active");
  });

  document.querySelectorAll("#pipeline-steps .p-step").forEach((step) => {
    const num = Number(step.dataset.step);
    step.classList.remove("active", "done");
    if (num <= doneUpTo - 1) step.classList.add("done");
    else if (num === Math.max(1, activeNode - 1)) step.classList.add("active");
  });
}

function updateModeBadge(mode, modelUsed) {
  const badge = document.getElementById("mode-badge");
  const meta = document.getElementById("pipeline-meta");
  if (mode === "mock_preview") {
    badge.textContent = "离线演示预览（未调用大模型）";
    badge.classList.remove("hidden");
    meta.textContent = "当前产出为内置演示数据，配置 API Key 后可切换实时生成";
  } else if (mode === "live") {
    badge.classList.add("hidden");
    meta.textContent = `实时模型生成 · ${modelUsed}`;
  }
}

function refreshLLMStatusPill() {
  const dot = document.getElementById("llm-dot");
  const txt = document.getElementById("llm-status-text");
  const hasSessionKey = Boolean(
    (state.llmOverride?.api_key || "").trim() ||
    (state.llmOverride?.base_url || "").includes("localhost") ||
    (state.llmOverride?.base_url || "").includes("127.0.0.1")
  );
  const configured = hasSessionKey || Boolean(state.health?.llm_configured);
  const modelName = (state.llmOverride?.model || "").trim() || state.health?.default_model || "未命名模型";

  if (configured) {
    dot.className = "status-dot ok";
    txt.textContent = `模型就绪: ${modelName}`;
  } else {
    dot.className = "status-dot warn";
    txt.textContent = "未配置 API Key · 点此设置";
  }
}

function renderSampleButtons() {
  const container = document.getElementById("sample-buttons");
  container.innerHTML = "";
  (state.metadata?.sample_novels || []).forEach((sample, index) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "chip sample-chip" + (index === 0 ? " active" : "");
    btn.textContent = sample.label;
    btn.addEventListener("click", () => {
      document.querySelectorAll(".sample-chip").forEach((c) => c.classList.remove("active"));
      btn.classList.add("active");
      fillSampleNovel(sample);
    });
    container.appendChild(btn);
  });
}

function fillSampleNovel(sample) {
  document.getElementById("novel-title").value = sample.title;
  document.getElementById("novel-text").value = sample.text;
  document.getElementById("genre-select").value = sample.genre;
  document.getElementById("audience-select").value = sample.target_audience;
  document.getElementById("format-select").value = sample.content_format;
  state.visualStyle = sample.visual_style;
  renderStyleChips();
  updateCharCounter();
}

function renderCRMStages() {
  const container = document.getElementById("crm-stage-cards");
  const switcher = document.getElementById("copy-stage-switcher");
  container.innerHTML = "";
  switcher.innerHTML = "";

  (state.metadata?.crm_stages || []).forEach((stage) => {
    const cardBtn = document.createElement("button");
    cardBtn.type = "button";
    cardBtn.className = "stage-card-btn" + (state.crmStage === stage.stage_id ? " active" : "");
    cardBtn.innerHTML = `<div class="st-name">${stage.stage_label}</div><div class="st-sub">${stage.default_channels.length} 个核心渠道</div>`;
    cardBtn.addEventListener("click", () => selectCRMStage(stage.stage_id));
    container.appendChild(cardBtn);

    const swChip = document.createElement("button");
    swChip.type = "button";
    swChip.className = "chip" + (state.copyPreviewStage === stage.stage_id ? " active" : "");
    swChip.textContent = stage.stage_label;
    swChip.addEventListener("click", () => {
      state.copyPreviewStage = stage.stage_id;
      document.querySelectorAll("#copy-stage-switcher .chip").forEach((c) => c.classList.remove("active"));
      swChip.classList.add("active");
    });
    switcher.appendChild(swChip);
  });
}

function selectCRMStage(stageId, resetChannels = true) {
  state.crmStage = stageId;
  state.copyPreviewStage = stageId;
  if (resetChannels) {
    const spec = (state.metadata?.crm_stages || []).find((s) => s.stage_id === stageId);
    state.selectedChannels = new Set(spec ? spec.default_channels : []);
  }
  renderCRMStages();
  renderChannelChips();
}

function renderChannelChips() {
  const container = document.getElementById("channel-chips");
  container.innerHTML = "";
  const allChannels = state.metadata?.channels || [];
  const stageChannels = allChannels.filter((c) => c.stage === state.crmStage);

  stageChannels.forEach((ch) => {
    const chip = document.createElement("button");
    chip.type = "button";
    chip.className = "chip" + (state.selectedChannels.has(ch.channel_id) ? " active" : "");
    chip.textContent = ch.channel_name;
    chip.title = ch.description;
    chip.addEventListener("click", () => {
      if (state.selectedChannels.has(ch.channel_id)) {
        if (state.selectedChannels.size === 1) {
          showToast("每个阶段至少保留 1 个投放渠道");
          return;
        }
        state.selectedChannels.delete(ch.channel_id);
      } else {
        state.selectedChannels.add(ch.channel_id);
      }
      renderChannelChips();
    });
    container.appendChild(chip);
  });
}

function renderStyleChips() {
  const container = document.getElementById("style-chips");
  container.innerHTML = "";
  VISUAL_STYLES.forEach((style) => {
    const chip = document.createElement("button");
    chip.type = "button";
    chip.className = "chip" + (state.visualStyle === style ? " active" : "");
    chip.textContent = style;
    chip.addEventListener("click", () => {
      state.visualStyle = style;
      renderStyleChips();
    });
    container.appendChild(chip);
  });
}

function collectInputPayload() {
  return {
    novel_text: document.getElementById("novel-text").value.trim(),
    novel_title: document.getElementById("novel-title").value.trim() || null,
    genre: document.getElementById("genre-select").value,
    target_audience: document.getElementById("audience-select").value,
    crm_stage: state.crmStage,
    visual_style: state.visualStyle,
    panel_count: Number(document.getElementById("panel-count-select").value),
    content_format: document.getElementById("format-select").value,
    llm_override: getEffectiveLLMOverride(),
  };
}

async function apiPost(url, body) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const msg = data.detail || `请求失败（HTTP ${res.status}）`;
    throw new Error(msg);
  }
  return data;
}

async function runStage1(useDemo) {
  hideError();
  const payload = collectInputPayload();
  if (payload.novel_text.length < 50) {
    showError("输入字数不足", "请至少粘贴 50 字的小说样章后再解析，或点击上方预设样章按钮一键填充。");
    return;
  }

  state.isDemoMode = useDemo;
  const btnLive = document.getElementById("btn-analyze-live");
  const btnDemo = document.getElementById("btn-analyze-demo");
  btnLive.disabled = true;
  btnDemo.disabled = true;
  btnLive.textContent = useDemo ? "载入演示解析中..." : "正在解析小说与爽点...";
  setWorkflowStatus("第一步解析中", "running", 2, 1);

  try {
    const endpoint = useDemo ? "/api/demo/analyze" : "/api/analyze";
    const data = await apiPost(endpoint, payload);
    state.analysis = data;
    state.comicResult = null;
    state.copyResult = null;
    document.getElementById("comic-card").classList.add("hidden");
    document.getElementById("copy-card").classList.add("hidden");
    document.getElementById("empty-state-card").classList.add("hidden");

    const recommended = data.climaxes.filter((c) => c.recommended_for_stage).map((c) => c.id);
    state.selectedClimaxIds = new Set(recommended.length ? recommended : [data.climaxes[0].id]);
    state.selectedHookId = data.hook_plans[0]?.id || null;

    renderStage1Result();
    updateModeBadge(data.mode, data.model_used);
    setWorkflowStatus("等待人工确认钩子", "running", 4, 3);
    document.getElementById("stage1-card").scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (err) {
    showError("第一步解析失败", err.message);
    setWorkflowStatus("解析出错", "warn", 2, 1);
  } finally {
    btnLive.disabled = false;
    btnDemo.disabled = false;
    btnLive.textContent = "第一步：解析小说并策划爽点钩子";
  }
}

function renderStage1Result() {
  const data = state.analysis;
  if (!data) return;

  document.getElementById("stage1-card").classList.remove("hidden");
  document.getElementById("stage1-title").textContent = `《${data.inferred_title}》· 爽点与钩子确认台`;
  document.getElementById("stage1-model-tag").textContent =
    data.mode === "mock_preview" ? "离线演示数据" : `模型: ${data.model_used}`;
  document.getElementById("stage1-summary").textContent = data.chapter_summary;
  document.getElementById("stage1-conflict").textContent = data.core_conflict;

  const stageSpec = (state.metadata?.crm_stages || []).find((s) => s.stage_id === data.crm_stage);
  document.getElementById("hook-crm-badge").textContent = stageSpec
    ? `当前阶段：${stageSpec.stage_label}`
    : data.crm_stage;

  // Characters
  const charGrid = document.getElementById("characters-grid");
  charGrid.innerHTML = "";
  data.characters.forEach((ch) => {
    const div = document.createElement("div");
    div.className = "char-card";
    div.innerHTML = `
      <div class="char-head">
        <span class="char-name">${escapeHtml(ch.name)}</span>
        <span class="role-pill">${escapeHtml(ch.role)}</span>
      </div>
      <div class="char-detail"><strong>特质：</strong>${escapeHtml(ch.traits)}</div>
      <div class="char-detail"><strong>关系：</strong>${escapeHtml(ch.relationship)}</div>
    `;
    charGrid.appendChild(div);
  });

  // Climaxes
  const climaxList = document.getElementById("climaxes-list");
  climaxList.innerHTML = "";
  data.climaxes.forEach((climax) => {
    const selected = state.selectedClimaxIds.has(climax.id);
    const item = document.createElement("div");
    item.className = "climax-item" + (selected ? " selected" : "");
    item.innerHTML = `
      <input type="checkbox" ${selected ? "checked" : ""} aria-label="选择爽点 ${escapeHtml(climax.title)}" />
      <div class="climax-score">${climax.score} 分</div>
      <div>
        <div class="climax-title-row">
          <span class="climax-title">${escapeHtml(climax.title)}</span>
          <span class="pill-tag">${escapeHtml(climax.category)}</span>
          ${climax.recommended_for_stage ? '<span class="pill-tag hot">契合本阶段</span>' : ""}
        </div>
        <div class="climax-quote">“${escapeHtml(climax.source_quote)}”</div>
        <div class="climax-reason">${escapeHtml(climax.reason)}</div>
      </div>
    `;
    item.addEventListener("click", (e) => {
      if (e.target.tagName !== "INPUT") {
        const box = item.querySelector("input");
        box.checked = !box.checked;
      }
      if (state.selectedClimaxIds.has(climax.id)) {
        if (state.selectedClimaxIds.size === 1) {
          item.querySelector("input").checked = true;
          showToast("请至少保留 1 个爽点");
          return;
        }
        state.selectedClimaxIds.delete(climax.id);
      } else {
        state.selectedClimaxIds.add(climax.id);
      }
      item.classList.toggle("selected", state.selectedClimaxIds.has(climax.id));
    });
    climaxList.appendChild(item);
  });

  // Hook Plans
  renderHookPlans();
}

function renderHookPlans() {
  const data = state.analysis;
  if (!data) return;
  const grid = document.getElementById("hook-plans-list");
  grid.innerHTML = "";

  data.hook_plans.forEach((plan) => {
    const active = plan.id === state.selectedHookId;
    const card = document.createElement("div");
    card.className = "hook-plan-card" + (active ? " active" : "");
    card.innerHTML = `
      <div class="hook-plan-title">${escapeHtml(plan.name)}</div>
      <div class="hook-plan-angle">${escapeHtml(plan.angle)}</div>
      <div class="hook-plan-fit">${escapeHtml(plan.why_fit_crm)}</div>
    `;
    card.addEventListener("click", () => {
      state.selectedHookId = plan.id;
      renderHookPlans();
    });
    grid.appendChild(card);
  });

  const currentHook = data.hook_plans.find((p) => p.id === state.selectedHookId) || data.hook_plans[0];
  if (currentHook) {
    document.getElementById("edit-opening-hook").value = currentHook.opening_hook;
    document.getElementById("edit-escalation").value = currentHook.escalation;
    document.getElementById("edit-cliffhanger").value = currentHook.cliffhanger;
  }
}

function getConfirmedHookAndClimaxes() {
  const data = state.analysis;
  const baseHook = data.hook_plans.find((p) => p.id === state.selectedHookId) || data.hook_plans[0];
  const editedHook = {
    ...baseHook,
    opening_hook: document.getElementById("edit-opening-hook").value.trim() || baseHook.opening_hook,
    escalation: document.getElementById("edit-escalation").value.trim() || baseHook.escalation,
    cliffhanger: document.getElementById("edit-cliffhanger").value.trim() || baseHook.cliffhanger,
  };
  const selectedClimaxes = data.climaxes.filter((c) => state.selectedClimaxIds.has(c.id));
  return { editedHook, selectedClimaxes };
}

async function runStage2Tracks(runComic = true, runCopy = true, overrideCopyStage = null) {
  if (!state.analysis) return;
  hideError();

  const { editedHook, selectedClimaxes } = getConfirmedHookAndClimaxes();
  const baseInput = collectInputPayload();
  const targetCopyStage = overrideCopyStage || state.crmStage;
  const copyChannels =
    targetCopyStage === state.crmStage
      ? Array.from(state.selectedChannels)
      : (state.metadata?.crm_stages || []).find((s) => s.stage_id === targetCopyStage)?.default_channels || [];

  const bothBtn = document.getElementById("btn-run-both");
  const comicBtn = document.getElementById("btn-run-comic-only");
  const copyBtn = document.getElementById("btn-run-copy-only");
  [bothBtn, comicBtn, copyBtn].forEach((b) => (b.disabled = true));
  setWorkflowStatus("双轨生成中...", "running", runComic ? 5 : 6, 4);

  const tasks = [];
  if (runComic) {
    const comicReq = {
      novel_text: baseInput.novel_text,
      novel_title: state.analysis.inferred_title,
      genre: baseInput.genre,
      target_audience: baseInput.target_audience,
      crm_stage: state.crmStage,
      visual_style: baseInput.visual_style,
      panel_count: baseInput.panel_count,
      content_format: baseInput.content_format,
      characters: state.analysis.characters,
      selected_hook: editedHook,
      selected_climaxes: selectedClimaxes,
      llm_override: baseInput.llm_override,
    };
    const ep = state.isDemoMode ? "/api/demo/comic" : "/api/generate/comic";
    tasks.push(
      apiPost(ep, comicReq).then((res) => {
        state.comicResult = res;
        state.expandedPanelPrompts.clear();
        renderComicTrack();
      })
    );
  }

  if (runCopy) {
    const copyReq = {
      novel_text: baseInput.novel_text,
      novel_title: state.analysis.inferred_title,
      genre: baseInput.genre,
      target_audience: baseInput.target_audience,
      crm_stage: targetCopyStage,
      channels: copyChannels,
      content_format: baseInput.content_format,
      core_conflict: state.analysis.core_conflict,
      selected_hook: editedHook,
      selected_climaxes: selectedClimaxes,
      llm_override: baseInput.llm_override,
    };
    const ep = state.isDemoMode ? "/api/demo/copy" : "/api/generate/copy";
    tasks.push(
      apiPost(ep, copyReq).then((res) => {
        state.copyResult = res;
        state.copyPreviewStage = res.crm_stage;
        state.activeCopyChannelId = res.channel_copies[0]?.channel_id || null;
        renderCRMStages();
        renderCopyTrack();
      })
    );
  }

  try {
    await Promise.all(tasks);
    const hasComic = Boolean(state.comicResult);
    const hasCopy = Boolean(state.copyResult);
    if (hasComic && hasCopy) {
      setWorkflowStatus("双轨产出已完成", "ok", 7, 7);
    } else if (hasComic) {
      setWorkflowStatus("漫画分镜已生成（可继续生成文案）", "ok", 6, 5);
    } else {
      setWorkflowStatus("CRM 文案已生成（可继续生成漫画）", "ok", 5, 4);
    }
    showToast("生成完成");
  } catch (err) {
    showError("第二阶段生成失败", err.message);
    setWorkflowStatus("生成出错", "warn", 5, 3);
  } finally {
    [bothBtn, comicBtn, copyBtn].forEach((b) => (b.disabled = false));
  }
}

async function rewriteSinglePanel(panelIndex) {
  if (!state.analysis || !state.comicResult) return;
  hideError();
  const { editedHook, selectedClimaxes } = getConfirmedHookAndClimaxes();
  const baseInput = collectInputPayload();
  const payload = {
    novel_text: baseInput.novel_text,
    novel_title: state.analysis.inferred_title,
    genre: baseInput.genre,
    target_audience: baseInput.target_audience,
    crm_stage: state.crmStage,
    visual_style: baseInput.visual_style,
    panel_count: state.comicResult.panels.length,
    content_format: baseInput.content_format,
    characters: state.analysis.characters,
    selected_hook: editedHook,
    selected_climaxes: selectedClimaxes,
    single_panel_index: panelIndex,
    existing_character_lock: state.comicResult.character_lock,
    existing_panels: state.comicResult.panels,
    llm_override: baseInput.llm_override,
  };
  const ep = state.isDemoMode ? "/api/demo/comic" : "/api/generate/comic";
  showToast(`正在重写第 ${panelIndex} 格分镜...`);
  try {
    const res = await apiPost(ep, payload);
    state.comicResult = res;
    state.expandedPanelPrompts.add(panelIndex);
    renderComicTrack();
    showToast(`第 ${panelIndex} 格分镜已更新`);
  } catch (err) {
    showError("单格重写失败", err.message);
  }
}

function renderComicTrack() {
  const data = state.comicResult;
  if (!data) return;

  document.getElementById("comic-card").classList.remove("hidden");
  document.getElementById("comic-title").textContent = `${data.comic_title} · ${data.panels.length} 格漫画脚本`;
  document.getElementById("comic-arc-summary").textContent = data.story_arc_summary;
  document.getElementById("comic-consistency-strategy").textContent = data.consistency_strategy;

  // Character Locks
  const lockGrid = document.getElementById("character-lock-grid");
  lockGrid.innerHTML = "";
  data.character_lock.forEach((lock) => {
    const card = document.createElement("div");
    card.className = "lock-card";
    card.innerHTML = `
      <div class="char-head">
        <span class="char-name">${escapeHtml(lock.character_name)}</span>
        <span class="role-pill">${escapeHtml(lock.role)} · ${escapeHtml(lock.color_palette)}</span>
      </div>
      <div class="lock-row"><strong>五官神态：</strong>${escapeHtml(lock.appearance)}</div>
      <div class="lock-row"><strong>服饰锁定：</strong>${escapeHtml(lock.outfit)}</div>
      <div class="lock-row"><strong>发饰发型：</strong>${escapeHtml(lock.hairstyle_accessories)}</div>
      <div class="anchor-box">${escapeHtml(lock.fixed_prompt_anchor)}</div>
    `;
    lockGrid.appendChild(card);
  });

  // Storyboard Panels
  const panelsGrid = document.getElementById("panels-grid");
  panelsGrid.innerHTML = "";
  data.panels.forEach((panel) => {
    const refLabel =
      panel.phase2_spec?.reference_panel_index == null
        ? "第 1 格 · 首格定妆参考位"
        : `引用格 0${panel.phase2_spec.reference_panel_index} 一致性生图`;

    const card = document.createElement("div");
    card.className = "panel-card";
    card.innerHTML = `
      <div class="panel-slot-visual">
        <div class="panel-slot-top">
          <span class="panel-num">格 0${panel.panel_index}</span>
          <span class="phase2-ref-badge">${refLabel}</span>
        </div>
        <div class="panel-wireframe-hint">
          Phase 2 生图与拼版渲染槽位（已预留无文字约束 Prompt 与字幕层）
        </div>
      </div>
      <div class="panel-body">
        <div class="panel-title-row">
          <div class="panel-title">${escapeHtml(panel.title)}</div>
          <span class="pill-tag">${escapeHtml(panel.hook_role)}</span>
        </div>
        <div class="panel-meta-row">
          <span class="pill-tag">${escapeHtml(panel.shot_type)}</span>
          <span class="pill-tag">${escapeHtml(panel.emotion)}</span>
        </div>
        <p class="panel-action">${escapeHtml(panel.action_description)}</p>
        <div class="caption-preview">
          <span>Phase 2 程序叠字台词</span>
          ${escapeHtml(panel.dialogue_caption)}
        </div>
        <details class="prompt-details" ${state.expandedPanelPrompts.has(panel.panel_index) ? "open" : ""}>
          <summary>查看生图 Prompt 与 Negative Prompt</summary>
          <pre class="prompt-pre">${escapeHtml(panel.image_prompt)}</pre>
          <div class="sub-label">Negative Prompt</div>
          <pre class="prompt-pre">${escapeHtml(panel.negative_prompt)}</pre>
          <div class="panel-footer-actions">
            <button type="button" class="mini-btn copy-prompt-btn">复制生图 Prompt</button>
            <button type="button" class="mini-btn rewrite-panel-btn">单格重写脚本</button>
          </div>
        </details>
      </div>
    `;
    card.querySelector(".prompt-details").addEventListener("toggle", (e) => {
      if (e.target.open) state.expandedPanelPrompts.add(panel.panel_index);
      else state.expandedPanelPrompts.delete(panel.panel_index);
    });
    card.querySelector(".copy-prompt-btn").addEventListener("click", () => {
      copyText(panel.image_prompt, `第 ${panel.panel_index} 格 Prompt`);
    });
    card.querySelector(".rewrite-panel-btn").addEventListener("click", () => {
      rewriteSinglePanel(panel.panel_index);
    });
    panelsGrid.appendChild(card);
  });
}

function renderCopyTrack() {
  const data = state.copyResult;
  if (!data) return;

  document.getElementById("copy-card").classList.remove("hidden");
  document.getElementById("copy-strategy-rationale").textContent = data.strategy_rationale;

  const ctaWrap = document.getElementById("copy-cta-framework");
  ctaWrap.innerHTML = "";
  (data.cta_framework || []).forEach((step, idx) => {
    const span = document.createElement("span");
    span.className = "cta-step-pill";
    span.textContent = `${idx + 1}. ${step}`;
    ctaWrap.appendChild(span);
  });

  const tabs = document.getElementById("copy-channel-tabs");
  tabs.innerHTML = "";
  data.channel_copies.forEach((item) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "channel-tab" + (item.channel_id === state.activeCopyChannelId ? " active" : "");
    btn.textContent = item.channel_name;
    btn.addEventListener("click", () => {
      state.activeCopyChannelId = item.channel_id;
      renderCopyTrack();
    });
    tabs.appendChild(btn);
  });

  const activeItem =
    data.channel_copies.find((c) => c.channel_id === state.activeCopyChannelId) || data.channel_copies[0];
  renderActiveCopyPanel(activeItem);
}

function renderActiveCopyPanel(item) {
  const panel = document.getElementById("copy-channel-panel");
  if (!item) {
    panel.innerHTML = "";
    return;
  }

  const comp = item.compliance || { passed: true, char_counts: {}, warnings: [] };
  const countsText = Object.entries(comp.char_counts || {})
    .map(([k, v]) => `${k}: ${v}`)
    .join(" · ");

  const complianceHtml = comp.passed
    ? `<div class="compliance-bar pass"><strong>字数与广告合规检查通过</strong><span class="mono-meta">${escapeHtml(countsText)}</span></div>`
    : `<div class="compliance-bar warn"><strong>合规/字数提醒：${escapeHtml(comp.warnings.join("；"))}</strong><span class="mono-meta">${escapeHtml(countsText)}</span></div>`;

  const extraEntries = Object.entries(item.extra_fields || {});
  const extraHtml = extraEntries.length
    ? `<div class="extra-grid">${extraEntries
        .map(
          ([k, v]) =>
            `<div class="extra-box"><div class="sub-label">${escapeHtml(k)}</div><div>${escapeHtml(v)}</div></div>`
        )
        .join("")}</div>`
    : "";

  const hashtagsStr = (item.hashtags || []).join(" ");

  panel.innerHTML = `
    ${complianceHtml}
    <div class="copy-field-box">
      <div class="copy-field-head">
        <span class="sub-label">标题 / 推送主题</span>
        <button type="button" class="mini-btn" id="copy-title-btn">复制标题</button>
      </div>
      <div class="copy-field-text"><strong>${escapeHtml(item.title)}</strong></div>
    </div>
    <div class="copy-field-box">
      <div class="copy-field-head">
        <span class="sub-label">正文 / 口播 / 触达内容</span>
        <button type="button" class="mini-btn" id="copy-body-btn">复制正文</button>
      </div>
      <div class="copy-field-text">${escapeHtml(item.body)}</div>
    </div>
    <div class="copy-field-box">
      <div class="copy-field-head">
        <span class="sub-label">CTA 行动引导与标签</span>
        <button type="button" class="mini-btn" id="copy-all-btn">复制整条渠道文案</button>
      </div>
      <div class="copy-field-text">${escapeHtml(item.cta)}${hashtagsStr ? `\n${escapeHtml(hashtagsStr)}` : ""}</div>
      ${extraHtml}
    </div>
  `;

  panel.querySelector("#copy-title-btn").addEventListener("click", () => copyText(item.title, "标题"));
  panel.querySelector("#copy-body-btn").addEventListener("click", () => copyText(item.body, "正文"));
  panel.querySelector("#copy-all-btn").addEventListener("click", () => {
    const full = [item.title, "", item.body, "", `CTA：${item.cta}`, hashtagsStr].filter(Boolean).join("\n");
    copyText(full, `${item.channel_name}完整文案`);
  });
}

function downloadFile(filename, content, mimeType) {
  const blob = new Blob([content], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

function exportComicJson() {
  if (!state.comicResult) return;
  downloadFile(
    `phase2-storyboard-${Date.now()}.json`,
    JSON.stringify(state.comicResult, null, 2),
    "application/json"
  );
  showToast("已导出 Phase 2 分镜 JSON");
}

function exportCopyMarkdown() {
  if (!state.copyResult) return;
  const r = state.copyResult;
  const lines = [
    `# CRM 阶段文案导出（${r.stage_label}）`,
    "",
    `- 模式：${r.mode}`,
    `- 模型：${r.model_used}`,
    `- 策略依据：${r.strategy_rationale}`,
    "",
  ];
  r.channel_copies.forEach((ch) => {
    lines.push(`## ${ch.channel_name}`);
    lines.push(`**标题**：${ch.title}`);
    lines.push("");
    lines.push(ch.body);
    lines.push("");
    lines.push(`**CTA**：${ch.cta}`);
    if (ch.hashtags?.length) lines.push(`**标签**：${ch.hashtags.join(" ")}`);
    lines.push("");
  });
  downloadFile(`crm-copy-${r.crm_stage}-${Date.now()}.md`, lines.join("\n"), "text/markdown");
  showToast("已导出文案 Markdown");
}

function openConfigModal() {
  const modal = document.getElementById("config-modal");
  document.getElementById("cfg-base-url").value =
    state.llmOverride?.base_url || state.health?.default_base_url || "";
  document.getElementById("cfg-model").value =
    state.llmOverride?.model || state.health?.default_model || "";
  document.getElementById("cfg-api-key").value = state.llmOverride?.api_key || "";
  document.getElementById("cfg-test-result").classList.add("hidden");
  modal.classList.remove("hidden");
}

function closeConfigModal() {
  document.getElementById("config-modal").classList.add("hidden");
}

function readConfigModalValues() {
  return {
    base_url: document.getElementById("cfg-base-url").value.trim(),
    model: document.getElementById("cfg-model").value.trim(),
    api_key: document.getElementById("cfg-api-key").value.trim(),
  };
}

async function testConfigConnection() {
  const feedback = document.getElementById("cfg-test-result");
  const cfg = readConfigModalValues();
  feedback.className = "cfg-feedback";
  feedback.textContent = "正在发起最小连通性测试...";
  feedback.classList.remove("hidden");

  try {
    const res = await apiPost("/api/config/test", {
      llm_override: {
        base_url: cfg.base_url || null,
        model: cfg.model || null,
        api_key: cfg.api_key || null,
      },
    });
    feedback.className = "cfg-feedback ok";
    feedback.textContent = `连接成功！模型 ${res.model} 返回：${res.reply}`;
  } catch (err) {
    feedback.className = "cfg-feedback err";
    feedback.textContent = `连接失败：${err.message}`;
  }
}

function escapeHtml(str) {
  return String(str ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

async function initApp() {
  try {
    const [healthRes, metaRes] = await Promise.all([fetch("/api/health"), fetch("/api/metadata")]);
    state.health = await healthRes.json();
    state.metadata = await metaRes.json();
  } catch (err) {
    showError("初始化失败", "无法加载后端元数据，请确认 FastAPI 服务正在运行。");
    return;
  }

  refreshLLMStatusPill();
  renderSampleButtons();
  selectCRMStage("acquisition", true);
  renderStyleChips();

  if (state.metadata?.sample_novels?.length) {
    fillSampleNovel(state.metadata.sample_novels[0]);
  }

  // Wire events
  document.getElementById("novel-text").addEventListener("input", updateCharCounter);
  document.getElementById("txt-upload").addEventListener("change", (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      document.getElementById("novel-text").value = String(reader.result || "");
      if (!document.getElementById("novel-title").value.trim()) {
        document.getElementById("novel-title").value = file.name.replace(/\.txt$/i, "");
      }
      updateCharCounter();
      showToast(`已导入文件 ${file.name}`);
    };
    reader.readAsText(file, "utf-8");
  });

  document.getElementById("btn-analyze-live").addEventListener("click", () => runStage1(false));
  document.getElementById("btn-analyze-demo").addEventListener("click", () => runStage1(true));
  document.getElementById("btn-run-both").addEventListener("click", () => runStage2Tracks(true, true));
  document.getElementById("btn-run-comic-only").addEventListener("click", () => runStage2Tracks(true, false));
  document.getElementById("btn-run-copy-only").addEventListener("click", () => runStage2Tracks(false, true));
  document.getElementById("btn-regen-comic").addEventListener("click", () => runStage2Tracks(true, false));
  document.getElementById("btn-regen-copy").addEventListener("click", () =>
    runStage2Tracks(false, true, state.copyResult?.crm_stage || state.crmStage)
  );
  document.getElementById("btn-switch-stage-regen").addEventListener("click", () => {
    selectCRMStage(state.copyPreviewStage, true);
    runStage2Tracks(false, true, state.copyPreviewStage);
  });

  document.getElementById("btn-export-comic").addEventListener("click", exportComicJson);
  document.getElementById("btn-export-copy").addEventListener("click", exportCopyMarkdown);

  document.getElementById("open-config-btn").addEventListener("click", openConfigModal);
  document.getElementById("close-config-btn").addEventListener("click", closeConfigModal);
  document.getElementById("error-open-config").addEventListener("click", openConfigModal);
  document.getElementById("error-use-demo").addEventListener("click", () => {
    hideError();
    runStage1(true);
  });
  document.getElementById("error-close").addEventListener("click", hideError);

  document.querySelectorAll(".preset-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.getElementById("cfg-base-url").value = btn.dataset.url;
      document.getElementById("cfg-model").value = btn.dataset.model;
    });
  });

  document.getElementById("btn-test-cfg").addEventListener("click", testConfigConnection);
  document.getElementById("btn-save-cfg").addEventListener("click", () => {
    saveStoredConfig(readConfigModalValues());
    refreshLLMStatusPill();
    closeConfigModal();
    showToast("模型配置已保存到当前浏览器会话");
  });
  document.getElementById("btn-clear-cfg").addEventListener("click", () => {
    saveStoredConfig({ base_url: "", model: "", api_key: "" });
    refreshLLMStatusPill();
    closeConfigModal();
    showToast("已清空会话配置，回退使用服务端 .env");
  });
}

document.addEventListener("DOMContentLoaded", initApp);
