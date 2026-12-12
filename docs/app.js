/* 阅策 CRM · front-end controller */

const DEFAULT_VISUAL_STYLES = ["自动匹配", "全彩条漫", "日系黑白", "Q版轻漫", "厚涂插画"];
const PANEL_OPTIONS = [3, 4, 5];
const NO_OFFER_VALUES = new Set(["", "none", "无福利", "纯剧情无福利", "无"]);
const DEFAULT_FORBIDDEN_WORDS = ["全网第一", "史上最强", "100%必看", "稳赚不赔", "绝对唯一", "国家级", "永久免费"];
const DEFAULT_UNAUTHORIZED_OFFERS = ["限免", "限时免费", "书币", "赠币", "半价", "折扣", "领券", "优惠券", "免费解锁", "免单", "立减"];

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
  bgm_style: "BGM / 音效",
  pinned_comment: "置顶评论导流",
  search_keyword: "搜索关键词",
  opening_3s_hook: "开场抓手",
  cover_line: "封面大字",
  slide_plan: "滑动图集规划",
  interaction_question: "评论区互动问题",
  topic_tag: "话题标签",
  digest: "公众号摘要",
  read_more_cta: "阅读原文引导",
  highlight_quote: "金句摘录",
  deep_link_tip: "落地页跳转",
  send_timing: "建议发送时段",
  sms_signature: "短信签名",
  benefit_hook: "回流福利",
  compliance_suffix: "合规后缀",
  attach_panel_tip: "配图使用建议",
  group_prompt: "群内接龙提问",
  miniapp_desc: "小程序卡说明",
  button_text: "主按钮",
  secondary_button: "次按钮",
  next_chapter_preview: "下章预告",
  action_prompt: "行动按钮",
};

const VIDEO_TIME_RANGES = {
  3: ["0-8秒", "8-20秒", "20-30秒"],
  4: ["0-8秒", "8-20秒", "20-34秒", "34-45秒"],
  5: ["0-8秒", "8-18秒", "18-32秒", "32-48秒", "48-60秒"],
};

const state = {
  metadata: null,
  health: null,
  isStaticMode: false,
  isDemoMode: false,
  view: "source",
  crmStage: "acquisition",
  crmSubScenario: null,
  selectedChannels: new Set(),
  visualStyle: "自动匹配",
  panelCount: 4,
  activeSampleId: null,
  analysis: null,
  selectedClimaxIds: new Set(),
  selectedHookId: null,
  hookEdits: {},
  comicResult: null,
  copyResult: null,
  copyCache: {},
  comicBusy: false,
  copyBusy: false,
  imageBusy: false,
  imageBatchId: null,
  stitchedImageUrl: null,
  imageRenderMeta: null,
  renderingPanels: new Set(),
  waitingPanels: new Set(),
  renderProgressText: "",
  planPane: "strategy",
  activeCopyChannelId: null,
  activeVideoSegIndex: 0,
  activeXhsSlideIndex: 0,
  channelPanelOverrides: {},
  expandedPanelPrompts: new Set(),
  activeCfgTab: "llm",
  llmOverride: loadStoredConfig(),
  imageOverride: loadStoredImageConfig(),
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

function loadStoredImageConfig() {
  try {
    const raw = sessionStorage.getItem("novel_crm_image_override");
    return raw ? JSON.parse(raw) : { base_url: "", model: "", api_key: "", size: "", quality: "" };
  } catch {
    return { base_url: "", model: "", api_key: "", size: "", quality: "" };
  }
}

function saveStoredImageConfig(cfg) {
  state.imageOverride = cfg;
  try {
    sessionStorage.setItem("novel_crm_image_override", JSON.stringify(cfg));
  } catch {
    /* storage may be unavailable */
  }
}

function getEffectiveLLMOverride() {
  const { base_url, model, api_key } = state.llmOverride || {};
  if (!base_url && !model && !api_key) return null;
  return { base_url: base_url || null, model: model || null, api_key: api_key || null };
}

function getEffectiveImageOverride() {
  const { base_url, model, api_key, size, quality } = state.imageOverride || {};
  if (!base_url && !model && !api_key && !size && !quality) return null;
  return {
    base_url: base_url || null,
    model: model || null,
    api_key: api_key || null,
    size: size || null,
    quality: quality || null,
  };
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

function detectStaticSampleId(text, title) {
  const combined = `${title || ""} ${text || ""}`;
  if (combined.includes("陈默") || combined.includes("404")) return "suspense_404";
  if (combined.includes("林舟") || combined.includes("投行")) return "urban_quant";
  if (combined.includes("苏锦宁") || combined.includes("摄政王")) return "rebirth_ancient";
  return null;
}

function getOfferIncentive() {
  const sel = $("offer-select");
  if (!sel) return "无福利";
  if (sel.value === "custom") {
    return $("offer-custom")?.value.trim() || "无福利";
  }
  return sel.value || "无福利";
}

function isNoOfferValue(offer) {
  return NO_OFFER_VALUES.has((offer || "").trim());
}

function validateCopyLocally(item, offerIncentive) {
  const spec = channelSpec(item.channel_id);
  const title = (item.title || "").trim();
  const body = (item.body || "").trim();
  const extra = item.extra_fields || {};
  const counts = { title_chars: title.length, body_chars: body.length };
  const warnings = [];

  if (spec) {
    if (spec.title_max_chars != null && title.length > spec.title_max_chars) {
      warnings.push(`标题共 ${title.length} 字，超出 ${spec.channel_name} 建议上限 ${spec.title_max_chars} 字`);
    }
    if (spec.body_max_chars != null && body.length > spec.body_max_chars) {
      warnings.push(`正文共 ${body.length} 字，超出 ${spec.channel_name} 建议上限 ${spec.body_max_chars} 字`);
    }
    if (spec.body_min_chars != null && body.length < spec.body_min_chars) {
      warnings.push(`正文共 ${body.length} 字，低于 ${spec.channel_name} 建议下限 ${spec.body_min_chars} 字`);
    }
  }
  if (item.channel_id === "in_app_modal") {
    const btn = (extra.button_text || "").trim();
    counts.button_chars = btn.length;
    if (btn.length > 8) warnings.push(`主按钮文案共 ${btn.length} 字，建议不超过 8 字`);
  }

  const segTexts = (item.video_segments || []).map(
    (s) => `${s.camera_audio || ""} ${s.screen_text || ""} ${s.voiceover || ""}`
  );
  const badWords = state.metadata?.forbidden_ad_words || DEFAULT_FORBIDDEN_WORDS;
  const combined = [title, body, ...Object.values(extra), ...segTexts].join(" ");
  for (const w of badWords) {
    if (combined.includes(w)) warnings.push(`包含广告法高风险绝对化用词：${w}`);
  }

  if (isNoOfferValue(offerIncentive)) {
    const offerWords = state.metadata?.unauthorized_offer_words || DEFAULT_UNAUTHORIZED_OFFERS;
    const primary = [title, body, ...segTexts].join(" ");
    const leaked = offerWords.filter((w) => primary.includes(w));
    if (leaked.length) warnings.push(`未配置福利，包含优惠词：${leaked.join("、")}`);
  }

  return { passed: warnings.length === 0, char_counts: counts, warnings };
}

function buildCustomStaticAnalysis(body) {
  const text = (body.novel_text || "").trim();
  const title = body.novel_title || "自定义试读样章";
  const stage = body.crm_stage || "acquisition";
  const stageInfo = stageSpec(stage);
  const snippet = text.replace(/\s+/g, " ").slice(0, 72);
  return {
    mode: "mock_preview",
    model_used: "static-share-preview",
    crm_stage: stage,
    inferred_title: title,
    inferred_genre: "综合小说",
    suggested_visual_style: "全彩条漫",
    chapter_summary: `已载入片段（${text.length} 字）。当前为离线预览模式，如需调用大模型深度解析任意正文，请在本地运行 python run.py。`,
    core_conflict: `围绕《${title}》开篇核心矛盾展开，面向${stageInfo?.stage_label || stage}读者组织悬念与转化出口。`,
    characters: [
      { name: "主角", role: "主角", traits: "核心视角人物", relationship: "推动开篇主线冲突" },
      { name: "对手", role: "反派", traits: "制造阻碍与反转契机", relationship: "与主角形成正面交锋" },
    ],
    climaxes: [
      {
        id: "climax_1",
        title: "开篇核心冲突场景",
        category: "信息差",
        score: 92,
        source_quote: snippet,
        reason: "离线演示摘录片段，连接大模型后可精细提取多处剧情爽点。",
        recommended_for_stage: true,
      },
    ],
    hook_plans: [
      {
        id: "hook_1",
        name: "自定义片段切入方案",
        angle: "聚焦开篇反差与末尾悬念",
        opening_hook: snippet.slice(0, 42),
        escalation: "中段冲突推进并放大反差",
        cliffhanger: "停在关键选择或新变量出现前",
        why_fit_crm: `契合【${stageInfo?.stage_label || stage}】读者的阅读节奏。`,
        selected_climax_ids: ["climax_1"],
      },
    ],
  };
}

function buildCustomStaticComic(body) {
  const count = Number(body.panel_count || 4);
  const style = body.visual_style || "漫画风格";
  const hook = body.selected_hook || {};
  const title = body.novel_title || "自定义样章";
  const anchor = "lead protagonist in period or modern attire matching genre, consistent facial features";
  const beats = [
    {
      title: "开篇处境",
      role: "建立反差",
      shot: "中景",
      emotion: "警觉",
      action: hook.opening_hook || "主角察觉眼前局势异常，暗中做好准备。",
      caption: (hook.opening_hook || "局面不对，先稳住阵脚。").slice(0, 26),
    },
    {
      title: "正面交锋",
      role: "冲突升级",
      shot: "侧向特写",
      emotion: "冷冽",
      action: hook.escalation || "矛盾激化，主角反手亮出底牌回应对方挑衅。",
      caption: (hook.escalation || "这一次，换我来定规矩。").slice(0, 26),
    },
    {
      title: "局势反转",
      role: "爽点释放",
      shot: "动势中景",
      emotion: "果断",
      action: "周围众人神色剧变，主角占住上风。",
      caption: "局势彻底逆转，全场鸦雀无声。",
    },
    {
      title: "门外悬念",
      role: "尾格留白",
      shot: "逆光远景",
      emotion: "悬念",
      action: hook.cliffhanger || "关键变量或神秘人物突然现身，留下未完悬念。",
      caption: (hook.cliffhanger || "真正的转折，才刚刚开始。").slice(0, 26),
    },
    {
      title: "余波延展",
      role: "补充钩子",
      shot: "特写",
      emotion: "紧绷",
      action: "主角眼神微动，准备迎接下一轮交锋。",
      caption: "下一页将揭晓真正答案。",
    },
  ];

  return {
    mode: "mock_preview",
    model_used: "static-share-preview",
    comic_title: title,
    story_arc_summary: `按当前确认的 ${count} 格结构生成静态分镜预览。`,
    consistency_strategy: "锁定角色核心描述并在后续生图阶段引用第 1 格作为参考图。",
    character_lock: [
      {
        character_name: "主角",
        role: "主角",
        appearance: "五官立体，眼神有戏",
        outfit: "贴合当前题材的固定服饰",
        hairstyle_accessories: "固定发型与辨识配饰",
        color_palette: "主色 + 点缀对比色",
        fixed_prompt_anchor: anchor,
      },
    ],
    panels: beats.slice(0, count).map((b, idx) => ({
      panel_index: idx + 1,
      title: b.title,
      hook_role: b.role,
      shot_type: b.shot,
      emotion: b.emotion,
      action_description: b.action,
      dialogue_caption: b.caption,
      image_prompt: `${style}, ${anchor}, ${b.action}, no text, no speech bubbles, no watermark, 无文字`,
      negative_prompt: "text, speech bubble, caption, watermark, signature, blurry",
      phase2_spec: {
        status: "ready_for_phase2",
        reference_panel_index: idx === 0 ? null : 1,
        image_url: null,
        overlay_text: b.caption,
      },
    })),
  };
}

function estimateVideoDurationLabel(panelCount) {
  if (panelCount <= 3) return "约 30 秒";
  if (panelCount === 4) return "约 45 秒";
  return "约 60 秒";
}

function buildStaticVideoSegments(panelCount, title, hook, existingSegments = null) {
  const count = Math.min(Math.max(Number(panelCount) || 4, 3), 5);
  const ranges = VIDEO_TIME_RANGES[count] || VIDEO_TIME_RANGES[4];
  let seeds;
  if (Array.isArray(existingSegments) && existingSegments.length) {
    seeds = existingSegments.map((s) => [s.camera_audio, s.screen_text, s.voiceover]);
  } else {
    seeds = [
      ["开场近景定格 + 低频鼓点", (hook.opening_hook || title).slice(0, 12), hook.opening_hook || `开篇直接切入《${title}》主冲突。`],
      ["动作切镜 + 情绪推近", "局势当场失控", hook.escalation || "局势急转直下，局面彻底脱离掌控。"],
      ["特写留白 + 悬疑重音", "这一幕谁能想到", hook.cliffhanger || "最后一幕直接反转，留下悬念收口。"],
      ["书名卡片弹出 + 引导音效", `搜《${title.slice(0, 8)}》`, `后续破局全在下一章，搜《${title}》继续往下看。`],
    ];
  }
  while (seeds.length < count) {
    seeds.push(["画面定格微推 + 悬疑重音收尾", "搜书名看后续", `后面怎么破局？去书城搜《${title}》接着看。`]);
  }
  const picked =
    count === 3 && seeds.length >= 4 ? [seeds[0], seeds[2], seeds[3]] : seeds.slice(0, count);
  return picked.map(([camera_audio, screen_text, voiceover], idx) => ({
    panel_index: idx + 1,
    time_range: ranges[idx],
    camera_audio,
    screen_text,
    voiceover,
  }));
}

function buildCustomStaticCopy(body) {
  const stage = body.crm_stage || "acquisition";
  const spec = stageSpec(stage);
  const title = body.novel_title || "自定义样章";
  const hook = body.selected_hook || {};
  const panelCount = body.panel_count || state.panelCount || 4;
  const allowed = Array.isArray(body.channels) && body.channels.length ? new Set(body.channels) : null;
  const noOffer = isNoOfferValue(body.offer_incentive);
  const offerText = (body.offer_incentive || "").trim();
  const offerShort = offerText.slice(0, 8);
  const douyinSegs = buildStaticVideoSegments(panelCount, title, hook);
  const templates = {
    douyin: {
      channel_id: "douyin",
      channel_name: "抖音",
      format_label: "漫剧短视频",
      media_type: "video",
      title: `《${title.slice(0, 14)}》这段开篇反转太干脆`,
      body: douyinSegs.map((s) => s.voiceover).join("\n"),
      hashtags: ["#漫剧推文", "#小说反转", "#好书推荐"],
      cta: `置顶评论搜《${title}》继续看`,
      video_segments: douyinSegs,
      extra_fields: {
        bgm_style: "低频节奏鼓点 + 悬疑收尾音效",
        pinned_comment: `书名《${title}》，点进去直接看下一章`,
        search_keyword: title,
      },
    },
    xiaohongshu: {
      channel_id: "xiaohongshu",
      channel_name: "小红书",
      format_label: "滑动图文笔记",
      media_type: "carousel",
      title: `翻到《${title.slice(0, 12)}》这段真有意思`,
      body: `开头直接就把矛盾摆在桌面上了：${hook.opening_hook || ""}。\n本来以为会忍下去，结果主角直接${hook.escalation || ""}，最后还留了一手：${hook.cliffhanger || ""}。\n你们遇上这种局会怎么反击？书名叫《${title}》。`,
      hashtags: ["#推文", "#小说分享", "#书荒推荐"],
      cta: "想看后续的搜书名试读开篇章节",
      video_segments: [],
      extra_fields: {
        cover_line: (hook.opening_hook || title).slice(0, 20),
        slide_plan: "首图大字钩子 -> 图2-3 漫画分镜冲突 -> 图4 悬念尾帧",
        interaction_question: "遇到这种局面你会先摊牌还是反制？",
      },
    },
    wechat_oa: {
      channel_id: "wechat_oa",
      channel_name: "微信公众号",
      format_label: "图文长文",
      media_type: "article",
      title: `开篇即摊牌：《${title.slice(0, 14)}》这段对峙后劲太足`,
      body: `${body.core_conflict || hook.opening_hook || title}\n\n[插入分镜 1-2]\n\n${hook.opening_hook || ""}，局势一触即发，随后${hook.escalation || ""}。\n\n[插入分镜 3-4]\n\n就在所有人都以为收不了场时，故事停在“${hook.cliffhanger || "关键转折"}”。点击左下角阅读原文接着看。`,
      hashtags: ["#长图文推书", `#${title.slice(0, 10)}`],
      cta: "点击「阅读原文」直达试读",
      video_segments: [],
      extra_fields: {
        digest: (hook.cliffhanger || body.core_conflict || title).slice(0, 32),
        read_more_cta: "阅读原文 · 解锁完整开篇",
        highlight_quote: hook.cliffhanger || "",
      },
    },
    app_push: {
      channel_id: "app_push",
      channel_name: "App Push",
      format_label: "锁屏短推",
      media_type: "push",
      title: `《${title.slice(0, 10)}》后续已更新`,
      body: noOffer ? "断更处的反转已经在下一章揭晓" : `${offerShort}开放中，点开续读`,
      hashtags: [],
      cta: "直达上次断更章节",
      video_segments: [],
      extra_fields: { deep_link_tip: "跳转用户上次断更位置", send_timing: "晚间 20:30-22:00" },
    },
    sms: {
      channel_id: "sms",
      channel_name: "短信通知",
      format_label: "70字纯文本短信",
      media_type: "sms",
      title: noOffer ? `《${title.slice(0, 10)}》断更召回` : `《${title.slice(0, 8)}》${offerShort}`,
      body: (noOffer
        ? `【番茄小说】{用户昵称}，你追的《${title.slice(0, 8)}》关键反转已更新，戳 t.cn/yc 续读，回TD退订`
        : `【番茄小说】{用户昵称}，《${title.slice(0, 7)}》享${offerShort}，戳 t.cn/yc 续读，回TD退订`).slice(0, 70),
      hashtags: [],
      cta: "短链直达断更章",
      video_segments: [],
      extra_fields: { sms_signature: "【番茄小说】", compliance_suffix: "回TD退订" },
    },
    wechat_group: {
      channel_id: "wechat_group",
      channel_name: "私域社群",
      format_label: "微信群配图卡",
      media_type: "community",
      title: noOffer ? `《${title.slice(0, 10)}》剧情讨论` : `《${title.slice(0, 10)}》${offerShort}`,
      body: noOffer
        ? `群里追《${title.slice(0, 10)}》的书友，刚才那段反转停在“${(hook.cliffhanger || "关键转折").slice(0, 22)}”，下一章已经把伏笔挑明了。`
        : `群里追《${title.slice(0, 10)}》的书友注意，今天开放了${offerText}，点下面小程序卡直接接上断更那段。`,
      hashtags: ["#书友追更群", "#剧情讨论"],
      cta: "点击群内小程序卡直达续读",
      video_segments: [],
      extra_fields: {
        attach_panel_tip: "建议随群消息附带【关键反转分镜图】提升打开率",
        group_prompt: "大家押谁会在下一章先顶不住？",
        miniapp_desc: `番茄小说 · 直跳《${title.slice(0, 10)}》后续章节`,
      },
    },
    in_app_modal: {
      channel_id: "in_app_modal",
      channel_name: "站内弹窗",
      format_label: "强转化弹窗",
      media_type: "modal",
      title: "关键转折就在下一章",
      body: noOffer
        ? "刚才留下的悬念将在下一章直接揭晓，点击立即解锁下一章继续阅读。"
        : `刚才留下的悬念将在下一章揭晓，当前可享${offerText}。`,
      hashtags: [],
      cta: "立即解锁下一章",
      video_segments: [],
      extra_fields: { button_text: "立即解锁下章", secondary_button: "先加书架" },
    },
    chapter_end_guide: {
      channel_id: "chapter_end_guide",
      channel_name: "章末引导话术",
      format_label: "嵌入式追更卡",
      media_type: "card",
      title: "本章完 · 下一章揭晓后续",
      body: `故事停在“${(hook.cliffhanger || "关键转折").slice(0, 26)}”这一幕，下一章将正面交代结果，点击继续往下看。`,
      hashtags: ["#继续阅读"],
      cta: "点击进入下一章",
      video_segments: [],
      extra_fields: { next_chapter_preview: "承接本章末的正面交锋", action_prompt: "继续看下一章" },
    },
  };
  const stageChannels = spec?.default_channels || ["douyin"];
  const picked = (allowed ? [...allowed] : stageChannels).map((id) => templates[id]).filter(Boolean);
  return {
    mode: "mock_preview",
    model_used: "static-share-preview",
    crm_stage: stage,
    stage_label: spec?.stage_label || stage,
    strategy_rationale: `面向${spec?.target_segment || "目标读者"}，按所选渠道原生形态匹配篇幅、结构与收口动作。`,
    cta_framework: spec?.cta_framework || [],
    channel_copies: picked.map((item) => ({
      ...item,
      compliance: validateCopyLocally(item, body.offer_incentive),
    })),
  };
}

function buildStaticPanelSvgDataUrl(panel, visualStyle, footerNote = null) {
  const palettes = [
    ["#1a2038", "#3a4d8f", "#f2a81d"],
    ["#2a1624", "#7a2e4d", "#f5b8c8"],
    ["#122629", "#28656e", "#74d4d0"],
    ["#241b16", "#6b432c", "#f3b165"],
  ];
  const [c1, c2, acc] = palettes[(Number(panel.panel_index || 1) - 1) % palettes.length];
  const title = escapeHtml((panel.title || "").slice(0, 26));
  const action = escapeHtml((panel.action_description || "").slice(0, 56));
  const meta = escapeHtml(`${visualStyle || "全彩条漫"} · ${panel.shot_type || "中景"}`);
  const bottomLine = escapeHtml(footerNote ?? "离线静态演示预览 · 本地运行 python run.py 可调用 OpenAI 实图");
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="960" height="720" viewBox="0 0 960 720">
    <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="${c1}"/><stop offset="100%" stop-color="${c2}"/></linearGradient></defs>
    <rect width="960" height="720" fill="url(#g)"/>
    <rect x="52" y="108" width="856" height="504" rx="20" fill="#14161c" stroke="${acc}" stroke-width="4"/>
    <text x="86" y="182" fill="${acc}" font-family="sans-serif" font-size="38" font-weight="700">PANEL ${String(panel.panel_index).padStart(2, "0")}</text>
    <text x="86" y="226" fill="#b9bfd0" font-family="sans-serif" font-size="22">${meta}</text>
    <text x="86" y="294" fill="#ffffff" font-family="sans-serif" font-size="30" font-weight="700">${title}</text>
    <text x="86" y="360" fill="#dde1ec" font-family="sans-serif" font-size="22">${action}</text>
    <rect x="782" y="24" width="148" height="36" rx="18" fill="rgba(20,22,28,0.72)"/>
    <text x="856" y="48" text-anchor="middle" fill="#ffffff" font-family="sans-serif" font-size="18" font-weight="600">AI辅助生成</text>
    <text x="86" y="574" fill="#8b92a6" font-family="sans-serif" font-size="20">${bottomLine}</text>
  </svg>`;
  return `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`;
}

function buildStaticStripSvgDataUrl(panels, comicTitle) {
  const cardH = 380;
  const totalH = 120 + panels.length * (cardH + 24);
  const items = panels
    .map((p, idx) => {
      const y = 96 + idx * (cardH + 24);
      return `<g>
        <rect x="32" y="${y}" width="896" height="${cardH}" rx="8" fill="#14161c"/>
        <text x="58" y="${y + 52}" fill="#f2a81d" font-family="sans-serif" font-size="24" font-weight="700">${String(p.panel_index).padStart(2, "0")} · ${escapeHtml(p.title || "")}</text>
        <text x="58" y="${y + 110}" fill="#dde1ec" font-family="sans-serif" font-size="20">${escapeHtml((p.action_description || "").slice(0, 44))}</text>
        <rect x="32" y="${y + cardH - 76}" width="896" height="76" fill="#0d0e12"/>
        <text x="58" y="${y + cardH - 30}" fill="#ffffff" font-family="sans-serif" font-size="22">${escapeHtml((p.dialogue_caption || "").slice(0, 38))}</text>
      </g>`;
    })
    .join("");
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="960" height="${totalH}" viewBox="0 0 960 ${totalH}">
    <rect width="960" height="${totalH}" fill="#f3f4f7"/>
    <text x="32" y="56" fill="#14161c" font-family="sans-serif" font-size="30" font-weight="700">${escapeHtml(comicTitle || "漫画分镜拼版")}</text>
    <rect x="794" y="28" width="134" height="32" rx="16" fill="rgba(20,22,28,0.72)"/>
    <text x="861" y="50" text-anchor="middle" fill="#ffffff" font-family="sans-serif" font-size="16" font-weight="600">AI辅助生成</text>
    ${items}
  </svg>`;
  return `data:image/svg+xml;charset=utf-8,${encodeURIComponent(svg)}`;
}

function staticApiPost(url, body) {
  const store = window.__STATIC_SHARE_DATA__;
  if (!store) throw new Error("静态分享数据未加载。");

  if (url === "/api/config/test" || url === "/api/image/config/test") {
    throw new Error("当前为 GitHub Pages 纯静态分享页，无 Python 后端。如需实测模型或生图接口，请拉取项目后本地执行 python run.py。");
  }

  if (url === "/api/generate/comic-images" || url === "/api/demo/comic-images") {
    const panels = structuredClone(body.panels || []).map((p) => ({
      ...p,
      phase2_spec: {
        ...(p.phase2_spec || {}),
        status: "generated",
        image_url: buildStaticPanelSvgDataUrl(p, body.visual_style),
        consistency_mode: "static_preview",
        error: null,
      },
    }));
    return {
      mode: "mock_preview",
      model_used: "static-share-preview",
      size_used: "960x720",
      quality_used: "preview",
      batch_id: body.batch_id || "static-preview",
      consistency_used: "static_preview",
      panels,
      stitched_image_url: body.stitch_strip === false ? null : buildStaticStripSvgDataUrl(panels, body.comic_title),
      succeeded_count: panels.length,
      failed_count: 0,
    };
  }

  const sid = detectStaticSampleId(body.novel_text, body.novel_title);

  if (url === "/api/analyze" || url === "/api/demo/analyze") {
    if (!sid) return buildCustomStaticAnalysis(body);
    const cloned = structuredClone(store.analyses[sid][body.crm_stage || "acquisition"]);
    if (body.novel_title) cloned.inferred_title = body.novel_title;
    return cloned;
  }

  if (url === "/api/generate/comic" || url === "/api/demo/comic") {
    if (body.single_panel_index && Array.isArray(body.existing_panels)) {
      const panels = structuredClone(body.existing_panels);
      const target = panels.find((p) => p.panel_index === body.single_panel_index);
      if (target && !target.title.includes("（已精修）")) {
        target.title = `${target.title}（已精修）`;
      }
      return {
        mode: "mock_preview",
        model_used: "static-share-preview",
        comic_title: body.novel_title,
        story_arc_summary: `已精修第 ${body.single_panel_index} 格分镜脚本，其余格数与角色设定保持不变。`,
        consistency_strategy: "沿用 character_lock 固定外观锚点与第 1 格定妆参考位。",
        character_lock: structuredClone(body.existing_character_lock || []),
        panels,
      };
    }

    if (!sid) return buildCustomStaticComic(body);
    const panelCount = String(body.panel_count || 4);
    const cloned = structuredClone(store.comics[sid][panelCount] || store.comics[sid]["4"]);
    if (body.novel_title) cloned.comic_title = body.novel_title;
    if (body.visual_style) {
      cloned.panels.forEach((p) => {
        const idx = p.image_prompt.indexOf(",");
        if (idx > 0) p.image_prompt = `${body.visual_style}${p.image_prompt.slice(idx)}`;
      });
    }
    return cloned;
  }

  if (url === "/api/generate/copy" || url === "/api/demo/copy") {
    if (!sid) return buildCustomStaticCopy(body);
    const stage = body.crm_stage || "acquisition";
    const stageEntry = store.copies[sid][stage];
    const noOffer = isNoOfferValue(body.offer_incentive);
    const offerKey = noOffer ? "none" : "with_offer";
    const cloned = structuredClone(stageEntry?.[offerKey] || stageEntry?.none || stageEntry);
    if (!noOffer && body.offer_incentive && body.offer_incentive !== "前几章限免") {
      const customOffer = body.offer_incentive.trim();
      const shortOffer = customOffer.slice(0, 8);
      cloned.channel_copies.forEach((item) => {
        item.title = item.title.replaceAll("前几章限免", shortOffer);
        item.body = item.body.replaceAll(
          "前几章限免",
          item.channel_id === "app_push" || item.channel_id === "sms" ? shortOffer : customOffer
        );
        if (item.extra_fields?.benefit_hook) item.extra_fields.benefit_hook = customOffer;
        item.compliance = validateCopyLocally(item, customOffer);
      });
    }
    const targetCount = Number(body.panel_count || state.panelCount || 4);
    cloned.channel_copies.forEach((item) => {
      if (item.channel_id === "douyin" && Array.isArray(item.video_segments) && item.video_segments.length !== targetCount) {
        item.video_segments = buildStaticVideoSegments(targetCount, body.novel_title || "本作", body.selected_hook || {}, item.video_segments);
        item.body = item.video_segments.map((s) => s.voiceover).join("\n");
        item.compliance = validateCopyLocally(item, body.offer_incentive);
      }
    });
    if (Array.isArray(body.channels) && body.channels.length) {
      const allowed = new Set(body.channels);
      const filtered = cloned.channel_copies.filter((c) => allowed.has(c.channel_id));
      if (filtered.length) cloned.channel_copies = filtered;
    }
    applyStaticAudienceTone(cloned, body.target_audience, body.crm_sub_scenario);
    return cloned;
  }

  throw new Error(`静态分享页不支持该接口：${url}`);
}

function applyStaticAudienceTone(copyRes, targetAudience, subScenarioId) {
  const aud = audienceProfileSpec(targetAudience);
  const aid = aud?.audience_id || targetAudience || "18-30 女性";
  const sub = subScenarioSpec(copyRes.crm_stage, subScenarioId);
  if (aud && sub) {
    copyRes.strategy_rationale = `面向【${copyRes.stage_label} · ${sub.label} · ${aud.label}】（触发：${sub.trigger}）：${sub.strategy_hint}；人群侧重「${aud.focus}」，核心关注「${sub.kpi}」。`;
  }
  (copyRes.channel_copies || []).forEach((item) => {
    if (item.channel_id === "wechat_group" && typeof item.body === "string") {
      let body = item.body;
      if (aid === "18-30 女性") {
        body = body.replaceAll("兄弟们", "姐妹们");
        if (!body.includes("姐妹")) body = `姐妹们，${body}`;
      } else if (aid === "25-40 女性") {
        body = body.replaceAll("姐妹们谁懂", "说实话").replaceAll("姐妹们，", "").replaceAll("姐妹们", "大家");
        if (!body.startsWith("单看")) body = `单看这一段，${body}`;
      } else if (aid === "18-30 男性") {
        body = body.replaceAll("姐妹们谁懂", "兄弟们谁顶得住").replaceAll("姐妹们", "兄弟们").replaceAll("姐妹", "兄弟");
        if (!body.includes("兄弟")) body = `兄弟们，${body}`;
      } else if (aid === "25-40 男性") {
        body = body.replaceAll("姐妹们谁懂", "这段").replaceAll("姐妹们", "各位").replaceAll("姐妹", "书友");
        if (!body.startsWith("从博弈")) body = `从博弈细节看，${body}`;
      }
      item.body = body.slice(0, 138);
    } else if (item.channel_id === "xiaohongshu" && typeof item.body === "string") {
      let xbody = item.body.replaceAll("姐妹", aid.includes("男性") ? "兄弟" : "姐妹");
      if (aid === "18-30 女性" && !xbody.startsWith("情绪拉扯")) xbody = `情绪拉扯和反差感拉满的一段：\n${xbody}`;
      if (aid === "25-40 女性" && !xbody.startsWith("不拖泥带水")) xbody = `不拖泥带水、主角全程清醒反击的一段：\n${xbody}`;
      if (aid === "18-30 男性" && !xbody.startsWith("硬核信息差")) xbody = `硬核信息差直球反杀，节奏直接拉满：\n${xbody}`;
      if (aid === "25-40 男性" && !xbody.startsWith("没有多余废话")) xbody = `没有多余废话，胜在细节伏笔和筹码博弈：\n${xbody}`;
      item.body = xbody;
    } else if (item.channel_id === "wechat_oa" && typeof item.body === "string") {
      if (aid === "25-40 女性" && !item.body.startsWith("【清醒破局线】")) item.body = `【清醒破局线】不洒狗血，直接拆这一幕的正面反制：\n\n${item.body}`;
      if (aid === "18-30 男性" && !item.body.startsWith("【高燃反杀线】")) item.body = `【高燃反杀线】信息差拉满，看主角如何一步掀桌：\n\n${item.body}`;
      if (aid === "25-40 男性" && !item.body.startsWith("【博弈拆解线】")) item.body = `【博弈拆解线】表面是言语交锋，底下全是筹码与退路：\n\n${item.body}`;
    }
  });
}

async function apiPost(url, body) {
  if (state.isStaticMode) {
    return staticApiPost(url, body);
  }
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

async function apiPostStream(url, body, onEvent) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    let msg = data.detail || `请求失败（HTTP ${res.status}）`;
    if (Array.isArray(msg)) msg = msg.map((d) => d.msg || JSON.stringify(d)).join("；");
    throw new Error(msg);
  }
  if (!res.body) {
    const rawText = await res.text();
    for (const line of rawText.split("\n")) {
      const trimmed = line.trim();
      if (trimmed) onEvent(JSON.parse(trimmed));
    }
    return;
  }
  const reader = res.body.getReader();
  const decoder = new TextDecoder("utf-8");
  let buffer = "";
  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    let nl = buffer.indexOf("\n");
    while (nl !== -1) {
      const line = buffer.slice(0, nl).trim();
      buffer = buffer.slice(nl + 1);
      if (line) onEvent(JSON.parse(line));
      nl = buffer.indexOf("\n");
    }
  }
  const tail = buffer.trim();
  if (tail) onEvent(JSON.parse(tail));
}

function stageSpec(stageId) {
  return (state.metadata?.crm_stages || []).find((s) => s.stage_id === stageId);
}

function subScenarioSpec(stageId, scenarioId) {
  const subs = stageSpec(stageId)?.sub_scenarios || [];
  return subs.find((sub) => sub.scenario_id === scenarioId) || subs[0] || null;
}

function audienceProfileSpec(audienceId) {
  const list = state.metadata?.audience_profiles || [];
  return list.find((a) => a.audience_id === audienceId) || list[0] || null;
}

function channelSpec(channelId) {
  return (state.metadata?.channels || []).find((c) => c.channel_id === channelId);
}

/* ---------- Navigation ---------- */
function canEnter(view) {
  if (view === "source") return true;
  if (view === "plan") return Boolean(state.analysis);
  if (view === "output") return Boolean(state.copyResult || state.copyBusy);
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

function updateModeChip() {
  /* Mode badge removed from main chrome for clean presentation UI. */
}

function refreshLLMStatus() {
  if (state.isStaticMode) {
    $("llm-dot").className = "dot dot-ok";
    $("llm-status-text").textContent = "演示模式";
    return;
  }
  const o = state.llmOverride || {};
  const local = (o.base_url || "").includes("localhost") || (o.base_url || "").includes("127.0.0.1");
  const configured = Boolean((o.api_key || "").trim() || local || state.health?.llm_configured);
  const model = (o.model || "").trim() || state.health?.default_model || "";
  $("llm-dot").className = `dot ${configured ? "dot-ok" : "dot-warn"}`;
  $("llm-status-text").textContent = configured && model ? model : "设置";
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
  state.visualStyle = "自动匹配";
  $("novel-title").value = sample.title;
  $("novel-text").value = sample.text;
  $("audience-select").value = sample.target_audience;
  renderSampleTabs();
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
      <span class="j-name">${escapeHtml(s.stage_label)}</span>`;
    b.addEventListener("click", () => selectStage(s.stage_id));
    box.appendChild(b);
  });

  const spec = stageSpec(state.crmStage);
  $("journey-detail").innerHTML = spec
    ? `<div><b>适用人群：</b>${escapeHtml(spec.target_segment)}</div>
       <div><b>选点方向：</b>${escapeHtml(spec.hook_selection_rule)}</div>
       <div><b>分镜收口：</b>${escapeHtml(spec.comic_breakpoint_rule)}</div>`
    : "";
}

function selectStage(stageId) {
  state.crmStage = stageId;
  const spec = stageSpec(stageId);
  state.selectedChannels = new Set(spec ? spec.default_channels : []);
  const currentSub = (spec?.sub_scenarios || []).find((s) => s.scenario_id === state.crmSubScenario);
  state.crmSubScenario = currentSub ? currentSub.scenario_id : spec?.sub_scenarios?.[0]?.scenario_id || null;
  renderJourney();
  renderChannelChips();
}

function currentAudience() {
  return $("audience-select")?.value || "18-30 女性";
}

function copyCacheKey(stageId, scenarioId, audience = currentAudience()) {
  return `${stageId}:${scenarioId || "default"}:${audience || "18-30 女性"}`;
}

function updateRegenCopyButton(stageId) {
  const btn = $("btn-regen-copy");
  if (!btn) return;
  const cached = state.copyCache[copyCacheKey(stageId, state.crmSubScenario)];
  if (cached) {
    btn.className = "btn btn-ghost btn-sm";
    btn.textContent = "重生成";
  } else {
    btn.className = "btn btn-primary btn-sm";
    btn.textContent = "按此组合生成文案";
  }
}

function renderOutputSubScenarios(stageId) {
  const bar = $("copy-scenario-bar");
  const box = $("output-sub-scenario-chips");
  const metaEl = $("output-sub-scenario-meta");
  if (!bar || !box || !metaEl) return;
  const subs = stageSpec(stageId)?.sub_scenarios || [];
  bar.classList.toggle("hidden", !subs.length);
  if (!subs.length) return;

  box.innerHTML = "";
  const active = subScenarioSpec(stageId, state.crmSubScenario);
  if (active) state.crmSubScenario = active.scenario_id;
  const aud = currentAudience();
  const audSpec = audienceProfileSpec(aud);

  subs.forEach((sub) => {
    const on = sub.scenario_id === state.crmSubScenario;
    const isCached = Boolean(state.copyCache[copyCacheKey(stageId, sub.scenario_id, aud)]);
    const b = document.createElement("button");
    b.type = "button";
    b.className = "chip" + (on ? " is-on" : "");
    b.title = isCached ? `${sub.strategy_hint || sub.trigger}（已生成，可直接切换）` : `${sub.strategy_hint || sub.trigger}（点击查看并生成）`;
    b.setAttribute("aria-pressed", String(on));
    b.innerHTML = `${isCached ? '<span class="chip-dot" title="已生成"></span>' : ""}<span>${escapeHtml(sub.label)}</span>`;
    b.addEventListener("click", () => {
      state.crmSubScenario = sub.scenario_id;
      const cached = state.copyCache[copyCacheKey(stageId, sub.scenario_id, aud)];
      if (cached) {
        state.copyResult = cached;
        const keepChannel = cached.channel_copies?.some((c) => c.channel_id === state.activeCopyChannelId);
        if (!keepChannel) state.activeCopyChannelId = cached.channel_copies?.[0]?.channel_id || null;
        renderCopy();
        showToast(`已切换至「${sub.label} · ${aud}」`);
      } else {
        renderOutputSubScenarios(stageId);
        updateRegenCopyButton(stageId);
      }
    });
    box.appendChild(b);
  });
  metaEl.textContent = active
    ? `触发：${active.trigger}${audSpec ? ` · 人群侧重：${audSpec.focus}` : ""} · 指标：${active.kpi}`
    : "";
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
      b.innerHTML = `${on ? `<span class="tick">${ICON_CHECK}</span>` : ""}<span>${escapeHtml(ch.channel_name)}</span>${
        ch.format_label ? `<span class="chip-fmt">${escapeHtml(ch.format_label)}</span>` : ""
      }`;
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
  const styles = state.metadata?.visual_styles || DEFAULT_VISUAL_STYLES;
  if (!styles.includes(state.visualStyle)) state.visualStyle = styles[0];
  renderSeg("style-seg", styles, state.visualStyle, (v) => {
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
    genre: null,
    target_audience: $("audience-select").value,
    crm_stage: state.crmStage,
    crm_sub_scenario: state.crmSubScenario,
    visual_style: state.visualStyle,
    panel_count: state.panelCount,
    offer_incentive: getOfferIncentive(),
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
  setBusy(useDemo ? "载入演示数据" : "正在梳理人物与剧情看点");
  try {
    const data = await apiPost(useDemo ? "/api/demo/analyze" : "/api/analyze", payload);
    state.analysis = data;
    state.comicResult = null;
    state.copyResult = null;
    state.copyCache = {};
    state.imageBatchId = null;
    state.stitchedImageUrl = null;
    state.imageRenderMeta = null;
    state.renderingPanels.clear();
    state.waitingPanels.clear();
    state.renderProgressText = "";
    state.hookEdits = {};
    state.expandedPanelPrompts.clear();
    $("comic-content").classList.add("hidden");
    $("comic-empty").textContent = "尚未生成视觉分镜，可在「剧情策划」中点击生成分镜。";
    $("comic-empty").classList.remove("hidden");
    $("copy-content").classList.add("hidden");
    $("copy-empty").textContent = "尚未生成渠道文案，可返回策划页生成。";
    $("copy-empty").classList.remove("hidden");
    setTrackDot("comic", "idle");
    setTrackDot("copy", "idle");
    const rec = data.climaxes.filter((c) => c.recommended_for_stage).map((c) => c.id);
    state.selectedClimaxIds = new Set(rec.length ? rec : [data.climaxes[0].id]);
    state.selectedHookId = data.hook_plans[0]?.id || null;
    updateModeChip(data.mode);
    renderPlan();
    setPlanPane("strategy");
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
  $("edit-inferred-genre").value = d.inferred_genre || "";
  const styles = state.metadata?.visual_styles || DEFAULT_VISUAL_STYLES;
  if (state.visualStyle === "自动匹配" && d.suggested_visual_style && styles.includes(d.suggested_visual_style)) {
    state.visualStyle = d.suggested_visual_style;
  }
  renderStyleSeg();
  renderPanelSeg();
  $("plan-summary").textContent = d.chapter_summary;
  $("plan-conflict").textContent = d.core_conflict;
  const spec = stageSpec(d.crm_stage);
  $("hook-stage-tag").textContent = spec ? `面向 ${spec.stage_label}` : d.crm_stage;

  $("cast-list").innerHTML = d.characters
    .map(
      (c) => `<li title="${escapeHtml(`${c.traits} · ${c.relationship}`)}">
        <span class="avatar ${roleClass(c.role)}">${escapeHtml((c.name || "?").slice(0, 1))}</span>
        <div class="cast-body">
          <div class="cast-name">${escapeHtml(c.name)}<span class="cast-role">${escapeHtml(c.role)}</span></div>
          <div class="cast-line">${escapeHtml(c.traits)}</div>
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
    li.title = c.reason || "";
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
    b.innerHTML = `<div class="hook-tab-name">${escapeHtml(p.name)}</div>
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

function setPlanPane(pane) {
  state.planPane = pane === "comic" ? "comic" : "strategy";
  document.querySelectorAll(".plan-tab").forEach((t) => {
    const on = t.dataset.planPane === state.planPane;
    t.classList.toggle("is-on", on);
    t.setAttribute("aria-selected", String(on));
  });
  $("plan-pane-strategy")?.classList.toggle("is-on", state.planPane === "strategy");
  $("plan-pane-comic")?.classList.toggle("is-on", state.planPane === "comic");
  $("plan-actions-strategy")?.classList.toggle("hidden", state.planPane !== "strategy");
  $("plan-actions-comic")?.classList.toggle("hidden", state.planPane !== "comic");
}

function buildComicRequest(extra = {}) {
  const input = collectInput();
  const { hook, climaxes } = confirmedHookAndClimaxes();
  const resolvedGenre = $("edit-inferred-genre")?.value.trim() || state.analysis.inferred_genre || "综合题材";
  const resolvedStyle =
    input.visual_style === "自动匹配"
      ? state.analysis.suggested_visual_style || "全彩条漫"
      : input.visual_style;
  return {
    novel_text: input.novel_text,
    novel_title: state.analysis.inferred_title,
    genre: resolvedGenre,
    target_audience: input.target_audience,
    crm_stage: state.analysis.crm_stage,
    crm_sub_scenario: state.crmSubScenario,
    visual_style: resolvedStyle,
    panel_count: input.panel_count,
    chapter_summary: state.analysis.chapter_summary || null,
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
  const resolvedGenre = $("edit-inferred-genre")?.value.trim() || state.analysis.inferred_genre || "综合题材";
  const channels =
    stageId === state.crmStage ? Array.from(state.selectedChannels) : stageSpec(stageId)?.default_channels || [];
  return {
    novel_text: input.novel_text,
    novel_title: state.analysis.inferred_title,
    genre: resolvedGenre,
    target_audience: input.target_audience,
    crm_stage: stageId,
    crm_sub_scenario: state.crmSubScenario,
    channels,
    panel_count: input.panel_count,
    core_conflict: state.analysis.core_conflict,
    selected_hook: hook,
    selected_climaxes: climaxes,
    storyboard_panels: state.comicResult?.panels || null,
    offer_incentive: input.offer_incentive,
    llm_override: input.llm_override,
  };
}

async function runComic() {
  state.comicBusy = true;
  setTrackDot("comic", "run");
  $("comic-empty").textContent = "正在整理角色设定与分镜脚本…";
  if (!state.comicResult) $("comic-empty").classList.remove("hidden");
  try {
    const res = await apiPost(state.isDemoMode ? "/api/demo/comic" : "/api/generate/comic", buildComicRequest());
    state.comicResult = res;
    state.imageBatchId = null;
    state.stitchedImageUrl = null;
    state.imageRenderMeta = null;
    state.renderingPanels.clear();
    state.waitingPanels.clear();
    state.renderProgressText = "";
    state.expandedPanelPrompts.clear();
    renderComic();
    setTrackDot("comic", "ok");
  } catch (err) {
    setTrackDot("comic", "err");
    $("comic-empty").textContent = "视觉分镜生成失败，可在「剧情策划」中重试。";
    showError("漫画分镜生成失败", err.message);
  } finally {
    state.comicBusy = false;
    refreshStepper();
  }
}

async function runCopy(stageId) {
  state.copyBusy = true;
  setTrackDot("copy", "run");
  $("copy-empty").textContent = "正在生成各渠道文案…";
  if (!state.copyResult) $("copy-empty").classList.remove("hidden");
  $("copy-content").classList.toggle("is-loading", true);
  try {
    const targetScenario = state.crmSubScenario || stageSpec(stageId)?.sub_scenarios?.[0]?.scenario_id || null;
    state.crmSubScenario = targetScenario;
    const res = await apiPost(state.isDemoMode ? "/api/demo/copy" : "/api/generate/copy", buildCopyRequest(stageId));
    state.copyResult = res;
    state.copyCache[copyCacheKey(stageId, targetScenario, currentAudience())] = res;
    state.activeCopyChannelId = res.channel_copies[0]?.channel_id || null;
    state.activeVideoSegIndex = 0;
    state.activeXhsSlideIndex = 0;
    renderCopy();
    setTrackDot("copy", "ok");
  } catch (err) {
    setTrackDot("copy", "err");
    $("copy-empty").textContent = "文案生成失败，可在上一步重试。";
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
  const btns = [$("btn-run-comic-only"), $("btn-run-copy-only"), $("btn-run-copy-from-comic")].filter(Boolean);
  btns.forEach((b) => (b.disabled = true));
  if (doComic) state.comicBusy = true;
  if (doCopy) state.copyBusy = true;

  if (doCopy) {
    goTo("output");
  } else if (doComic) {
    setPlanPane("comic");
    goTo("plan");
  }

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
  const prevMap = new Map(
    (state.comicResult.panels || []).map((p) => [p.panel_index, p.phase2_spec])
  );
  try {
    const req = buildComicRequest({
      panel_count: state.comicResult.panels.length,
      single_panel_index: idx,
      existing_character_lock: state.comicResult.character_lock,
      existing_panels: state.comicResult.panels,
    });
    const nextComic = await apiPost(state.isDemoMode ? "/api/demo/comic" : "/api/generate/comic", req);
    nextComic.panels = (nextComic.panels || []).map((p) => {
      if (p.panel_index !== idx && prevMap.has(p.panel_index)) {
        return { ...p, phase2_spec: prevMap.get(p.panel_index) };
      }
      return p;
    });
    state.comicResult = nextComic;
    state.expandedPanelPrompts.add(idx);
    renderComic();
    showToast(`第 ${idx} 格脚本已更新，可点击“重绘此格”刷新画面`);
  } catch (err) {
    showError("单格重写失败", err.message);
  } finally {
    setBusy(null);
  }
}

async function runComicImages(targetPanelIndices = null) {
  if (!state.comicResult || state.imageBusy) return;
  hideError();
  const useRef = true;
  const isSingle = Array.isArray(targetPanelIndices) && targetPanelIndices.length === 1;
  const targets = Array.isArray(targetPanelIndices) && targetPanelIndices.length
    ? targetPanelIndices
    : (state.comicResult.panels || []).map((p) => p.panel_index);

  const payload = {
    panels: state.comicResult.panels,
    character_lock: state.comicResult.character_lock || [],
    visual_style: state.analysis?.suggested_visual_style || state.visualStyle || "全彩条漫",
    comic_title: state.comicResult.comic_title || state.analysis?.inferred_title || "漫画分镜",
    batch_id: state.imageBatchId,
    target_panel_indices: targetPanelIndices,
    use_reference_consistency: useRef,
    stitch_strip: true,
    overlay_captions: true,
    image_override: getEffectiveImageOverride(),
  };

  if (state.isStaticMode) {
    state.imageBusy = true;
    setBusy("正在生成静态预览成图");
    try {
      const res = await apiPost("/api/generate/comic-images", payload);
      state.comicResult.panels = res.panels;
      state.imageBatchId = res.batch_id;
      state.stitchedImageUrl = res.stitched_image_url;
      state.imageRenderMeta = {
        mode: res.mode,
        model_used: res.model_used,
        size_used: res.size_used,
        quality_used: res.quality_used,
        consistency_used: res.consistency_used,
        succeeded_count: res.succeeded_count,
        failed_count: res.failed_count,
      };
      renderComic();
      if (state.copyResult) renderCopy();
      showToast("已生成静态演示预览图（本地运行 python run.py 可接入真实 OpenAI 生图）");
    } catch (err) {
      showError("漫画生图失败", err.message);
    } finally {
      state.imageBusy = false;
      setBusy(null);
    }
    return;
  }

  state.imageBusy = true;
  state.renderingPanels.clear();
  state.waitingPanels.clear();
  if (!isSingle && useRef && targets.includes(1) && targets.length > 1) {
    state.renderingPanels.add(1);
    targets.filter((idx) => idx !== 1).forEach((idx) => state.waitingPanels.add(idx));
    state.renderProgressText = "正在绘制第 1 格定妆参考图（完成后其余格立即并发出图）…";
  } else {
    targets.forEach((idx) => state.renderingPanels.add(idx));
    state.renderProgressText = isSingle
      ? `正在重绘第 ${targets[0]} 格…`
      : `正在全格并发绘制（共 ${targets.length} 格）…`;
  }
  renderComic();

  const mergePanel = (updatedPanel) => {
    const idx = (state.comicResult.panels || []).findIndex((p) => p.panel_index === updatedPanel.panel_index);
    if (idx !== -1) state.comicResult.panels[idx] = updatedPanel;
  };

  let finalResult = null;
  try {
    const streamEndpoint = state.isDemoMode ? "/api/demo/comic-images/stream" : "/api/generate/comic-images/stream";
    await apiPostStream(streamEndpoint, payload, (ev) => {
      if (ev.type === "error") {
        throw new Error(ev.detail || "生图失败");
      }
      if (ev.type === "batch_started") {
        state.imageBatchId = ev.batch_id;
        state.renderingPanels.clear();
        state.waitingPanels.clear();
        if (ev.panel1_first) {
          state.renderingPanels.add(1);
          (ev.target_panel_indices || []).filter((i) => i !== 1).forEach((i) => state.waitingPanels.add(i));
        } else {
          (ev.target_panel_indices || []).forEach((i) => state.renderingPanels.add(i));
        }
        renderComic();
        return;
      }
      if (ev.type === "panel_started") {
        (ev.panel_indices || []).forEach((i) => {
          state.waitingPanels.delete(i);
          state.renderingPanels.add(i);
        });
        state.renderProgressText =
          ev.stage === "anchor"
            ? "正在绘制第 1 格定妆参考图…"
            : `正在并发绘制第 ${(ev.panel_indices || []).join("、")} 格…`;
        renderComic();
        return;
      }
      if (ev.type === "panel_done" && ev.panel) {
        state.renderingPanels.delete(ev.panel.panel_index);
        state.waitingPanels.delete(ev.panel.panel_index);
        mergePanel(ev.panel);
        const remaining = state.renderingPanels.size;
        state.renderProgressText = remaining
          ? `已出图 ${ev.completed_count}/${ev.total_count} 格 · 其余 ${remaining} 格并发绘制中…`
          : `已出图 ${ev.completed_count}/${ev.total_count} 格`;
        renderComic();
        if (state.copyResult) renderCopy();
        return;
      }
      if (ev.type === "panel_failed" && ev.panel) {
        state.renderingPanels.delete(ev.panel.panel_index);
        state.waitingPanels.delete(ev.panel.panel_index);
        mergePanel(ev.panel);
        state.renderProgressText = `已完成 ${ev.completed_count}/${ev.total_count} 格（第 ${ev.panel.panel_index} 格失败）`;
        renderComic();
        return;
      }
      if (ev.type === "stitching") {
        state.renderProgressText = "全部格数已出图，正在自动拼版条漫长图…";
        renderComic();
        return;
      }
      if (ev.type === "completed" && ev.result) {
        finalResult = ev.result;
        state.comicResult.panels = ev.result.panels;
        state.imageBatchId = ev.result.batch_id;
        state.stitchedImageUrl = ev.result.stitched_image_url;
        state.imageRenderMeta = {
          mode: ev.result.mode,
          model_used: ev.result.model_used,
          size_used: ev.result.size_used,
          quality_used: ev.result.quality_used,
          consistency_used: ev.result.consistency_used,
          succeeded_count: ev.result.succeeded_count,
          failed_count: ev.result.failed_count,
        };
      }
    });

    if (finalResult) {
      if (finalResult.failed_count > 0) {
        showToast(`已生成 ${finalResult.succeeded_count} 格，${finalResult.failed_count} 格失败（可单独重绘）`);
      } else {
        showToast(isSingle ? `第 ${targets[0]} 格成图已更新` : `已生成全部 ${finalResult.succeeded_count} 格漫画并完成拼版`);
      }
    }
  } catch (err) {
    showError("漫画生图失败", err.message);
  } finally {
    state.imageBusy = false;
    state.renderingPanels.clear();
    state.waitingPanels.clear();
    state.renderProgressText = "";
    renderComic();
    if (state.copyResult) renderCopy();
  }
}

function openLightbox(title, imgUrl, filename) {
  if (!imgUrl) return;
  $("lightbox-title").textContent = title || "漫画预览";
  $("lightbox-img").src = imgUrl;
  const dl = $("lightbox-download");
  dl.href = imgUrl;
  dl.download = filename || "comic-panel.png";
  $("image-lightbox").classList.remove("hidden");
}

function closeLightbox() {
  const modal = $("image-lightbox");
  if (!modal) return;
  modal.classList.add("hidden");
  $("lightbox-img").src = "";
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
  $("comic-consistency").textContent = (d.consistency_strategy || "").replace(/Phase\s*2\s*/gi, "生图阶段");

  $("lock-summary").innerHTML = d.character_lock
    .map(
      (l) => `<span class="lock-pill">
        <span class="avatar ${roleClass(l.role)}">${escapeHtml((l.character_name || "?").slice(0, 1))}</span>
        <span>${escapeHtml(l.character_name)}</span>
        <span class="swatches">${paletteSwatches(l.color_palette)}</span>
      </span>`
    )
    .join("");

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

  const generatedCount = d.panels.filter((p) => p.phase2_spec?.image_url).length;
  const meta = state.imageRenderMeta;
  const activeImgModel = meta?.model_used || state.imageOverride?.model || state.health?.default_image_model || "gpt-image-1";
  const activeImgSize = meta?.size_used || state.imageOverride?.size || state.health?.default_image_size || "1024x1024";
  const consistencyLabelMap = {
    reference_edit: "首格参考图联绘",
    anchor_panel: "角色锚点生成",
    prompt_anchor: "角色锚点提示词",
    prompt_anchor_fallback: "提示词锚点回退",
    offline_preview: "离线预览画板",
    static_preview: "静态预览画板",
  };
  if (state.imageBusy && state.renderProgressText) {
    $("img-render-status").textContent = state.renderProgressText;
    $("btn-render-images").textContent = "出图进行中…";
  } else if (generatedCount > 0) {
    const cLabel = consistencyLabelMap[meta?.consistency_used] || "已成图";
    $("img-render-status").textContent = `${generatedCount}/${d.panels.length} 格已成图 · ${activeImgModel} (${activeImgSize}) · ${cLabel}`;
    $("btn-render-images").textContent = "重绘全部成图";
  } else {
    $("img-render-status").textContent = `尚未出图 · 当前预设 ${activeImgModel} (${activeImgSize}) · 默认参考首格定妆图`;
    $("btn-render-images").textContent = state.isDemoMode ? "生成离线预览成图" : "生成全部漫画成图";
  }
  $("btn-render-images").disabled = state.imageBusy;
  $("btn-preview-strip").classList.toggle("hidden", !state.stitchedImageUrl);
  $("btn-download-strip").classList.toggle("hidden", !state.stitchedImageUrl);

  const page = $("comic-page");
  page.innerHTML = "";
  d.panels.forEach((p) => {
    const imgUrl = p.phase2_spec?.image_url || "";
    const isFailed = p.phase2_spec?.status === "failed";
    const isRendering = state.renderingPanels.has(p.panel_index);
    const isWaiting = state.waitingPanels.has(p.panel_index);
    const loadingHtml = isRendering
      ? `<div class="frame-loading"><span class="spinner" aria-hidden="true"></span><span>正在绘制第 ${p.panel_index} 格…</span></div>`
      : isWaiting
        ? `<div class="frame-loading is-waiting"><span>等待第 1 格定妆完成后并发绘制…</span></div>`
        : "";
    const open = state.expandedPanelPrompts.has(p.panel_index);
    const el = document.createElement("article");
    el.className = "frame";
    el.innerHTML = `
      <div class="frame-art${imgUrl ? " has-img" : ""}">
        ${
          imgUrl
            ? `<img class="frame-img" src="${escapeHtml(imgUrl)}" alt="第 ${p.panel_index} 格：${escapeHtml(p.title)}" />`
            : `<div class="frame-action">${escapeHtml(p.action_description)}</div>`
        }
        ${loadingHtml}
        <span class="frame-no">${String(p.panel_index).padStart(2, "0")}</span>
        <span class="frame-shot">${escapeHtml(p.shot_type)}</span>
      </div>
      <div class="frame-caption">${escapeHtml(p.dialogue_caption)}</div>
      <div class="frame-meta">
        <div class="frame-title-row">
          <span class="frame-title">${escapeHtml(p.title)}</span>
        </div>
        <div class="frame-tags"><span>${escapeHtml(p.hook_role)}</span><span class="emo">${escapeHtml(p.emotion)}</span></div>
        ${isFailed && p.phase2_spec?.error ? `<div class="frame-error">${escapeHtml(p.phase2_spec.error)}</div>` : ""}
        <div class="frame-bar-actions">
          <button type="button" class="btn btn-ghost btn-sm js-render-one"${state.imageBusy ? " disabled" : ""}>${imgUrl ? "重绘此格" : "生成此格"}</button>
          ${imgUrl ? `<a class="btn btn-ghost btn-sm js-download-img" href="${escapeHtml(imgUrl)}" download="panel-${p.panel_index}.png">下载原图</a>` : ""}
        </div>
        <details ${open ? "open" : ""}>
          <summary>生图 Prompt（可微调后重绘）</summary>
          <textarea class="prompt-edit">${escapeHtml(p.image_prompt)}</textarea>
          <div class="prompt-box neg">Negative: ${escapeHtml(p.negative_prompt)}</div>
          <div class="frame-actions">
            <button type="button" class="btn btn-ghost btn-sm js-copy">复制 Prompt</button>
            <button type="button" class="btn btn-ghost btn-sm js-rewrite">AI 重写脚本</button>
          </div>
        </details>
      </div>`;
    el.querySelector("details").addEventListener("toggle", (e) => {
      e.target.open ? state.expandedPanelPrompts.add(p.panel_index) : state.expandedPanelPrompts.delete(p.panel_index);
    });
    el.querySelector(".prompt-edit").addEventListener("input", (e) => {
      p.image_prompt = e.target.value;
    });
    const imgEl = el.querySelector(".frame-img");
    if (imgEl) {
      imgEl.addEventListener("click", () =>
        openLightbox(`第 ${p.panel_index} 格 · ${p.title}`, imgUrl, `panel-${p.panel_index}.png`)
      );
    }
    el.querySelector(".js-render-one").addEventListener("click", () => runComicImages([p.panel_index]));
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

  const sub = subScenarioSpec(d.crm_stage, state.crmSubScenario);
  const stageText = d.stage_label || stageSpec(d.crm_stage)?.stage_label || d.crm_stage;
  $("copy-stage-badge").textContent = stageText;
  const badge = $("strategy-modal-badge");
  if (badge) badge.textContent = `${stageText}${sub ? ` · ${sub.label}` : ""} · ${currentAudience()}`;
  renderOutputSubScenarios(d.crm_stage);
  updateRegenCopyButton(d.crm_stage);

  $("copy-rationale").textContent = d.strategy_rationale;
  $("copy-cta").innerHTML = (d.cta_framework || []).map((s) => `<li>${escapeHtml(s)}</li>`).join("");

  const nav = $("channel-nav");
  nav.innerHTML = "";
  d.channel_copies.forEach((c) => {
    const ok = c.compliance?.passed !== false;
    const b = document.createElement("button");
    b.type = "button";
    b.dataset.channelId = c.channel_id;
    b.className = "ch-item" + (c.channel_id === state.activeCopyChannelId ? " is-on" : "");
    const fmtLabel = channelSpec(c.channel_id)?.format_label || c.format_label;
    b.innerHTML = `<div class="ch-text"><span class="ch-name">${escapeHtml(c.channel_name)}</span>${
      fmtLabel ? `<span class="ch-fmt">${escapeHtml(fmtLabel)}</span>` : ""
    }</div><span class="dot ${ok ? "dot-ok" : "dot-warn"}" title="${ok ? "校验通过" : "有提醒"}"></span>`;
    b.addEventListener("click", () => {
      state.activeCopyChannelId = c.channel_id;
      state.activeVideoSegIndex = 0;
      state.activeXhsSlideIndex = 0;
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

function appIconUrl() {
  return window.__STATIC_APP_ICON__ || (state.isStaticMode ? "./tomato-icon.webp" : "/static/tomato-icon.webp");
}

function getActiveVisualStyle() {
  return state.visualStyle === "自动匹配"
    ? state.analysis?.suggested_visual_style || "全彩条漫"
    : state.visualStyle;
}

function resolveChannelPanel(item) {
  const panels = state.comicResult?.panels || [];
  const total = panels.length || state.panelCount || 4;
  let desiredIdx = state.channelPanelOverrides?.[item.channel_id];
  if (!desiredIdx) {
    if (item.channel_id === "douyin") {
      desiredIdx = item.video_segments?.[state.activeVideoSegIndex || 0]?.panel_index || (state.activeVideoSegIndex + 1);
    } else if (item.channel_id === "xiaohongshu") {
      desiredIdx = Math.min((state.activeXhsSlideIndex || 0) + 1, total);
    } else if (item.channel_id === "wechat_group") {
      const m = String(item.extra_fields?.attach_panel_tip || "").match(/第\s*(\d+)\s*格/);
      desiredIdx = m ? Number(m[1]) : total;
    } else if (item.channel_id === "in_app_modal" || item.channel_id === "chapter_end_guide") {
      desiredIdx = total;
    } else {
      desiredIdx = panels.length >= 3 ? Math.min(3, total) : 1;
    }
  }
  const safeIdx = Math.min(Math.max(Number(desiredIdx) || 1, 1), total);
  if (panels.length) {
    return panels.find((p) => Number(p.panel_index) === safeIdx) || panels[safeIdx - 1] || panels[0];
  }
  return {
    panel_index: safeIdx,
    title: item.title || "关键分镜预览",
    shot_type: "重点分镜",
    action_description: (item.body || item.cta || "").slice(0, 48),
    dialogue_caption: item.cta || "点击前往漫画分镜生成成图",
  };
}

function getPanelImageUrl(panelIndex) {
  const panels = state.comicResult?.panels;
  if (!Array.isArray(panels) || !panels.length) return "";
  const hit = panels.find((p) => Number(p.panel_index) === Number(panelIndex));
  if (hit?.phase2_spec?.image_url) return hit.phase2_spec.image_url;
  const fallback = panels[Math.min(Math.max((Number(panelIndex) || 1) - 1, 0), panels.length - 1)];
  return fallback?.phase2_spec?.image_url || "";
}

function getChannelVisualAsset(panel, fallbackCaption = "") {
  const realUrl = getPanelImageUrl(panel.panel_index);
  return {
    url: realUrl || buildStaticPanelSvgDataUrl(panel, getActiveVisualStyle(), fallbackCaption || panel.dialogue_caption || "点击前往漫画分镜生成成图"),
    isReal: Boolean(realUrl),
  };
}

const CHANNEL_EXPORT_LABEL = {
  douyin: "下载抖音竖屏封面",
  xiaohongshu: "下载小红书封面图",
  wechat_oa: "下载公众号配图",
  app_push: "下载 Push 缩略图",
  wechat_group: "下载社群配图卡",
  in_app_modal: "下载弹窗视觉头图",
  chapter_end_guide: "下载追更剧透卡",
};

function hasGeneratedComicImages() {
  return Boolean((state.comicResult?.panels || []).some((p) => p?.phase2_spec?.image_url));
}

function renderDeviceVisualBar(item) {
  const bar = $("device-visual-bar");
  const hint = $("device-visual-hint");
  const hintText = $("device-visual-hint-text");
  const picker = $("device-panel-picker");
  const exportBtn = $("btn-export-channel-img");
  if (!item || item.channel_id === "sms") {
    bar.classList.add("hidden");
    hint?.classList.add("hidden");
    return;
  }
  const panels = state.comicResult?.panels || [];
  const total = panels.length || state.panelCount || 4;
  const activePanel = resolveChannelPanel(item);
  bar.classList.remove("hidden");
  if (hint) {
    if (hasGeneratedComicImages()) {
      hint.classList.add("hidden");
    } else {
      if (hintText) {
        hintText.textContent = panels.length ? "尚未生成漫画成图" : "尚未生成视觉分镜";
      }
      hint.classList.remove("hidden");
    }
  }
  picker.innerHTML = "";
  for (let i = 1; i <= total; i += 1) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "panel-pick-btn" + (Number(activePanel.panel_index) === i ? " is-on" : "");
    btn.textContent = `第${i}格`;
    btn.addEventListener("click", () => {
      state.channelPanelOverrides[item.channel_id] = i;
      if (item.channel_id === "douyin") {
        state.activeVideoSegIndex = Math.min(i - 1, Math.max((item.video_segments || []).length - 1, 0));
      }
      if (item.channel_id === "xiaohongshu") {
        state.activeXhsSlideIndex = Math.min(i - 1, 3);
      }
      renderDevice(item);
    });
    picker.appendChild(btn);
  }
  exportBtn.textContent = CHANNEL_EXPORT_LABEL[item.channel_id] || "下载本渠道配图";
  exportBtn.onclick = () => exportChannelAssetPng(item);
}

function wrapCanvasLines(ctx, text, maxWidth) {
  const chars = Array.from(String(text || ""));
  const lines = [];
  let cur = "";
  for (const ch of chars) {
    if (ch === "\n") {
      lines.push(cur);
      cur = "";
      continue;
    }
    const test = cur + ch;
    if (ctx.measureText(test).width > maxWidth && cur) {
      lines.push(cur);
      cur = ch;
    } else {
      cur = test;
    }
  }
  if (cur) lines.push(cur);
  return lines;
}

async function exportChannelAssetPng(item) {
  const panel = resolveChannelPanel(item);
  const asset = getChannelVisualAsset(panel, panel.dialogue_caption || item.cta);
  const ratioMap = {
    xiaohongshu: [900, 1200],
    douyin: [900, 1200],
    in_app_modal: [1200, 675],
    chapter_end_guide: [1200, 675],
    wechat_oa: [1200, 675],
    app_push: [900, 900],
    wechat_group: [900, 900],
  };
  const [W, H] = ratioMap[item.channel_id] || [1080, 1080];
  try {
    const img = await new Promise((resolve, reject) => {
      const el = new Image();
      el.crossOrigin = "anonymous";
      el.onload = () => resolve(el);
      el.onerror = () => reject(new Error("加载分镜图片失败"));
      el.src = asset.url;
    });
    const canvas = document.createElement("canvas");
    canvas.width = W;
    canvas.height = H;
    const ctx = canvas.getContext("2d");

    const scale = Math.max(W / img.width, H / img.height);
    const dw = img.width * scale;
    const dh = img.height * scale;
    ctx.drawImage(img, (W - dw) / 2, (H - dh) / 2, dw, dh);

    const grad = ctx.createLinearGradient(0, H * 0.42, 0, H);
    grad.addColorStop(0, "rgba(14,15,20,0)");
    grad.addColorStop(1, "rgba(14,15,20,0.88)");
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, W, H);

    const bookTitle = state.analysis?.inferred_title || "番茄小说";
    const badgeText = `番茄小说 · ${item.channel_name}`;
    ctx.font = "600 24px 'Microsoft YaHei', sans-serif";
    const badgeW = ctx.measureText(badgeText).width + 32;
    ctx.fillStyle = "rgba(255, 90, 54, 0.94)";
    ctx.beginPath();
    ctx.roundRect(48, 44, badgeW, 44, 22);
    ctx.fill();
    ctx.fillStyle = "#ffffff";
    ctx.fillText(badgeText, 64, 74);

    const wmText = "AI辅助生成";
    ctx.font = "500 20px 'Microsoft YaHei', sans-serif";
    const wmW = ctx.measureText(wmText).width + 28;
    const wmX = W - 48 - wmW;
    ctx.fillStyle = "rgba(20, 22, 28, 0.68)";
    ctx.beginPath();
    ctx.roundRect(wmX, 48, wmW, 36, 18);
    ctx.fill();
    ctx.fillStyle = "rgba(255, 255, 255, 0.92)";
    ctx.fillText(wmText, wmX + 14, 73);

    const ex = item.extra_fields || {};
    const headline = ex.cover_line || item.title || bookTitle;
    ctx.font = `700 ${W >= 1100 ? 44 : 42}px 'Microsoft YaHei', sans-serif`;
    ctx.fillStyle = "#ffffff";
    const lines = wrapCanvasLines(ctx, headline, W - 96).slice(0, 3);
    const baseY = H - 72 - lines.length * 54;
    lines.forEach((line, idx) => {
      ctx.fillText(line, 48, baseY + idx * 54);
    });

    ctx.font = "500 24px 'Microsoft YaHei', sans-serif";
    ctx.fillStyle = "#ffd27a";
    ctx.fillText(`《${bookTitle.slice(0, 18)}》 · ${item.cta || ""}`.slice(0, 40), 48, H - 40);

    const blob = await new Promise((resolve) => canvas.toBlob(resolve, "image/png"));
    if (!blob) throw new Error("画布导出失败");
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${item.channel_id}-panel${panel.panel_index}.png`;
    a.click();
    URL.revokeObjectURL(url);
    showToast(`已导出 ${item.channel_name} 成品配图（第 ${panel.panel_index} 格）`);
  } catch (err) {
    showError("导出渠道配图失败", err.message);
  }
}

function renderDevice(item) {
  const dev = $("device");
  if (!item) {
    dev.innerHTML = "";
    $("device-visual-bar").classList.add("hidden");
    $("device-visual-hint")?.classList.add("hidden");
    return;
  }
  const t = escapeHtml(item.title);
  const b = escapeHtml(item.body);
  const tags = escapeHtml((item.hashtags || []).join(" "));
  const ex = item.extra_fields || {};
  const book = escapeHtml(state.analysis?.inferred_title || "");
  const excerpt = escapeHtml(($("novel-text").value || "").slice(0, 220));
  const pickedPanel = resolveChannelPanel(item);
  const pickedAsset = getChannelVisualAsset(pickedPanel, pickedPanel.dialogue_caption || item.cta);
  let html;

  switch (item.channel_id) {
    case "douyin": {
      const segs = Array.isArray(item.video_segments) ? item.video_segments : [];
      const activeIdx = Math.min(state.activeVideoSegIndex || 0, Math.max(segs.length - 1, 0));
      const seg = segs[activeIdx] || {
        panel_index: 1,
        time_range: ex.estimated_duration || "0-8秒",
        camera_audio: ex.bgm_style || "开场镜头",
        screen_text: ex.opening_3s_hook || item.title,
        voiceover: item.body,
      };
      const progressHtml = segs
        .map((_, idx) => `<span class="${idx < activeIdx ? "is-done" : idx === activeIdx ? "is-active" : ""}"></span>`)
        .join("");
      const frameBtnsHtml = segs
        .map(
          (s, idx) =>
            `<button type="button" class="v-frame-btn${idx === activeIdx ? " is-on" : ""}" data-seg-idx="${idx}">第${s.panel_index}镜</button>`
        )
        .join("");
      const pinText = ex.pinned_comment || ex.search_keyword || item.cta;
      const segImgUrl = getPanelImageUrl(seg.panel_index);
      html = `<div class="screen scr-video${segImgUrl ? " has-panel-img" : ""}">
        ${segImgUrl ? `<img class="v-bg-img" src="${escapeHtml(segImgUrl)}" alt="第 ${seg.panel_index} 镜画面" />` : ""}
        ${progressHtml ? `<div class="v-progress">${progressHtml}</div>` : ""}
        <div class="v-stage">
          <div class="v-stage-meta">
            <span class="v-badge">第 ${seg.panel_index} 镜 · ${escapeHtml(seg.time_range)}</span>
            <span class="v-cam" title="${escapeHtml(seg.camera_audio)}">${escapeHtml(seg.camera_audio)}</span>
          </div>
          <div class="v-screen-txt">${escapeHtml(seg.screen_text)}</div>
          ${frameBtnsHtml ? `<div class="v-frames">${frameBtnsHtml}</div>` : ""}
        </div>
        <div class="v-sub">${escapeHtml(seg.voiceover)}</div>
        <div class="v-side">
          <span class="v-act"><svg viewBox="0 0 24 24" width="20" height="20" fill="#fff"><path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z"/></svg><span>12.4w</span></span>
          <span class="v-act"><svg viewBox="0 0 24 24" width="20" height="20" fill="#fff"><path d="M20 2H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h14l4 4V4c0-1.1-.9-2-2-2zm-11 9H7V9h2v2zm4 0h-2V9h2v2zm4 0h-2V9h2v2z"/></svg><span>8392</span></span>
          <span class="v-act"><svg viewBox="0 0 24 24" width="20" height="20" fill="#fff"><path d="M12 17.27L18.18 21l-1.64-7.03L22 9.24l-7.19-.61L12 2 9.19 8.63 2 9.24l5.46 4.73L5.82 21z"/></svg><span>3240</span></span>
          <span class="v-act"><svg viewBox="0 0 24 24" width="20" height="20" fill="#fff"><path d="M14 9V5l7 7-7 7v-4.1c-5 0-8.5 1.6-11 5.1 1-5 4-10 11-11z"/></svg><span>分享</span></span>
        </div>
        <div class="v-bottom">
          <div class="v-user">@番茄漫剧社</div>
          <div class="v-text">${t}</div>
          <div class="v-tags">${tags}</div>
          ${pinText ? `<div class="v-pin">相关搜索：${escapeHtml(pinText)}</div>` : ""}
        </div>
      </div>`;
      break;
    }
    case "xiaohongshu": {
      const slideIdx = Math.min(state.activeXhsSlideIndex || 0, 3);
      const slides = [
        { tag: "图 1 · 封面大字", text: ex.cover_line || item.title },
        { tag: "图 2 · 冲突导入", text: (item.body || "").split("\n")[0] || item.title },
        { tag: "图 3 · 剧情反转", text: ex.interaction_question || (item.body || "").split("\n").slice(-1)[0] || item.cta },
        { tag: "图 4 · 搜书指路", text: item.cta || `搜《${book || "本作"}》看完整章节` },
      ];
      const activeSlide = slides[slideIdx];
      const slideImgUrl = getPanelImageUrl(slideIdx + 1);
      const dotsHtml = slides
        .map(
          (_, idx) =>
            `<button type="button" class="xhs-dot${idx === slideIdx ? " is-on" : ""}" data-slide-idx="${idx}">${idx + 1}</button>`
        )
        .join("");
      html = `<div class="screen scr-note">
        <div class="note-cover${slideImgUrl ? " has-panel-img" : ""}">
          ${slideImgUrl ? `<img class="note-cover-img" src="${escapeHtml(slideImgUrl)}" alt="小红书配图 ${slideIdx + 1}" />` : ""}
          <span class="note-slide-tag">${escapeHtml(activeSlide.tag)}</span>
          <span>${escapeHtml(activeSlide.text)}</span>
        </div>
        <div class="xhs-dots">${dotsHtml}</div>
        <div class="note-card"><div class="note-title">${t}</div><div class="note-body">${b}</div><div class="note-tags">${tags}</div></div>
      </div>`;
      break;
    }
    case "wechat_oa": {
      let oaSlotSeq = 0;
      const renderedBody = b.replace(/\[插入分镜[^\]]*\]/g, (m) => {
        oaSlotSeq += 1;
        const mNum = m.match(/\d+/);
        const panelIdx = mNum ? Number(mNum[0]) : oaSlotSeq;
        const slotImgUrl = getPanelImageUrl(panelIdx);
        if (slotImgUrl) {
          return `<div class="oa-insert-img"><img src="${escapeHtml(slotImgUrl)}" alt="${m}" /><div class="oa-insert-cap">${m}</div></div>`;
        }
        return `<div class="oa-insert">${m}</div>`;
      });
      html = `<div class="screen scr-article">
        <div class="oa-scroll">
          <div class="oa-title">${t}</div>
          <div class="oa-author">番茄小说精选 <span>今天</span></div>
          <div class="oa-body">${renderedBody}</div>
        </div>
        <div class="oa-foot"><span>${escapeHtml(ex.read_more_cta || item.cta)}</span><span>&gt;</span></div>
      </div>`;
      break;
    }
    case "app_push": {
      const pushAsset = getChannelVisualAsset(pickedPanel, pickedPanel.dialogue_caption || item.title);
      html = `<div class="screen scr-lock">
        <div class="lock-time">${nowClock()}</div>
        <div class="lock-date">${escapeHtml(ex.send_timing || "睡前阅读高峰")}</div>
        <div class="notif">
          <div class="notif-head"><img class="app-icon-sm" src="${appIconUrl()}" alt="番茄小说" />番茄小说<span>现在</span></div>
          <div class="notif-rich">
            <div class="notif-copy"><div class="notif-title">${t}</div><div class="notif-body">${b}</div></div>
            <img class="notif-thumb" data-visual-action="${pushAsset.isReal ? "zoom" : "comic"}" src="${escapeHtml(pushAsset.url)}" alt="第 ${pickedPanel.panel_index} 格 Push 缩略图" title="${pushAsset.isReal ? "点击放大分镜图" : "点击前往漫画分镜生成实图"}" />
          </div>
        </div>
      </div>`;
      break;
    }
    case "sms":
      html = `<div class="screen scr-sms">
        <div class="sms-top"><img class="sms-ava" src="${appIconUrl()}" alt="番茄小说" /><small>1069 番茄小说</small></div>
        <div class="sms-thread">
          <div class="sms-stamp">今天 ${nowClock()}</div>
          <div class="bubble">${b}</div>
          <div class="sms-count">${(item.body || "").length} / 70 字</div>
        </div>
      </div>`;
      break;
    case "wechat_group": {
      const grpImgBlock = pickedAsset.isReal
        ? `<div class="grp-msg"><div class="grp-ava">图</div><button type="button" class="grp-img-btn" data-grp-img="${escapeHtml(pickedAsset.url)}" data-grp-title="第 ${pickedPanel.panel_index} 格分镜图" title="点击放大查看"><img src="${escapeHtml(pickedAsset.url)}" alt="第 ${pickedPanel.panel_index} 格分镜图" /></button></div>`
        : `<div class="grp-msg"><div class="grp-ava">图</div><button type="button" class="grp-img-btn is-preview" data-goto-comic="1" title="点击前往漫画分镜生成成图"><img src="${pickedAsset.url}" alt="第 ${pickedPanel.panel_index} 格分镜预览图" /></button></div>`;
      html = `<div class="screen scr-group">
        <div class="grp-top">番茄书友追更群</div>
        <div class="grp-body">
          <div class="grp-msg">
            <div class="grp-ava">编</div>
            <div>
              <div class="grp-sender">群管 · 番茄小助</div>
              <div class="grp-bubble">${b}</div>
            </div>
          </div>
          ${grpImgBlock}
          <div class="grp-msg">
            <div class="grp-ava">卡</div>
            <div class="miniapp-card">
              <div class="miniapp-brand"><img class="app-icon-xs" src="${appIconUrl()}" alt="" />番茄小说小程序</div>
              <div class="miniapp-title">${t}</div>
              <div class="miniapp-desc">${escapeHtml(ex.miniapp_desc || item.cta)}</div>
            </div>
          </div>
        </div>
      </div>`;
      break;
    }
    case "in_app_modal":
      html = `<div class="screen scr-modal">
        <div class="read-text">${excerpt}</div>
        <div class="modal-shade"><div class="inapp">
          <div class="inapp-hero" data-visual-action="${pickedAsset.isReal ? "zoom" : "comic"}" title="${pickedAsset.isReal ? "点击放大分镜图" : "点击前往漫画分镜生成实图"}">
            <img src="${escapeHtml(pickedAsset.url)}" alt="第 ${pickedPanel.panel_index} 格弹窗视觉图" />
          </div>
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
        <div class="read-card">
          <div class="read-card-hero" data-visual-action="${pickedAsset.isReal ? "zoom" : "comic"}" title="${pickedAsset.isReal ? "点击放大分镜图" : "点击前往漫画分镜生成实图"}">
            <img src="${escapeHtml(pickedAsset.url)}" alt="第 ${pickedPanel.panel_index} 格下章剧透图" />
            <span class="read-hero-tag">下章名场面 · 第 ${pickedPanel.panel_index} 格</span>
          </div>
          <div class="read-card-title">${t}</div><div class="read-card-body">${b}</div>
          <div class="read-cta">${escapeHtml(ex.action_prompt || item.cta)}</div>
        </div>
      </div>`;
      break;
    default:
      html = `<div class="screen scr-feed"><div class="feed-card">
        <div class="feed-head"><img class="feed-ava" src="${appIconUrl()}" alt="番茄小说" /><div><b>番茄推书官</b><small>刚刚 · 来自 ${book ? `《${book}》推文` : "推文"}</small></div></div>
        <div class="feed-title">${t}</div><div class="feed-body">${b}</div><div class="feed-tags">${tags}</div>
      </div></div>`;
  }
  dev.innerHTML = html;

  dev.querySelectorAll(".v-frame-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.activeVideoSegIndex = Number(btn.dataset.segIdx || 0);
      renderDevice(item);
      document.querySelectorAll(".tl-card").forEach((card) => {
        card.classList.toggle("is-active", Number(card.dataset.segIdx) === state.activeVideoSegIndex);
      });
    });
  });

  dev.querySelectorAll(".xhs-dot").forEach((dot) => {
    dot.addEventListener("click", () => {
      state.activeXhsSlideIndex = Number(dot.dataset.slideIdx || 0);
      renderDevice(item);
    });
  });

  dev.querySelectorAll(".grp-img-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      if (btn.dataset.grpImg) {
        openLightbox(btn.dataset.grpTitle || "分镜配图", btn.dataset.grpImg, "group-panel.png");
      } else if (btn.dataset.gotoComic) {
        setPlanPane("comic");
        goTo("plan");
      }
    });
  });

  dev.querySelectorAll("[data-visual-action]").forEach((el) => {
    el.addEventListener("click", () => {
      if (el.dataset.visualAction === "zoom" && pickedAsset.isReal) {
        openLightbox(`${item.channel_name} · 第 ${pickedPanel.panel_index} 格配图`, pickedAsset.url, `${item.channel_id}-panel.png`);
      } else {
        setPlanPane("comic");
        goTo("plan");
      }
    });
  });

  renderDeviceVisualBar(item);
}

function buildVerdictState(item) {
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

  if (comp.passed) {
    return {
      cls: "verdict ok",
      html: `${ICON_OK}<span>字数与规范校验通过</span><span class="verdict-counts">${countHtml}</span>`,
    };
  }
  return {
    cls: "verdict warn",
    html: `${ICON_WARN}<span>${escapeHtml(comp.warnings.join("；"))}</span><span class="verdict-counts">${countHtml}</span>`,
  };
}

function refreshCopyVerdictAndDot(item) {
  item.compliance = validateCopyLocally(item, getOfferIncentive());
  const nextV = buildVerdictState(item);
  const verdictEl = $("copy-verdict");
  verdictEl.className = nextV.cls;
  verdictEl.innerHTML = nextV.html;
  const dot = document.querySelector(`.ch-item[data-channel-id="${item.channel_id}"] .dot`);
  if (dot) {
    dot.className = `dot ${item.compliance.passed ? "dot-ok" : "dot-warn"}`;
    dot.title = item.compliance.passed ? "校验通过" : "有提醒";
  }
}

function renderCopyFields(item) {
  const box = $("copy-fields");
  if (!item) {
    box.innerHTML = "";
    return;
  }
  const v = buildVerdictState(item);
  const extras = Object.entries(item.extra_fields || {});
  const isVideoTimeline = item.channel_id === "douyin" && Array.isArray(item.video_segments) && item.video_segments.length;
  const activeSegIdx = Math.min(state.activeVideoSegIndex || 0, Math.max((item.video_segments || []).length - 1, 0));

  const mainEditorHtml = isVideoTimeline
    ? `<div class="field-card">
        <div class="field-card-head"><span class="setting-label">视频标题 / 发布文案</span><button type="button" class="copy-btn" data-copy="title">${ICON_COPY}复制</button></div>
        <input type="text" id="copy-edit-title" class="field-edit field-edit-title" value="${escapeHtml(item.title)}" />
      </div>
      <div class="field-card">
        <div class="field-card-head"><span class="setting-label">分镜时间轴口播脚本（点按可联动左侧播放器）</span><button type="button" class="copy-btn" data-copy="body">${ICON_COPY}复制口播</button></div>
        <div class="timeline-list">
          ${item.video_segments
            .map(
              (seg, idx) => `<div class="tl-card${idx === activeSegIdx ? " is-active" : ""}" data-seg-idx="${idx}">
                <div class="tl-head">
                  <span class="tl-idx">第 ${seg.panel_index} 镜 · ${escapeHtml(seg.time_range)}</span>
                  <span class="tl-cam">${escapeHtml(seg.camera_audio)}</span>
                </div>
                <div class="tl-row">
                  <span class="tl-lbl">花字</span>
                  <input type="text" class="tl-input" data-seg-idx="${idx}" data-field="screen_text" value="${escapeHtml(seg.screen_text)}" />
                </div>
                <div class="tl-row is-top">
                  <span class="tl-lbl">口播</span>
                  <textarea class="tl-input tl-vo" data-seg-idx="${idx}" data-field="voiceover">${escapeHtml(seg.voiceover)}</textarea>
                </div>
              </div>`
            )
            .join("")}
        </div>
        ${item.hashtags?.length ? `<div class="hashtags">${item.hashtags.map((h) => `<span>${escapeHtml(h)}</span>`).join("")}</div>` : ""}
      </div>`
    : `<div class="field-card">
        <div class="field-card-head"><span class="setting-label">标题</span><button type="button" class="copy-btn" data-copy="title">${ICON_COPY}复制</button></div>
        <input type="text" id="copy-edit-title" class="field-edit field-edit-title" value="${escapeHtml(item.title)}" />
      </div>
      <div class="field-card">
        <div class="field-card-head"><span class="setting-label">正文</span><button type="button" class="copy-btn" data-copy="body">${ICON_COPY}复制</button></div>
        <textarea id="copy-edit-body" class="field-edit field-edit-body">${escapeHtml(item.body)}</textarea>
        ${item.hashtags?.length ? `<div class="hashtags">${item.hashtags.map((h) => `<span>${escapeHtml(h)}</span>`).join("")}</div>` : ""}
      </div>`;

  box.innerHTML = `
    <div id="copy-verdict" class="${v.cls}">${v.html}</div>
    ${mainEditorHtml}
    <div class="field-card">
      <div class="field-card-head"><span class="setting-label">行动引导 CTA</span><button type="button" class="copy-btn" data-copy="all">${ICON_COPY}复制整条</button></div>
      <div class="field-card-text">${escapeHtml(item.cta)}</div>
    </div>
    ${extras.length ? `<div class="extras">${extras.map(([k, val]) => `<div class="extra"><b>${escapeHtml(EXTRA_LABELS[k] || k)}</b>${escapeHtml(val)}</div>`).join("")}</div>` : ""}`;

  $("copy-edit-title").addEventListener("input", () => {
    item.title = $("copy-edit-title").value;
    refreshCopyVerdictAndDot(item);
    renderDevice(item);
  });

  if (isVideoTimeline) {
    box.querySelectorAll(".tl-card").forEach((card) => {
      card.addEventListener("click", (e) => {
        if (e.target.closest(".tl-input")) return;
        const segIdx = Number(card.dataset.segIdx || 0);
        if (state.activeVideoSegIndex !== segIdx) {
          state.activeVideoSegIndex = segIdx;
          box.querySelectorAll(".tl-card").forEach((c) => {
            c.classList.toggle("is-active", Number(c.dataset.segIdx) === segIdx);
          });
          renderDevice(item);
        }
      });
    });

    box.querySelectorAll(".tl-input").forEach((inputEl) => {
      inputEl.addEventListener("focus", () => {
        const segIdx = Number(inputEl.dataset.segIdx || 0);
        if (state.activeVideoSegIndex !== segIdx) {
          state.activeVideoSegIndex = segIdx;
          box.querySelectorAll(".tl-card").forEach((c) => {
            c.classList.toggle("is-active", Number(c.dataset.segIdx) === segIdx);
          });
          renderDevice(item);
        }
      });
      inputEl.addEventListener("input", () => {
        const segIdx = Number(inputEl.dataset.segIdx || 0);
        const field = inputEl.dataset.field;
        const seg = item.video_segments[segIdx];
        if (!seg || !field) return;
        seg[field] = inputEl.value;
        item.body = item.video_segments.map((s) => s.voiceover).join("\n");
        state.activeVideoSegIndex = segIdx;
        refreshCopyVerdictAndDot(item);
        renderDevice(item);
      });
    });
  } else {
    $("copy-edit-body").addEventListener("input", () => {
      item.body = $("copy-edit-body").value;
      refreshCopyVerdictAndDot(item);
      renderDevice(item);
    });
  }

  box.querySelectorAll(".copy-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const k = btn.dataset.copy;
      if (k === "title") copyText(item.title, "标题");
      else if (k === "body") {
        const bodyText = isVideoTimeline
          ? item.video_segments.map((s) => `[${s.time_range}] (${s.screen_text}) ${s.voiceover}`).join("\n")
          : item.body;
        copyText(bodyText, isVideoTimeline ? "口播脚本" : "正文");
      } else {
        const segLines = isVideoTimeline
          ? item.video_segments.map((s) => `- 第${s.panel_index}镜 ${s.time_range} | ${s.screen_text} | ${s.voiceover}`).join("\n")
          : item.body;
        const full = [item.title, "", segLines, "", `CTA：${item.cta}`, (item.hashtags || []).join(" ")].filter(Boolean).join("\n");
        copyText(full, `${item.channel_name}整条内容`);
      }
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

function blobToDataUrl(blob) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result || ""));
    reader.onerror = () => reject(reader.error || new Error("读取文件失败"));
    reader.readAsDataURL(blob);
  });
}

async function urlToDataUrl(url) {
  if (!url || String(url).startsWith("data:")) return url || "";
  const res = await fetch(url);
  if (!res.ok) throw new Error(`加载资源失败：${url}`);
  return blobToDataUrl(await res.blob());
}

function escapeInlineScript(js) {
  return String(js || "").replace(/<\/script>/gi, "<\\/script>");
}

async function exportShareHtml() {
  if (!state.comicResult && !state.copyResult) {
    showToast("请先生成分镜或渠道内容后再导出");
    return;
  }
  setBusy("正在打包单文件 HTML（含已生成图片）");
  try {
    const comicClone = state.comicResult ? structuredClone(state.comicResult) : null;
    if (comicClone?.panels?.length) {
      for (const p of comicClone.panels) {
        if (p.phase2_spec?.image_url) {
          p.phase2_spec.image_url = await urlToDataUrl(p.phase2_spec.image_url);
        }
      }
    }
    const stitchedDataUrl = state.stitchedImageUrl ? await urlToDataUrl(state.stitchedImageUrl) : null;

    let rawHtml;
    let cssText;
    let appJs;
    let iconDataUrl;

    if (state.isStaticMode && document.querySelector("style") && !document.querySelector('link[href="./styles.css"]')) {
      cssText = document.querySelector("style").textContent || "";
      iconDataUrl = appIconUrl();
      const inlineScripts = Array.from(document.querySelectorAll("script"));
      appJs = inlineScripts[inlineScripts.length - 1]?.textContent || "";
      rawHtml = await (await fetch(location.href)).text();
    } else {
      const base = state.isStaticMode ? "." : "/static";
      const htmlUrl = state.isStaticMode ? "./index.html" : "/";
      const [htmlRes, cssRes, jsRes, iconRes] = await Promise.all([
        fetch(htmlUrl),
        fetch(`${base}/styles.css`),
        fetch(`${base}/app.js`),
        urlToDataUrl(`${base}/tomato-icon.webp`),
      ]);
      rawHtml = await htmlRes.text();
      cssText = await cssRes.text();
      appJs = await jsRes.text();
      iconDataUrl = iconRes;
    }

    const staticData = window.__STATIC_SHARE_DATA__ || {
      metadata: state.metadata,
      analyses: {},
      comics: {},
      copies: {},
    };
    const snapshot = {
      novelTitle: $("novel-title").value,
      novelText: $("novel-text").value,
      targetAudience: $("audience-select").value,
      offerValue: $("offer-select").value,
      offerCustom: $("offer-custom").value,
      crmStage: state.crmStage,
      crmSubScenario: state.crmSubScenario,
      visualStyle: state.visualStyle,
      panelCount: state.panelCount,
      channelPanelOverrides: state.channelPanelOverrides,
      analysis: state.analysis,
      comicResult: comicClone,
      copyResult: state.copyResult,
      copyCache: state.copyCache,
      stitchedImageUrl: stitchedDataUrl,
      imageRenderMeta: state.imageRenderMeta,
      planPane: state.planPane,
      activeView: state.view,
      activeCopyChannelId: state.activeCopyChannelId,
    };
    const inlineScript = [
      `window.__STATIC_APP_ICON__ = ${JSON.stringify(iconDataUrl)};`,
      `window.__STATIC_SHARE_DATA__ = ${escapeInlineScript(JSON.stringify(staticData))};`,
      `window.__INITIAL_SHARE_SNAPSHOT__ = ${escapeInlineScript(JSON.stringify(snapshot))};`,
      escapeInlineScript(appJs),
    ].join("\n");

    const bundledHtml = rawHtml
      .replace(/<link rel="stylesheet" href="(?:\/static|\.)\/styles\.css" \/>/, `<style>\n${cssText}\n</style>`)
      .replaceAll("/static/tomato-icon.webp", iconDataUrl)
      .replaceAll("./tomato-icon.webp", iconDataUrl)
      .replace(/<script src="(?:\.\/static_data\.js|\/static\/app\.js)"><\/script>(?:\s*<script src="\.\/app\.js"><\/script>)?/, `<script>\n${inlineScript}\n</script>`);

    const safeTitle = ($("novel-title").value.trim() || state.analysis?.inferred_title || "tomato-crm-share").replace(/[\\/:*?"<>|]/g, "_").slice(0, 24);
    download(`${safeTitle}-分享页.html`, bundledHtml, "text/html;charset=utf-8");
    showToast("已导出单文件 HTML（含当前图片与文案）");
  } catch (err) {
    showError("导出 HTML 失败", err.message);
  } finally {
    setBusy(null);
  }
}

function exportComic() {
  if (!state.comicResult) return;
  download(`storyboard-${Date.now()}.json`, JSON.stringify(state.comicResult, null, 2), "application/json");
  showToast("已导出分镜 JSON");
}

function exportCopy() {
  const r = state.copyResult;
  if (!r) return;
  const lines = [`# 渠道内容 · ${r.stage_label}`, "", `- 模式：${r.mode}`, `- 模型：${r.model_used}`, `- 策略：${r.strategy_rationale}`, ""];
  r.channel_copies.forEach((c) => {
    const label = c.format_label ? `${c.channel_name}（${c.format_label}）` : c.channel_name;
    lines.push(`## ${label}`, `**标题**：${c.title}`, "");
    if (Array.isArray(c.video_segments) && c.video_segments.length) {
      lines.push("| 镜号 | 时长 | 镜头与音效 | 画面花字 | 口播/旁白 |", "| :--- | :--- | :--- | :--- | :--- |");
      c.video_segments.forEach((s) => {
        lines.push(`| 第${s.panel_index}镜 | ${s.time_range} | ${s.camera_audio} | ${s.screen_text} | ${s.voiceover} |`);
      });
      lines.push("");
    } else {
      lines.push(c.body, "");
    }
    lines.push(`**CTA**：${c.cta}`);
    if (c.hashtags?.length) lines.push(`**标签**：${c.hashtags.join(" ")}`);
    lines.push("");
  });
  download(`crm-copy-${r.crm_stage}-${Date.now()}.md`, lines.join("\n"), "text/markdown");
  showToast("已导出 Markdown");
}

/* ---------- Config modal ---------- */
function setCfgTab(tab) {
  state.activeCfgTab = tab === "image" ? "image" : "llm";
  document.querySelectorAll(".cfg-tab").forEach((btn) => {
    const active = btn.dataset.cfgTab === state.activeCfgTab;
    btn.classList.toggle("is-on", active);
    btn.setAttribute("aria-selected", String(active));
  });
  $("cfg-pane-llm").classList.toggle("hidden", state.activeCfgTab !== "llm");
  $("cfg-pane-image").classList.toggle("hidden", state.activeCfgTab !== "image");
  $("cfg-test-result").classList.add("hidden");
}

function openStrategyModal() {
  $("strategy-modal")?.classList.remove("hidden");
}

function closeStrategyModal() {
  $("strategy-modal")?.classList.add("hidden");
}

function openConfig() {
  $("cfg-base-url").value = state.llmOverride?.base_url || state.health?.default_base_url || "";
  $("cfg-model").value = state.llmOverride?.model || state.health?.default_model || "";
  $("cfg-api-key").value = state.llmOverride?.api_key || "";
  $("cfg-img-base-url").value = state.imageOverride?.base_url || state.health?.default_image_base_url || "";
  $("cfg-img-model").value = state.imageOverride?.model || state.health?.default_image_model || "";
  $("cfg-img-api-key").value = state.imageOverride?.api_key || "";
  $("cfg-img-size").value = state.imageOverride?.size || state.health?.default_image_size || "1024x1024";
  $("cfg-img-quality").value = state.imageOverride?.quality || state.health?.default_image_quality || "medium";
  setCfgTab(state.activeCfgTab || "llm");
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

function readImageConfig() {
  return {
    base_url: $("cfg-img-base-url").value.trim(),
    model: $("cfg-img-model").value.trim(),
    api_key: $("cfg-img-api-key").value.trim(),
    size: $("cfg-img-size").value,
    quality: $("cfg-img-quality").value,
  };
}

async function testConfig() {
  const box = $("cfg-test-result");
  box.className = "cfg-result pending";
  box.textContent = "正在测试连接…";
  try {
    if (state.activeCfgTab === "image") {
      const cfg = readImageConfig();
      const res = await apiPost("/api/image/config/test", {
        image_override: {
          base_url: cfg.base_url || null,
          model: cfg.model || null,
          api_key: cfg.api_key || null,
          size: cfg.size || null,
          quality: cfg.quality || null,
        },
      });
      box.className = "cfg-result ok";
      box.textContent = `生图接口连通：${res.reply}`;
      return;
    }
    const cfg = readConfig();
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

function bindToggle(btnId, panelId, openLabel, closedLabel) {
  const btn = $(btnId);
  const panel = $(panelId);
  if (!btn || !panel) return;
  btn.addEventListener("click", () => {
    const willOpen = panel.classList.contains("hidden");
    panel.classList.toggle("hidden", !willOpen);
    btn.setAttribute("aria-expanded", String(willOpen));
    btn.textContent = willOpen ? openLabel : closedLabel;
  });
}

/* ---------- Init ---------- */
async function init() {
  if (window.__STATIC_SHARE_DATA__) {
    state.isStaticMode = true;
    state.health = { status: "static", llm_configured: false, default_model: "演示模式" };
    state.metadata = window.__STATIC_SHARE_DATA__.metadata;
    updateModeChip("mock_preview");
    $("btn-analyze-demo").classList.add("hidden");
    const modalNote = $("cfg-llm-note");
    if (modalNote) {
      modalNote.innerHTML =
        "当前为纯前端演示模式，已内置三篇小说与三阶段渠道文案。如需接入真实大模型 API，请在本地运行 <code>python run.py</code>。";
    }
  } else {
    try {
      const [h, m] = await Promise.all([fetch("/api/health"), fetch("/api/metadata")]);
      state.health = await h.json();
      state.metadata = await m.json();
    } catch {
      showError("初始化失败", "无法连接后端服务，请确认 FastAPI 已启动。");
      return;
    }
  }

  refreshLLMStatus();
  selectStage("acquisition");
  const first = state.metadata?.sample_novels?.[0];
  if (first) fillSample(first);
  else renderSampleTabs();
  refreshStepper();

  if (window.__INITIAL_SHARE_SNAPSHOT__) {
    const snap = window.__INITIAL_SHARE_SNAPSHOT__;
    if (snap.novelTitle != null) $("novel-title").value = snap.novelTitle;
    if (snap.novelText != null) $("novel-text").value = snap.novelText;
    if (snap.targetAudience) $("audience-select").value = snap.targetAudience;
    if (snap.offerValue) $("offer-select").value = snap.offerValue;
    if (snap.offerCustom) $("offer-custom").value = snap.offerCustom;
    $("offer-custom").classList.toggle("hidden", $("offer-select").value !== "custom");
    updateCharCount();
    if (snap.crmSubScenario) state.crmSubScenario = snap.crmSubScenario;
    if (snap.crmStage) selectStage(snap.crmStage);
    if (snap.channelPanelOverrides) state.channelPanelOverrides = snap.channelPanelOverrides;
    if (snap.visualStyle) state.visualStyle = snap.visualStyle;
    if (snap.panelCount) state.panelCount = snap.panelCount;
    if (snap.analysis) {
      state.analysis = snap.analysis;
      state.selectedClimaxIds = new Set((snap.analysis.climaxes || []).filter((c) => c.recommended_for_stage).map((c) => c.id));
      state.selectedHookId = snap.analysis.hook_plans?.[0]?.id || null;
      renderPlan();
    }
    if (snap.imageRenderMeta) state.imageRenderMeta = snap.imageRenderMeta;
    if (snap.stitchedImageUrl) state.stitchedImageUrl = snap.stitchedImageUrl;
    if (snap.comicResult) {
      state.comicResult = snap.comicResult;
      renderComic();
      setTrackDot("comic", "ok");
    }
    if (snap.copyCache) state.copyCache = snap.copyCache;
    if (snap.copyResult) {
      state.copyResult = snap.copyResult;
      const key = copyCacheKey(snap.copyResult.crm_stage, state.crmSubScenario || stageSpec(snap.copyResult.crm_stage)?.sub_scenarios?.[0]?.scenario_id, currentAudience());
      if (!state.copyCache[key]) state.copyCache[key] = snap.copyResult;
      state.activeCopyChannelId = snap.activeCopyChannelId || snap.copyResult.channel_copies?.[0]?.channel_id || null;
      renderCopy();
      setTrackDot("copy", "ok");
    }
    if (snap.planPane) setPlanPane(snap.planPane);
    if (snap.copyResult) {
      goTo(snap.activeView === "plan" ? "plan" : "output");
    } else if (snap.comicResult) {
      setPlanPane("comic");
      goTo("plan");
    }
    refreshStepper();
  }

  $("novel-text").addEventListener("input", () => {
    updateCharCount();
    if (state.activeSampleId) {
      state.activeSampleId = null;
      renderSampleTabs();
    }
  });
  $("btn-clear-text").addEventListener("click", () => {
    $("novel-title").value = "";
    $("novel-text").value = "";
    state.activeSampleId = null;
    renderSampleTabs();
    updateCharCount();
    $("novel-text").focus();
  });
  $("offer-select").addEventListener("change", (e) => {
    const customBox = $("offer-custom");
    const isCustom = e.target.value === "custom";
    customBox.classList.toggle("hidden", !isCustom);
    if (isCustom) customBox.focus();
  });
  $("audience-select")?.addEventListener("change", () => {
    const stageId = state.copyResult?.crm_stage || state.crmStage;
    const aud = currentAudience();
    const cached = state.copyCache[copyCacheKey(stageId, state.crmSubScenario, aud)];
    if (cached) {
      state.copyResult = cached;
      const keepChannel = cached.channel_copies?.some((c) => c.channel_id === state.activeCopyChannelId);
      if (!keepChannel) state.activeCopyChannelId = cached.channel_copies?.[0]?.channel_id || null;
      renderCopy();
      showToast(`已切换至「${aud}」`);
    } else if (state.copyResult) {
      renderOutputSubScenarios(stageId);
      updateRegenCopyButton(stageId);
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
  document.querySelectorAll(".plan-tab").forEach((b) => b.addEventListener("click", () => setPlanPane(b.dataset.planPane)));

  $("btn-analyze-live").addEventListener("click", () => runAnalyze(false));
  $("btn-analyze-demo").addEventListener("click", () => {
    closeConfig();
    runAnalyze(true);
  });
  bindToggle("btn-toggle-journey-detail", "journey-detail", "收起说明", "策略说明");
  bindToggle("btn-toggle-hook-fit", "hook-fit", "收起依据", "策略依据");
  bindToggle("btn-toggle-locks", "lock-drawer", "收起设定", "展开细节与锚点");
  $("btn-open-strategy")?.addEventListener("click", openStrategyModal);
  $("close-strategy-btn")?.addEventListener("click", closeStrategyModal);
  $("strategy-modal")?.addEventListener("click", (e) => {
    if (e.target.id === "strategy-modal") closeStrategyModal();
  });
  $("btn-run-comic-only").addEventListener("click", () => runTracks(true, false));
  $("btn-run-copy-only").addEventListener("click", () => runTracks(false, true));
  $("btn-run-copy-from-comic")?.addEventListener("click", () => runTracks(false, true));
  $("btn-back-to-strategy")?.addEventListener("click", () => {
    setPlanPane("strategy");
    window.scrollTo({ top: 0, behavior: "smooth" });
  });
  $("btn-goto-comic-from-output")?.addEventListener("click", () => {
    setPlanPane("comic");
    goTo("plan");
  });
  $("btn-hint-goto-comic")?.addEventListener("click", () => {
    setPlanPane("comic");
    goTo("plan");
  });
  $("btn-regen-comic").addEventListener("click", () => {
    if (!state.comicBusy) runComic();
  });
  $("btn-regen-copy").addEventListener("click", () => {
    if (!state.copyBusy) runCopy(state.copyResult?.crm_stage || state.crmStage);
  });
  $("btn-export-comic").addEventListener("click", exportComic);
  $("btn-export-copy").addEventListener("click", exportCopy);
  $("btn-export-html").addEventListener("click", exportShareHtml);
  $("btn-render-images").addEventListener("click", () => runComicImages(null));
  $("btn-preview-strip").addEventListener("click", () => {
    if (state.stitchedImageUrl) {
      openLightbox(`${state.comicResult?.comic_title || "条漫"} · 拼版长图`, state.stitchedImageUrl, "comic-strip.png");
    }
  });
  $("btn-download-strip").addEventListener("click", () => {
    if (!state.stitchedImageUrl) return;
    const a = document.createElement("a");
    a.href = state.stitchedImageUrl;
    a.download = `comic-strip-${Date.now()}.png`;
    a.click();
  });
  $("close-lightbox-btn").addEventListener("click", closeLightbox);
  $("image-lightbox").addEventListener("click", (e) => {
    if (e.target.id === "image-lightbox") closeLightbox();
  });

  $("open-config-btn").addEventListener("click", openConfig);
  $("close-config-btn").addEventListener("click", closeConfig);
  $("config-modal").addEventListener("click", (e) => {
    if (e.target.id === "config-modal") closeConfig();
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      closeConfig();
      closeLightbox();
      closeStrategyModal();
    }
  });
  $("error-open-config").addEventListener("click", openConfig);
  $("error-use-demo").addEventListener("click", () => {
    hideError();
    goTo("source");
    runAnalyze(true);
  });
  $("error-close").addEventListener("click", hideError);
  document.querySelectorAll(".cfg-tab").forEach((b) =>
    b.addEventListener("click", () => setCfgTab(b.dataset.cfgTab))
  );
  document.querySelectorAll(".preset").forEach((b) =>
    b.addEventListener("click", () => {
      if (b.dataset.target === "image") {
        $("cfg-img-base-url").value = b.dataset.url;
        $("cfg-img-model").value = b.dataset.model;
      } else {
        $("cfg-base-url").value = b.dataset.url;
        $("cfg-model").value = b.dataset.model;
      }
    })
  );
  $("btn-test-cfg").addEventListener("click", testConfig);
  $("btn-save-cfg").addEventListener("click", () => {
    saveStoredConfig(readConfig());
    saveStoredImageConfig(readImageConfig());
    refreshLLMStatus();
    closeConfig();
    showToast("已保存到当前标签页");
  });
  $("btn-clear-cfg").addEventListener("click", () => {
    saveStoredConfig({ base_url: "", model: "", api_key: "" });
    saveStoredImageConfig({ base_url: "", model: "", api_key: "", size: "", quality: "" });
    refreshLLMStatus();
    closeConfig();
    showToast("已清空，改用服务端 .env");
  });
}

document.addEventListener("DOMContentLoaded", init);
