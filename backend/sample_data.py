"""Built-in sample novels and explicit offline preview fixtures (never used to spoof live LLM calls)."""

from __future__ import annotations

from typing import Any, Dict, List

from backend.crm_rules import (
    AudienceProfile,
    CHANNEL_SPECS,
    estimate_video_duration,
    get_audience_profile,
    get_stage_spec,
    get_sub_scenario,
    is_no_offer,
    resolve_channels,
    validate_channel_copy,
)
from backend.schemas import (
    AnalyzeResponse,
    ChannelCopyItem,
    CharacterProfile,
    CharacterVisualLock,
    ClimaxCandidate,
    ComplianceReport,
    GenerateComicRequest,
    GenerateComicResponse,
    GenerateCopyRequest,
    GenerateCopyResponse,
    HookPlan,
    NovelInputRequest,
    Phase2ImageSlot,
    StoryboardPanel,
    VideoSegment,
)

SAMPLE_NOVELS: List[Dict[str, Any]] = [
    {
        "id": "rebirth_ancient",
        "label": "样章一",
        "title": "嫡女重生：退婚那日，摄政王在门外等我",
        "target_audience": "18-30 女性",
        "visual_style": "自动匹配",
        "text": (
            "红烛燃到第三寸，苏锦宁醒了。\n\n"
            "眼前是满堂刺眼的喜红。上一世，她就是穿着这件金线绣凤的嫁衣，在拜堂前一刻，"
            "被庶妹苏锦月亲手递来的一盏安神合卺茶毒哑了嗓子、毁了清白，连同侯府满门被扣上通敌罪名。\n\n"
            "珠帘轻响，苏锦月端着白瓷茶盏莲步走来，眼眶微红，笑得像一朵无害的白莲：\n"
            "“姐姐今日大喜，世子爷在正厅候着呢。只是姐姐昨夜受了惊，快喝了这盏安神茶再出去吧。”\n\n"
            "前世，她信了这一声姐姐。今生，苏锦宁看着茶汤浮沫上那一丝几乎不可察的碧色，唇角缓缓勾起冷笑。\n"
            "她没有接茶，反而抬手将桌面那纸签了她名字的婚书直接扯成两半，迎着满厅宾客愕然的目光，清声开口：\n"
            "“这茶我喝不下，这门婚事，侯府也高攀不起。”\n\n"
            "苏锦月脸色瞬间惨白，失声尖叫：“姐姐疯了不成！今天可是与顾世子定亲的日子，你退了婚，全京城谁还敢要你！”\n"
            "话音未落，正厅朱漆大门被人从外缓缓推开。漫天风雪被玄色大氅卷入暖阁，众人屏息退避。\n"
            "那位传闻中冷酷无情、手握半壁江山的摄政王裴砚立在门廊逆光里，修长骨节分明的手缓缓摘下沾雪的狐裘披风，低沉嗓音落进死寂的大堂：\n"
            "“顾家不要的，本王来娶。”"
        ),
    },
    {
        "id": "urban_quant",
        "label": "样章二",
        "title": "实习生退场那天，整个投行跪求我签字",
        "target_audience": "18-30 男性",
        "visual_style": "自动匹配",
        "text": (
            "周五晚十点半，陆氏投行三十八楼会议室灯火通明。\n\n"
            "部门总监周明远把一叠打印好的量化风控模型拍在长桌上，当着二十多位合伙人的面，"
            "指向最末座的实习生林舟：“留用名单已经定了，林舟，你的底层代码稳定性不过关，明天把门禁卡交到行政。”\n\n"
            "全场静了一瞬。坐在周明远身侧的实习生赵凯低头掩住笑意——那套能把交易延迟压进 3 毫秒的核心回测模型，"
            "明明是林舟熬了三个通宵写出来的，周明远昨晚让他把代码署名改成了赵凯。\n\n"
            "林舟没有争辩，只是平静地合上笔记本，从西装口袋里摸出工牌放在桌面，随后在离职交接单上签完字。\n"
            "“周总监，核心风控模块里有一条授权校验密钥，是我个人名义向交易所申请的沙盒测试凭证。我的离职手续生效后，它会在十秒后自动解绑。”\n\n"
            "周明远嗤笑一声：“少拿实习生那点权限吓唬人，赵凯早就接管全套架构了。”\n\n"
            "话音刚落，会议室大屏上的实时风控监控图骤然变成刺眼的猩红，三台核心撮合服务器同时响起尖锐蜂鸣——\n"
            "“警告！底层流控权重丢失，跨境套利敞口正在扩大！”\n"
            "赵凯双手在键盘上疯狂敲击，额头冷汗直冒却一行报错都定位不到。\n\n"
            "就在周明远脸色铁青想拦住林舟时，会议室磨砂玻璃门被推开，向来只出现在财经头条的对家顶级私募掌门人沈知行，"
            "亲自拿着一份年薪千万的正式合约站在门口，冲林舟微微颔首：\n"
            "“林工，车在楼下，我们的风控台等你签字。”"
        ),
    },
    {
        "id": "suspense_404",
        "label": "样章三",
        "title": "第404号病历：医生，昨天那个病人是你自己",
        "target_audience": "25-40 女性",
        "visual_style": "自动匹配",
        "text": (
            "凌晨两点四十分，安宁心理医院三楼值班室只亮着一盏冷白台灯。\n\n"
            "心理医生陈默翻开今晚刚收治的失忆患者档案——编号 404，送来时全身湿透，手里死死攥着半张烧焦的拍立得照片。\n"
            "让他脊背发凉的是，病人在评估表背面用红笔画满了一串扭曲的钟表符号，每一个指针都停在 3 点 15 分。\n\n"
            "这个标记，陈默绝不会认错。三年前妹妹陈溪在暴雨夜失踪前，最后一本日记的扉页上画着一模一样的钟表。\n\n"
            "陈默猛地抓起手电冲向 404 号单人病房。隔着观察窗往里看，病床上的被褥叠得整整齐齐，里面空无一人，"
            "只有白色瓷砖墙上用指甲刻着一行新鲜的字：\n"
            "“别信白天的院长，他在抹掉你的记忆。”\n\n"
            "陈默心脏骤停，转身冲进监控室调取走廊凌晨一点到两点半的录像。画面里根本没有别人推门进来。\n"
            "屏幕角落的时间跳到 02:18，镜头清清楚楚拍到——穿着白大褂的陈默自己走进了 404 病房，"
            "并在五分钟后，换上蓝白病号服走出来，把那张烧焦的照片塞进了值班室门缝。\n\n"
            "监控室门外突然响起轻缓的脚步声，值班护士站在门外，隔着玻璃用一种悲悯又陌生的眼神看着他，轻声问：\n"
            "“404 号，你怎么又跑到医生值班室来了？该吃今晚的镇静剂了。”"
        ),
    },
]


def build_mock_analysis(req: NovelInputRequest) -> AnalyzeResponse:
    """Return a rich offline Stage 1 analysis fixture explicitly tagged as mock_preview."""
    stage_spec = get_stage_spec(req.crm_stage)
    sub_scenario = get_sub_scenario(req.crm_stage, req.crm_sub_scenario)
    inferred_title = req.novel_title or "嫡女重生：退婚那日，摄政王在门外等我"

    if "陈默" in req.novel_text:
        inferred_title = req.novel_title or "第404号病历：医生，昨天那个病人是你自己"
        return AnalyzeResponse(
            mode="mock_preview",
            model_used="offline-preview-fixture",
            crm_stage=req.crm_stage,
            inferred_title=inferred_title,
            inferred_genre="悬疑 · 心理推理",
            suggested_visual_style="日系黑白",
            chapter_summary="值夜班心理医生陈默在新入院失忆患者404的病历上发现与三年前失踪妹妹完全相同的钟表标记，冲向空无一人的病房调看监控后，却发现昨晚走进404病房并换上病号服的正是自己。",
            core_conflict="坚信自己是主治医生的陈默，对抗被抹除的记忆盲区与隐藏在医院暗处的真相。",
            characters=[
                CharacterProfile(name="陈默", role="主角", traits="敏锐执着、深陷记忆裂痕、自我认知面临崩塌", relationship="追查妹妹失踪真相的心理医生，也是404号失忆病例本身"),
                CharacterProfile(name="值班护士", role="关键配角", traits="语气诡异平静、知晓院内秘密", relationship="在监控室门外用悲悯眼神喊出“404号”的关键目击者"),
                CharacterProfile(name="院长", role="反派", traits="表面权威慈和、暗中操控记忆抹除", relationship="墙面刻字警告中真正抹掉主角记忆的幕后嫌疑人"),
            ],
            climaxes=[
                ClimaxCandidate(id="climax_1", title="监控拍到穿白大褂的自己换上病号服", category="悬念反转", score=98, source_quote="穿着白大褂的陈默自己走进了 404 病房，并在五分钟后，换上蓝白病号服走出来", reason="身份认知瞬间倒置，脊背发凉的顶级悬疑钩子", recommended_for_stage=True),
                ClimaxCandidate(id="climax_2", title="值班护士门外轻声喊他“404号”", category="情绪峰值", score=95, source_quote="404 号，你怎么又跑到医生值班室来了？该吃今晚的镇静剂了。", reason="最后一秒彻底推翻主角立场，强迫读者想知道明天白天会发生什么", recommended_for_stage=True),
                ClimaxCandidate(id="climax_3", title="病人涂鸦与失踪妹妹日记钟表完全吻合", category="信息差", score=91, source_quote="三年前妹妹陈溪在暴雨夜失踪前，最后一本日记的扉页上画着一模一样的钟表。", reason="开篇快速勾起亲情线与时间谜团", recommended_for_stage=True),
            ],
            hook_plans=[
                HookPlan(
                    id="hook_1",
                    name="监控身份倒置线",
                    angle="从医生查房到自己变成病人的视角反转",
                    opening_hook="深夜新收的失忆病人，在病历背面画满了我三年前失踪妹妹的暗号",
                    escalation="病房空无一人只留墙上刻字警告，我冲进监控室却看到昨晚的自己换上了病号服",
                    cliffhanger="门外脚步声停下，值班护士看着我轻声问：404号，该吃今晚的镇静剂了",
                    why_fit_crm=f"面向【{stage_spec.stage_label} · {sub_scenario.label}】（{sub_scenario.trigger}），用身份认知错位制造悬念吸引点击。",
                    selected_climax_ids=["climax_3", "climax_1", "climax_2"],
                ),
            ],
        )

    if "林舟" in req.novel_text:
        inferred_title = req.novel_title or "实习生退场那天，整个投行跪求我签字"
        return AnalyzeResponse(
            mode="mock_preview",
            model_used="offline-preview-fixture",
            crm_stage=req.crm_stage,
            inferred_title=inferred_title,
            inferred_genre="都市 · 职场商战",
            suggested_visual_style="全彩条漫",
            chapter_summary="核心技术被总监抢功并遭当众辞退的实习生林舟平静交接离职，十秒后系统因核心凭证解绑全线报警，对家顶级私募掌门人亲临门口递出千万年薪邀约。",
            core_conflict="无权无势但掌握核心底层的技术实习生林舟，对抗抢功甩锅的总监周明远与投行既得利益圈。",
            characters=[
                CharacterProfile(name="林舟", role="主角", traits="冷静克制、掌握核心风控密钥、反杀不露声色", relationship="被周明远压榨抢功，却握着整个投行交易台的命门"),
                CharacterProfile(name="周明远", role="反派", traits="贪婪短视、借权压人、不懂底层架构", relationship="林舟直属总监，联合赵凯窃取林舟模型署名"),
                CharacterProfile(name="沈知行", role="关键配角", traits="敏锐惜才、实力碾压", relationship="对家顶级私募掌门人，看穿真相后亲自上门挖角"),
            ],
            climaxes=[
                ClimaxCandidate(id="climax_1", title="离职十秒后风控大屏全线飘红报警", category="打脸爽点", score=97, source_quote="实时风控监控图骤然变成刺眼的猩红，三台核心撮合服务器同时响起尖锐蜂鸣", reason="前面越被轻视，十秒后的系统崩盘打脸越干脆解气", recommended_for_stage=True),
                ClimaxCandidate(id="climax_2", title="不争辩直接交工牌埋下解绑倒计时", category="信息差", score=93, source_quote="我的离职手续生效后，它会在十秒后自动解绑。", reason="先礼后兵的掌控感，拉高读者期待", recommended_for_stage=True),
                ClimaxCandidate(id="climax_3", title="顶级私募掌门人带千万合约门口亲自接人", category="悬念反转", score=91, source_quote="沈知行亲自拿着一份年薪千万的正式合约站在门口", reason="把职场憋屈瞬间翻盘成高光入场，留下后续博弈悬念", recommended_for_stage=req.crm_stage != "recall"),
            ],
            hook_plans=[
                HookPlan(
                    id="hook_1",
                    name="离职十秒系统告警",
                    angle="先平静交牌离职，十秒后全厅系统报警反转",
                    opening_hook="熬三个通宵写的风控模型被改了署名，总监当着合伙人的面让我明天走人",
                    escalation="我签完离职单放下门禁卡，只留了一句十秒后密钥自动解绑，随后大屏全线飙红",
                    cliffhanger="总监慌神想拦人，玻璃门外却站着对家私募掌门人：车在楼下，千万年薪等你签字",
                    why_fit_crm=f"面向【{stage_spec.stage_label} · {sub_scenario.label}】（{sub_scenario.trigger}），十秒倒计时接高薪邀约快速代入。",
                    selected_climax_ids=["climax_1", "climax_2", "climax_3"],
                ),
                HookPlan(
                    id="hook_2",
                    name="接盘者当场失控",
                    angle="突出窃取代码者不会修报错的狼狈对比",
                    opening_hook="总监把我的代码署名改成关系户，当众宣布我不合格",
                    escalation="关系户接盘不过几秒，跨境套利敞口失控，满屏报错一行都定位不到",
                    cliffhanger="刚才还笑得最欢的那群人堵在门口求我回去，对家已经拿着千万合同在楼下等我",
                    why_fit_crm="先铺垫被抢功的压抑，再切系统崩盘，职场反差更直观。",
                    selected_climax_ids=["climax_1", "climax_3"],
                ),
            ],
        )

    return AnalyzeResponse(
        mode="mock_preview",
        model_used="offline-preview-fixture",
        crm_stage=req.crm_stage,
        inferred_title=inferred_title,
        inferred_genre="古言 · 权谋重生",
        suggested_visual_style="厚涂插画",
        chapter_summary="嫡女苏锦宁重生回到前世被毒杀的拜堂前夜，识破庶妹苏锦月茶盏里的阴谋，当众撕毁婚书退婚，恰逢权倾朝野的摄政王裴砚踏雪破门求娶。",
        core_conflict="重生知晓全局的嫡女苏锦宁，反击伪善庶妹与势利侯府，并在退婚绝境中迎来摄政王入局。",
        characters=[
            CharacterProfile(name="苏锦宁", role="主角", traits="重生觉醒、眼神冷冽、果断反杀不内耗", relationship="看穿苏锦月伪装并主动与顾家退婚的侯府嫡女"),
            CharacterProfile(name="苏锦月", role="反派", traits="表面楚楚可怜、内心阴狠毒辣", relationship="端毒茶试探并妄图顶替婚约的庶妹"),
            CharacterProfile(name="裴砚", role="关键配角", traits="冷峻霸道、权势滔天、出场极具压迫感", relationship="门外踏雪而来的摄政王，当众开口要娶苏锦宁"),
        ],
        climaxes=[
            ClimaxCandidate(id="climax_1", title="当众撕毁婚书拒喝毒茶", category="打脸爽点", score=96, source_quote="抬手将桌面那纸签了她名字的婚书直接扯成两半：这茶我喝不下，这门婚事，侯府也高攀不起。", reason="一反古代闺秀忍气吞声套路，当众决裂爽感极强", recommended_for_stage=True),
            ClimaxCandidate(id="climax_2", title="摄政王风雪推门霸气抢亲", category="悬念反转", score=95, source_quote="顾家不要的，本王来娶。", reason="在全厅嘲笑“谁还敢要你”的下一秒极速反转，留下巨大后续悬念", recommended_for_stage=True),
            ClimaxCandidate(id="climax_3", title="红烛重燃识破茶汤毒计", category="信息差", score=90, source_quote="看着茶汤浮沫上那一丝几乎不可察的碧色，唇角缓缓勾起冷笑。", reason="开场第一眼就点明茶里有毒，很快立住重生后的信息优势", recommended_for_stage=True),
        ],
        hook_plans=[
            HookPlan(
                id="hook_1",
                name="重生拒茶撕婚书 + 摄政王破门",
                angle="看穿毒计当众退婚，紧接着门外强援抢亲",
                opening_hook="红烛刚燃到第三寸，她睁眼认出庶妹端来的合卺茶就是前世毒哑自己的索命汤",
                escalation="庶妹还在笑眯眯劝饮，她没接茶盏，反手把桌面婚书扯成两半：这门亲事侯府高攀不起",
                cliffhanger="满堂嘲笑没人敢娶时，朱漆大门被风雪推开，门外摄政王摘下狐裘：顾家不要的，本王来娶",
                why_fit_crm=f"面向【{stage_spec.stage_label} · {sub_scenario.label}】（{sub_scenario.trigger}），直接进入退婚对峙与抢亲反转。",
                selected_climax_ids=["climax_3", "climax_1", "climax_2"],
            ),
            HookPlan(
                id="hook_2",
                name="毒茶反杀对峙",
                angle="强化姐妹正面交锋的紧张氛围",
                opening_hook="大喜之日，庶妹亲手递来的安神茶水面泛着一缕碧色",
                escalation="她冷笑推开茶盏当众撕毁婚书，让算计落空",
                cliffhanger="众人以为她自断后路，却不知雪夜门外早有人专程来接她",
                why_fit_crm="以姐妹正面交锋作为主线，对话冲突更紧凑。",
                selected_climax_ids=["climax_3", "climax_1"],
            ),
        ],
    )


def build_mock_comic(req: GenerateComicRequest) -> GenerateComicResponse:
    """Return a structured offline comic storyboard ready for Phase 2."""
    is_suspense = "陈默" in req.novel_text or "404" in req.novel_title
    is_urban = "林舟" in req.novel_text or "投行" in req.novel_title
    if is_suspense:
        locks = [
            CharacterVisualLock(
                character_name="陈默",
                role="主角",
                appearance="年轻男性，眼窝微陷带有疲惫感，眼神警惕惊疑",
                outfit="白色医生大褂内搭深色衬衫，胸口别着工作铭牌（后期镜面倒映蓝白病号服）",
                hairstyle_accessories="微乱黑短发，左手腕戴指针停在3点15分的旧腕表",
                color_palette="冷白 + 医院青灰 + 血红笔记",
                fixed_prompt_anchor="young Chinese male psychiatrist, exhausted sharp eyes, slightly messy black hair, white doctor coat over dark shirt, cold hospital lighting",
            ),
        ]
        raw_panels = [
            ("午夜病历·诡异钟表", "开场悬念", "俯拍特写", "惊悚疑虑", "台灯冷光照亮404病历背面，密密麻麻红笔钟表全部停在3点15分。", "这个标记，和我三年前失踪的妹妹一模一样。", f"{req.visual_style}, {locks[0].fixed_prompt_anchor}, examining medical chart covered in red clock drawings under cold desk lamp at night, no text, no speech bubbles, no watermark, 无文字"),
            ("空荡病房·墙面刻字", "升级试探", "门窗窥视视角", "压抑窒息", "陈默手电照进404病房，整齐床铺空无一人，瓷砖墙上留着新鲜指甲刻痕。", "别信院长？那病人去哪了？", f"{req.visual_style}, {locks[0].fixed_prompt_anchor} shining flashlight into empty tiled psychiatric room with neat bed and scratch marks on wall, eerie shadows, no text, no speech bubbles, no watermark, 无文字"),
            ("监控回放·身份崩塌", "核心反转", "屏幕反光特写", "震骇失魂", "监控屏幕幽蓝光照在陈默苍白的脸上，画面里穿着白大褂的他自己走进病房换上病号服。", "昨晚走进404病房的人……是我自己？", f"{req.visual_style}, {locks[0].fixed_prompt_anchor} staring in horror at glowing blue CCTV monitor showing himself entering room 404, high contrast thriller lighting, no text, no speech bubbles, no watermark, 无文字"),
            ("门外护士·终极留白", "尾格强悬念", "过肩门缝构图", "毛骨悚然", "监控室磨砂玻璃门外站着值班护士剪影，手中端着白色药盘。", "404号，你怎么又跑出来了？该吃镇静剂了。", f"{req.visual_style}, eerie silhouette of nurse holding medicine tray outside frosted glass door looking at {locks[0].fixed_prompt_anchor}, cold clinical horror atmosphere, no text, no speech bubbles, no watermark, 无文字"),
        ]
    elif is_urban:
        locks = [
            CharacterVisualLock(
                character_name="林舟",
                role="主角",
                appearance="青年男性，剑眉星目，神情沉稳冷静，眼底带一丝洞悉全局的锐利",
                outfit="剪裁利落的深炭灰修身西装，内搭白色扣领衬衫，未系领带",
                hairstyle_accessories="黑短发微偏分，银框细边眼镜",
                color_palette="深炭灰 + 冷白 + 荧光报警红",
                fixed_prompt_anchor="young Chinese male quant engineer, sharp calm eyes, thin silver-rimmed glasses, neat short black hair, charcoal tailored suit with white open-collar shirt",
            ),
            CharacterVisualLock(
                character_name="沈知行",
                role="关键配角",
                appearance="气场强大的成熟男性，轮廓深邃，自带上位者从容压迫感",
                outfit="高定纯黑双排扣风衣内搭高领针织衫，手持烫金合约文件夹",
                hairstyle_accessories="背头黑发，腕戴机械表",
                color_palette="玄黑 + 暗金",
                fixed_prompt_anchor="charismatic senior hedge fund executive, slicked-back black hair, tailored black trench coat, holding luxury contract folder",
            ),
        ]
        raw_panels = [
            ("当众辞退·冷静交卡", "开场定妆", "中景微俯拍", "克制隐忍", "林舟站在投行长桌最末席，周围西装同事侧目冷笑，他面无表情放下工牌。", "核心代码改别人名字，现在让我交门禁卡？", f"{req.visual_style}, {locks[0].fixed_prompt_anchor}, modern sleek glass conference room at night, placing ID badge calmly on dark table, dramatic cool lighting, no text, no speech bubbles, no watermark, 无文字"),
            ("十秒倒计时·埋下伏笔", "信息差暗示", "半身特写", "胸有成竹", "林舟手指合上笔记本电脑，抬眼直视总监，窗外城市霓虹映在镜片上。", "我的离职生效后，风控密钥十秒后自动解绑。", f"{req.visual_style}, {locks[0].fixed_prompt_anchor}, closing laptop with confident slight smirk, city skyline neon reflections on glasses, cinematic close-up, no text, no speech bubbles, no watermark, 无文字"),
            ("大屏飙红·全厅失控", "打脸爆发", "广角仰拍", "震撼慌乱", "会议室巨型行情监控墙瞬间炸出刺眼红光与报错曲线，总监与关系户呆若木鸡，林舟转身走向门口。", "底层敞口失控！快叫他回来！", f"{req.visual_style}, {locks[0].fixed_prompt_anchor} walking away calmly in foreground, huge red alert screens flashing behind panicked executives in glass conference room, high contrast, no text, no speech bubbles, no watermark, 无文字"),
            ("门外递约·千万级反转", "强悬念停顿", "逆光门框构图", "宿命高光", "磨砂玻璃门推开，走廊暖金色灯光倾泻而入，沈知行站在门口递出烫金合约。", "车在楼下，千万年薪等你签字。", f"{req.visual_style}, {locks[1].fixed_prompt_anchor} standing at open glowing doorway offering contract to {locks[0].fixed_prompt_anchor}, dramatic backlit silhouette, no text, no speech bubbles, no watermark, 无文字"),
        ]
    else:
        locks = [
            CharacterVisualLock(
                character_name="苏锦宁",
                role="主角",
                appearance="鹅蛋脸杏眼，皮肤白皙，眼神由惊醒转为冷冽清醒",
                outfit="正红织金绣凤立领大袖嫁衣，肩披金丝霞帔",
                hairstyle_accessories="高盘发髻配鎏金步摇凤冠，双耳珍珠坠",
                color_palette="正红 + 鎏金 + 暖烛橙",
                fixed_prompt_anchor="young Chinese noblewoman, almond eyes with sharp cold gaze, ornate golden phoenix crown hairpin, crimson wedding robe with gold phoenix embroidery",
            ),
            CharacterVisualLock(
                character_name="裴砚",
                role="关键配角",
                appearance="肩宽身长，轮廓冷峻，仅留半身逆光剪影或摘披风动作增强神秘感",
                outfit="玄黑银纹锦袍，外罩沾满雪花的狐裘大氅",
                hairstyle_accessories="墨发高束玉冠",
                color_palette="玄黑 + 霜雪白",
                fixed_prompt_anchor="tall mysterious ancient regent prince, black fur-trimmed cloak dusted with snow, dark ink embroidered robe, backlit silhouette at doorway",
            ),
        ]
        raw_panels = [
            ("红烛惊醒·看穿毒茶", "开场信息差", "正面略仰视 / 中景", "冷冽觉醒", "喜堂红烛燃到第三寸，苏锦宁独自坐在暖阁镜前，眼神骤然清明锐利。", "前世就是这杯合卺茶，要了我和全府的命。", f"{req.visual_style}, {locks[0].fixed_prompt_anchor}, ancient Chinese wedding hall with glowing red candles, sharp awakened expression, warm dramatic shadows, no text, no speech bubbles, no watermark, 无文字"),
            ("白莲献茶·暗流试探", "情绪压制", "侧向中景 / 前景压角", "虚伪对峙", "苏锦月手捧白瓷茶盏微笑走近，茶汤表面泛着一丝诡异微光，苏锦宁冷眼凝视茶盏。", "姐姐大喜，快喝了这盏安神茶吧。", f"{req.visual_style}, {locks[0].fixed_prompt_anchor} looking coldly at a porcelain teacup offered by a sweet-looking rival sister in pale pink hanfu, subtle tension, red silk curtains, no text, no speech bubbles, no watermark, 无文字"),
            ("当众撕书·爽点爆发", "打脸峰值", "正面特写 + 动势碎片", "爆发决绝", "苏锦宁抬手将大红婚书当众撕成两半，纸片与茶水飞溅，周围宾客大惊失色。", "这茶我喝不下，这门婚事，侯府高攀不起！", f"{req.visual_style}, {locks[0].fixed_prompt_anchor}, tearing a red scroll marriage contract in half mid-air, dynamic flying paper fragments, shocked background guests, fierce expression, no text, no speech bubbles, no watermark, 无文字"),
            ("风雪破门·摄政王抢亲", "尾格强悬念", "逆光全景 / 门框构图", "宿命压迫", "朱漆大门在漫天飞雪中被推开，裴砚立在门口逆光里摘下狐裘大氅，只见冷峻背影与骨节分明的手。", "顾家不要的，本王来娶。", f"{req.visual_style}, {locks[1].fixed_prompt_anchor}, grand ancient wooden doors swinging open into falling snow, dramatic cold blue moonlight clashing with warm interior candles, no text, no speech bubbles, no watermark, 无文字"),
        ]

    # Honor requested panel_count (3..6)
    selected_raw = raw_panels[: req.panel_count]
    while len(selected_raw) < req.panel_count:
        idx = len(selected_raw) + 1
        selected_raw.append(
            (
                f"情绪延展格 {idx}",
                "悬念加码",
                "特写镜头",
                "紧绷",
                "镜头定格在关键人物眼神交锋的一瞬，风雪与烛火交错映照。",
                "下一刻，全场所有人的命运彻底改写。",
                f"{req.visual_style}, {locks[0].fixed_prompt_anchor}, dramatic close-up eye confrontation, snow and candlelight contrast, no text, no speech bubbles, no watermark, 无文字",
            )
        )

    panels: List[StoryboardPanel] = []
    for idx, (title, role, shot, emotion, action, caption, prompt) in enumerate(selected_raw, start=1):
        if req.single_panel_index and req.existing_panels and idx != req.single_panel_index:
            panels.append(req.existing_panels[idx - 1])
            continue
        panels.append(
            StoryboardPanel(
                panel_index=idx,
                title=title if not (req.single_panel_index == idx) else f"{title}（已精修）",
                hook_role=role,
                shot_type=shot,
                emotion=emotion,
                action_description=action,
                dialogue_caption=caption,
                image_prompt=prompt,
                negative_prompt="text, speech bubble, caption, watermark, signature, blurry, bad anatomy, extra fingers",
                phase2_spec=Phase2ImageSlot(
                    status="ready_for_phase2",
                    reference_panel_index=None if idx == 1 else 1,
                    image_url=None,
                    overlay_text=caption,
                ),
            )
        )

    return GenerateComicResponse(
        mode="mock_preview",
        model_used="offline-preview-fixture",
        comic_title=req.novel_title,
        story_arc_summary=f"按“{req.selected_hook.name}”拆为 {req.panel_count} 格分镜：先立人物处境，再推进核心冲突，最后停在悬念处。",
        consistency_strategy="将主角外貌、服饰与主色调固化为 fixed_prompt_anchor，Phase 2 生成第 1 格定妆图后作为参考图注入第 2 至末格，最后由程序叠放字幕并拼版。",
        character_lock=req.existing_character_lock or locks,
        panels=panels,
    )


def _short_title(title: str, max_len: int) -> str:
    """Shorten long novel titles at natural punctuation boundaries."""
    clean = (title or "").strip()
    if len(clean) <= max_len:
        return clean
    for sep in ("：", ":", "，", ",", " "):
        if sep in clean:
            head = clean.split(sep, 1)[0].strip()
            if 2 <= len(head) <= max_len:
                return head
    return clean[: max(1, max_len - 1)] + "…"


_TIME_RANGES_BY_COUNT = {
    3: ("0-9s", "9-20s", "20-30s"),
    4: ("0-9s", "9-21s", "21-34s", "34-45s"),
    5: ("0-9s", "9-20s", "20-33s", "33-47s", "47-60s"),
    6: ("0-8s", "8-18s", "18-28s", "28-38s", "38-49s", "49-60s"),
}


def _build_video_segments(
    raw_beats: List[tuple[str, str, str]],
    panel_count: int,
    title: str,
) -> List[VideoSegment]:
    """Fit raw (camera_audio, screen_text, voiceover) beats to requested panel_count."""
    ranges = _TIME_RANGES_BY_COUNT.get(panel_count, _TIME_RANGES_BY_COUNT[4])
    if panel_count <= 3:
        chosen = [raw_beats[0], raw_beats[2] if len(raw_beats) > 2 else raw_beats[1], raw_beats[3] if len(raw_beats) > 3 else raw_beats[-1]]
    elif panel_count == 4:
        chosen = list(raw_beats[:4])
    else:
        chosen = list(raw_beats[:4])
        while len(chosen) < panel_count:
            chosen.append(
                (
                    "画面定格微推 + 悬疑重音收尾",
                    "搜书名看后续",
                    f"后面到底怎么破局？去番茄小说搜《{title}》往下看。",
                )
            )
    segments: List[VideoSegment] = []
    for idx, (cam, scr, vo) in enumerate(chosen[:panel_count], start=1):
        segments.append(
            VideoSegment(
                panel_index=idx,
                time_range=ranges[idx - 1],
                camera_audio=cam,
                screen_text=scr,
                voiceover=vo,
            )
        )
    return segments


def _apply_audience_tone(templates: Dict[str, Dict[str, Any]], aud: AudienceProfile) -> None:
    """Adapt offline preview channel copy tone & framing by target audience."""
    aid = aud.audience_id
    wg = templates.get("wechat_group")
    if wg and isinstance(wg.get("body"), str):
        body = wg["body"]
        if aid == "18-30 女性":
            body = body.replace("兄弟们", "姐妹们")
            if "姐妹" not in body:
                body = f"姐妹们，{body}"
        elif aid == "25-40 女性":
            body = body.replace("姐妹们谁懂", "说实话").replace("姐妹们，", "").replace("姐妹们", "大家")
            if not body.startswith("单看"):
                body = f"单看这一段，{body}"
        elif aid == "18-30 男性":
            body = body.replace("姐妹们谁懂", "兄弟们谁顶得住").replace("姐妹们", "兄弟们").replace("姐妹", "兄弟")
            if "兄弟" not in body:
                body = f"兄弟们，{body}"
        elif aid == "25-40 男性":
            body = body.replace("姐妹们谁懂", "这段").replace("姐妹们", "各位").replace("姐妹", "书友")
            if not body.startswith("从博弈"):
                body = f"从博弈细节看，{body}"
        wg["body"] = body[:138]

    xhs = templates.get("xiaohongshu")
    if xhs and isinstance(xhs.get("body"), str):
        xbody = xhs["body"].replace("姐妹", "兄弟" if "男性" in aid else "姐妹")
        if aid == "18-30 女性":
            xbody = "情绪拉扯和反差感拉满的一段：\n" + xbody
        elif aid == "25-40 女性":
            xbody = "不拖泥带水、主角全程清醒反击的一段：\n" + xbody
        elif aid == "18-30 男性":
            xbody = "硬核信息差直球反杀，节奏直接拉满：\n" + xbody
        elif aid == "25-40 男性":
            xbody = "没有多余废话，胜在细节伏笔和筹码博弈：\n" + xbody
        xhs["body"] = xbody

    oa = templates.get("wechat_oa")
    if oa and isinstance(oa.get("body"), str):
        obody = oa["body"]
        if aid == "25-40 女性":
            oa["body"] = "【清醒破局线】不洒狗血，直接拆这一幕的正面反制：\n\n" + obody
        elif aid == "18-30 男性":
            oa["body"] = "【高燃反杀线】信息差拉满，看主角如何一步掀桌：\n\n" + obody
        elif aid == "25-40 男性":
            oa["body"] = "【博弈拆解线】表面是言语交锋，底下全是筹码与退路：\n\n" + obody


def build_mock_copy(req: GenerateCopyRequest) -> GenerateCopyResponse:
    """Return stage-differentiated, platform-native offline preview copy with compliance validation."""
    stage_spec = get_stage_spec(req.crm_stage)
    sub_scenario = get_sub_scenario(req.crm_stage, req.crm_sub_scenario)
    aud = get_audience_profile(req.target_audience)
    channels = resolve_channels(req.crm_stage, req.channels)
    title = req.novel_title
    hook = req.selected_hook
    panel_count = req.panel_count
    no_offer = is_no_offer(req.offer_incentive)
    offer_text = _short_title((req.offer_incentive or "").strip(), 12) or "专属活动福利"
    offer_short = _short_title((req.offer_incentive or "").strip(), 8) or "专属福利"

    is_suspense = "陈默" in req.novel_text or "404" in title
    is_urban = "林舟" in req.novel_text or "投行" in title
    is_ancient = "苏锦宁" in req.novel_text or "摄政王" in title

    if is_suspense:
        douyin_segs = _build_video_segments(
            [
                ("特写缓推 + 滴答时钟声", "失踪妹妹的同款钟表", "凌晨两点四十，心理医生陈默翻开404号病人档案，背面画满停在三点十五分的红色钟表——跟三年前失踪的妹妹日记一模一样。"),
                ("手电光扫过墙面 + 心跳低音", "别信白天的院长", "他抓起手电冲去404病房，床铺整齐却空无一人，瓷砖墙上用指甲刻着：别信白天的院长。"),
                ("监控蓝光闪动 + 电流声", "走进病房的是他自己", "他冲进监控室调录像，凌晨两点十八分，穿白大褂走进病房换上病号服的，正是他自己。"),
                ("门外剪影拉近 + 骤停留白", "404号该吃药了", f"门外护士轻声问他怎么跑到值班室来了。搜《{title}》，看后面谁在说谎。"),
            ],
            panel_count,
            title,
        )
        templates: Dict[str, Dict[str, Any]] = {
            "douyin": {
                "title": "#悬疑小说 查完监控才发现，404号病人居然是他自己",
                "body": "\n".join(seg.voiceover for seg in douyin_segs),
                "hashtags": ["#悬疑漫剧", "#反转", "#推文", "#睡前故事"],
                "cta": f"置顶评论搜《{title}》看下一章",
                "video_segments": douyin_segs,
                "extra_fields": {
                    "bgm_style": "低频悬疑钢琴 + 时钟滴答声效",
                    "pinned_comment": f"书名《{title}》，点进去直接看第二章监控时间线",
                    "search_keyword": title,
                },
            },
            "xiaohongshu": {
                "title": "翻完监控那一刻，后背真凉了一下",
                "body": (
                    "昨晚睡前翻到这本心理医院题材的开头，后劲有点大。\n"
                    "值班医生陈默半夜收了个叫 404 的失忆病人，在病历背面看见一串停在 3 点 15 分的钟表标记，"
                    "跟他三年前失踪妹妹最后留下的涂鸦完全重合。\n"
                    "他冲过去查房，屋里空荡荡的，瓷砖墙上只有一行新鲜刻字让他别信院长。\n"
                    "结果等他调出走廊监控，画面里压根没有外人——半小时前穿白大褂走进 404 换上病号服的，就是他自己。\n"
                    f"你们觉得是记忆被篡改了，还是医生本来就是病人？书名叫《{title}》。"
                ),
                "hashtags": ["#推文", "#悬疑小说", "#反转", "#书单分享"],
                "cta": "想盘时间线的可以先搜书名看第一章",
                "extra_fields": {
                    "cover_line": "监控里的 404 号病人，居然是医生自己",
                    "slide_plan": "首图封面大字 -> 图2-3 病历与病房刻字 -> 图4 监控反转 -> 尾图搜书指引",
                    "interaction_question": "到底是院长在洗记忆，还是陈默一直在发病？",
                },
            },
            "wechat_oa": {
                "title": "凌晨两点查完监控，我发现404号病人是我自己",
                "body": (
                    "凌晨两点四十分，安宁心理医院三楼值班室只亮着一盏冷白台灯。\n\n"
                    "[插入分镜 1-2]\n\n"
                    "心理医生陈默在失忆患者 404 的评估表背面，看见一串指针停在三点十五分的红色钟表——三年前妹妹陈溪失踪前，最后一本日记的扉页画着一模一样的记号。"
                    "等他抓起手电冲去单人病房，被褥叠得整齐，人却不见了，只有瓷砖墙上留着新鲜的指甲刻字：“别信白天的院长，他在抹掉你的记忆。”\n\n"
                    "[插入分镜 3-4]\n\n"
                    "监控画面跳到 02:18，根本没有外人进来过。穿着白大褂走进病房、五分钟后换上蓝白病号服走出来的，正是陈默自己。"
                    "就在这时，值班护士站在门外，隔着玻璃用怜悯又陌生的眼神看过来：“404 号，你怎么又跑到医生值班室来了？”\n\n"
                    f"《{title}》开篇时间线埋得很密，究竟谁删掉了那五分钟？点击左下角阅读原文接着看。"
                ),
                "hashtags": ["#悬疑小说", "#长图文推书", f"#{_short_title(title, 10)}"],
                "cta": "点击「阅读原文」直达第二章揭秘",
                "extra_fields": {
                    "digest": "值班医生追查病房刻字，监控里换上病号服的竟是自己",
                    "read_more_cta": "阅读原文 · 免费试读完整开篇",
                    "highlight_quote": "404 号，你怎么又跑到医生值班室来了？该吃今晚的镇静剂了。",
                },
            },
            "app_push": {
                "title": "监控里换上病号服的是他自己",
                "body": "门外护士轻笑：404号，该吃药了" if no_offer else f"404号病例{offer_short}，回来看真相",
                "hashtags": [],
                "cta": "点击回到上次阅读章节",
                "extra_fields": {
                    "deep_link_tip": "直跳第 2 章监控室对峙处",
                    "send_timing": "晚间 21:30-23:00 夜间阅读时段",
                },
            },
            "sms": {
                "title": "第404号病历召回",
                "body": (
                    "【番茄小说】{用户昵称}，监控里换上病号服的竟是陈默自己！第2章已揭晓去向，戳 t.cn/y404 看真相，回TD退订"
                    if no_offer
                    else f"【番茄小说】{{用户昵称}}，404病历享{offer_short}！监控里换上病号服的是他自己，戳 t.cn/y404 续读，回TD退订"
                ),
                "hashtags": [],
                "cta": "短链直达第 2 章",
                "extra_fields": {
                    "sms_signature": "【番茄小说】",
                    "compliance_suffix": "回TD退订",
                },
            },
            "wechat_group": {
                "title": "第404号病历 · 监控那段谁动过？",
                "body": (
                    "大半夜刷《第404号病历》差点没睡着！监控里的画面跟护士亲口说的完全对不上，"
                    "门外脚步声正好停在404门口那一下我人直接麻了，后面到底谁在撒谎？"
                    if no_offer
                    else f"昨晚刷《第404号病历》卡在监控那段心痒一天，刚看到今天有{offer_text}，门外脚步声停住后面到底谁在撒谎，我先冲了。"
                ),
                "hashtags": ["#悬疑书友群", "#细思极恐"],
                "cta": "进群卡接着看第 2 章",
                "extra_fields": {
                    "attach_panel_tip": "配【第 3 格监控反光分镜图】发群里更有代入感",
                    "group_prompt": "你们觉得被抹掉的那五分钟，到底是谁在刻意隐瞒？",
                    "miniapp_desc": "番茄小说 · 404 病房后续章",
                },
            },
            "in_app_modal": {
                "title": "医生还是404号病人？",
                "body": (
                    "监控画面与护士的话彻底矛盾，下一章立刻揭开三年前妹妹失踪的线索。"
                    if no_offer
                    else f"监控画面与护士的话彻底矛盾，下章揭开失踪线索。当前可享{offer_text}。"
                ),
                "hashtags": [],
                "cta": "解锁下一章看时间线真相",
                "extra_fields": {
                    "button_text": "立即解锁下章",
                    "secondary_button": "先加书架",
                },
            },
            "chapter_end_guide": {
                "title": "本章完 · 下一章揭晓记忆盲区",
                "body": (
                    "墙上的刻字是真的，监控画面也是真的，究竟是谁删掉了那五分钟的记忆？"
                    "下一章陈默被带回病房后发现了院长办公室的秘密，点继续阅读往下追。"
                ),
                "hashtags": ["#悬疑追更", "#下章揭秘"],
                "cta": "点击继续阅读下一章",
                "extra_fields": {
                    "next_chapter_preview": "病房暗格里的旧病历 + 院长白天的真实身份",
                    "action_prompt": "加书架继续看下一章",
                },
            },
        }
    elif is_urban:
        douyin_segs = _build_video_segments(
            [
                ("会议室俯拍 + 键盘敲击声", "模型被改署名当众劝退", "周五晚上十点半，总监把林舟熬三个通宵写的风控模型拍在桌上，署名写给了关系户，当众让他明天走人。"),
                ("特写交工牌 + 清脆落桌声", "密钥十秒后自动解绑", "林舟没吵一句，交回工牌签完离职单，只留下一句：核心校验用的是我个人凭证，十秒后自动解绑。"),
                ("行情大屏爆红 + 警报蜂鸣", "十秒一到全厅系统报警", "总监嗤笑他吓唬人，可十秒一到，全厅监控一片猩红报警，接盘的关系户对着报错一行都改不动。"),
                ("玻璃门推开 + 鼓点拉满", "对家私募递来千万合约", f"正乱着呢，对家私募掌门人拿着千万合同站到门口等你签字。搜《{title}》，看后面怎么收场。"),
            ],
            panel_count,
            title,
        )
        templates = {
            "douyin": {
                "title": "#职场小说 实习生刚交工牌，投行大屏十秒后全线飙红",
                "body": "\n".join(seg.voiceover for seg in douyin_segs),
                "hashtags": ["#职场漫剧", "#商战反转", "#小说推荐", "#解气"],
                "cta": f"置顶评论搜《{title}》看签约后续",
                "video_segments": douyin_segs,
                "extra_fields": {
                    "bgm_style": "节奏感鼓点电子音 + 服务器警报声效",
                    "pinned_comment": f"书名《{title}》，第二章总监直接追下电梯求救场",
                    "search_keyword": title,
                },
            },
            "xiaohongshu": {
                "title": "实习生刚交工牌，投行大屏就红了",
                "body": (
                    "这本都市职场文的开头很解气，主角从头到尾没跟人吵过一句嘴。\n"
                    "熬了三个通宵做出来的风控模型，署名被总监改给了关系户，还在全员会上被当众劝退。\n"
                    "林舟没辩解，把工牌放在桌上签完离职单，临出门提醒了一句测试密钥十秒后解绑。\n"
                    "总监当时还笑他装腔作势，结果十秒一到监控墙全线报错，接盘的同事手忙脚乱半天查不出问题。\n"
                    f"偏偏这时候，死对头私募老板带着千万年薪合同站在门口等人。书名《{title}》，喜欢冷静技术流主角的可以看看。"
                ),
                "hashtags": ["#推文", "#职场小说", "#都市爽文", "#书荒推荐"],
                "cta": "搜书名试读开篇两章",
                "extra_fields": {
                    "cover_line": "交完门禁卡，十秒后全厅系统报警",
                    "slide_plan": "封面大字 -> 图2-3 交工牌与十秒报错 -> 图4 门外千万合约 -> 尾图搜书指引",
                    "interaction_question": "遇到被抢功还被扫地出门的情况，你会当场掀桌还是留一手？",
                },
            },
            "wechat_oa": {
                "title": f"《{title}》开篇这段职场反杀，没吵一句赢到底",
                "body": (
                    "周五晚上十点半，陆氏投行三十八楼会议室灯火通明。\n\n"
                    "[插入分镜 1-2]\n\n"
                    "部门总监周明远把量化风控模型拍在桌上，明明是实习生林舟熬三个通宵写出来的核心回测代码，署名却在昨晚被改成了关系户赵凯。"
                    "当着二十多位合伙人被宣布淘汰，林舟一句多余的争辩都没有，掏出工牌签完离职交接单，只留下一句：“授权校验密钥是我个人向交易所申请的凭证，离职生效后十秒自动解绑。”\n\n"
                    "[插入分镜 3-4]\n\n"
                    "总监还在嗤笑，十秒一过，大屏骤然飙红，三台核心撮合服务器齐鸣报警，赵凯双手发抖一行报错都定位不到。"
                    "就在周明远想拦人时，死对头私募掌门人沈知行拿着千万年薪合同推门而入：“林工，车在楼下，我们的风控台等你签字。”\n\n"
                    "整段不靠口舌之争，全凭技术壁垒完成反杀。点击左下角阅读原文，看他离开后投行怎么收拾残局。"
                ),
                "hashtags": ["#职场小说", "#条漫推书", f"#{_short_title(title, 10)}"],
                "cta": "点击「阅读原文」直达第二章",
                "extra_fields": {
                    "digest": "被抢功淘汰的量化实习生交回工牌，十秒后全厅系统崩盘报警",
                    "read_more_cta": "阅读原文 · 看总监下楼拦截名场面",
                    "highlight_quote": "林工，车在楼下，我们的风控台等你签字。",
                },
            },
            "app_push": {
                "title": "密钥解绑后，投行大屏全红了",
                "body": "千万年薪合同已递到门口，点开续读" if no_offer else f"含{offer_short}，回来看他怎么签约",
                "hashtags": [],
                "cta": "直达林舟离职后的下一幕",
                "extra_fields": {
                    "deep_link_tip": "跳转第 2 章私募签约与总监求饶段落",
                    "send_timing": "晚间 20:30-22:00 下班通勤及睡前时段",
                },
            },
            "sms": {
                "title": "投行大屏报警续读提醒",
                "body": (
                    "【番茄小说】{用户昵称}，林舟交卡十秒投行大屏飙红！千万年薪合同已在门口，戳 t.cn/y201 看续章，回TD退订"
                    if no_offer
                    else f"【番茄小说】{{用户昵称}}，投行逆袭享{offer_short}！林舟离职十秒大屏报警，戳 t.cn/y201 续读，回TD退订"
                ),
                "hashtags": [],
                "cta": "短链直达第 2 章",
                "extra_fields": {
                    "sms_signature": "【番茄小说】",
                    "compliance_suffix": "回TD退订",
                },
            },
            "wechat_group": {
                "title": "实习生交卡后，大屏全红了",
                "body": (
                    "刚看《实习生退场那天》爽到拍桌子！熬三个通宵写的核心代码被抢署名，林舟一声不吭交了门禁卡转身就走，十秒后全投行大屏直接飙红蜂鸣，太解气了。"
                    if no_offer
                    else f"昨天聊《实习生退场那天》大屏飙红那段爽到不行，今天刚好有{offer_text}，总监慌着追下楼那章我准备一口气刷完。"
                ),
                "hashtags": ["#职场爽文", "#打脸日常"],
                "cta": "进群卡接着看第 2 章",
                "extra_fields": {
                    "attach_panel_tip": "配【第 3 格大屏飙红分镜图】发群里讨论度高",
                    "group_prompt": "换作是你被抢署名，会当场掀桌还是像林舟一样交卡走人？",
                    "miniapp_desc": "番茄小说 · 投行风控飙红后续章",
                },
            },
            "in_app_modal": {
                "title": "总监开始慌了，签不签？",
                "body": (
                    "对家私募千万合同就在眼前，陆氏投行敞口还在扩大，下章看林舟如何回应。"
                    if no_offer
                    else f"对家私募合同就在眼前，下章看林舟开出什么条件。当前可享{offer_text}。"
                ),
                "hashtags": [],
                "cta": "立即解锁下一章看签约反转",
                "extra_fields": {
                    "button_text": "立即解锁下章",
                    "secondary_button": "先加书架",
                },
            },
            "chapter_end_guide": {
                "title": "本章完 · 总监追下电梯求救场",
                "body": (
                    "大屏报警只是第一波冲击，陆氏投行的跨境盘口撑不过今晚。"
                    "下一章沈知行开出底薪之外的对赌条款，而周明远追到楼下拦车，点击继续往下看。"
                ),
                "hashtags": ["#都市追更", "#下章更爽"],
                "cta": "点击继续阅读下一章",
                "extra_fields": {
                    "next_chapter_preview": "楼下拦车求救场 + 林舟反手提出三条硬条件",
                    "action_prompt": "加书架追更下一章",
                },
            },
        }
    elif is_ancient:
        douyin_segs = _build_video_segments(
            [
                ("红烛微晃 + 古筝悬疑拨弦", "睁眼认出索命毒茶", "红烛燃到第三寸，苏锦宁睁开眼，上一世就是庶妹手里这杯合卺茶毒哑了她的嗓子、毁了侯府满门。"),
                ("茶盏近景推入 + 轻笑声", "白莲庶妹还在劝饮", "这一回，庶妹端着白瓷茶盏笑眯眯走过来劝她饮茶，却不知她已经看穿浮沫上那一丝淡碧色剧毒。"),
                ("扯碎婚书慢动作 + 碎纸声效", "当众撕婚书退婚", "她没有接茶，抬手就把桌面签着名字的婚书扯成两半：这茶我喝不下，这门婚事侯府也高攀不起！"),
                ("大门风雪推开 + 低沉鼓点", "摄政王踏雪来抢亲", f"庶妹尖叫问全京城谁还敢娶，门外风雪卷进暖阁，摄政王裴砚只留一句：顾家不要的，本王来娶。搜《{title}》看后续。"),
            ],
            panel_count,
            title,
        )
        templates = {
            "douyin": {
                "title": "#古言重生 拜堂前撕了婚书，门外摄政王却带雪来抢亲",
                "body": "\n".join(seg.voiceover for seg in douyin_segs),
                "hashtags": ["#古言漫剧", "#重生复仇", "#小说推荐", "#强强"],
                "cta": f"置顶评论搜《{title}》试读第一章",
                "video_segments": douyin_segs,
                "extra_fields": {
                    "bgm_style": "古风燃向鼓点 + 风雪推门音效",
                    "pinned_comment": f"书名《{title}》，第二章摄政王直接掏出银针当场验毒",
                    "search_keyword": title,
                },
            },
            "xiaohongshu": {
                "title": "刚重刷完这章，退婚那段真不憋屈",
                "body": (
                    "开头就是大红嫁衣和喜烛，庶妹笑吟吟端来安神茶的时候，我还以为女主又要顾全大局忍过去。\n"
                    "结果苏锦宁低头看清茶汤里那点碧色，一句废话没跟她绕，直接把桌上的婚书撕成两半，告诉满厅宾客这门亲事侯府高攀不起。\n"
                    "最干脆的是后面，庶妹还在阴阳怪气说退了婚没人敢要，大门外风雪卷进来，摄政王摘下狐裘直接接话：顾家不要的，本王来娶。\n"
                    f"想看女主接下来怎么收拾侯府那几位的，可以搜《{title}》第一章试试。"
                ),
                "hashtags": ["#古言安利", "#推文", "#重生文", "#女主不憋屈"],
                "cta": "喜欢这种果断型女主的可以先码住书名",
                "extra_fields": {
                    "cover_line": "当众扯碎婚书，摄政王正好推门进来",
                    "slide_plan": "封面大字 -> 图2 毒茶试探 -> 图3 撕毁婚书 -> 图4 摄政王抢亲 -> 尾图搜书指引",
                    "interaction_question": "遇到这种局，你支持当场撕破脸退婚，还是先假意应付再算账？",
                },
            },
            "wechat_oa": {
                "title": "拜堂前一刻她当众扯碎婚书，门外摄政王踏雪开口了",
                "body": (
                    "红烛燃到第三寸，苏锦宁醒了。上一世她穿着这件金线绣凤的嫁衣，被庶妹苏锦月亲手递来的一盏合卺茶毒哑了嗓子，连累侯府满门。\n\n"
                    "[插入分镜 1-2]\n\n"
                    "珠帘轻响，苏锦月照旧端着白瓷茶盏走来，眼眶微红劝她喝了安神茶再去正厅。"
                    "苏锦宁低头看见茶汤浮沫上那一丝淡得几乎察觉不到的碧色，唇角缓缓勾起冷笑。她没接茶，反手将桌面签了名字的婚书直接扯成两半：“这茶我喝不下，这门婚事，侯府也高攀不起。”\n\n"
                    "[插入分镜 3-4]\n\n"
                    "苏锦月失声尖叫，质问她退了顾家的亲全京城谁还敢要。话音未落，朱漆大门被风雪推开，那位权倾朝野的摄政王裴砚立在门廊逆光里，摘下沾雪狐裘，低沉嗓音落进死寂的大堂：“顾家不要的，本王来娶。”\n\n"
                    "那杯还在苏锦月手里的毒茶怎么当众验明？点击左下角阅读原文，看下一章银针验毒算清旧账。"
                ),
                "hashtags": ["#古言重生", "#条漫长图文", f"#{_short_title(title, 10)}"],
                "cta": "点击「阅读原文」看银针验毒算账",
                "extra_fields": {
                    "digest": "嫡女重生拒饮合卺毒茶当众退婚，门外摄政王踏雪抢亲",
                    "read_more_cta": "阅读原文 · 免费试读后续反转",
                    "highlight_quote": "顾家不要的，本王来娶。",
                },
            },
            "app_push": {
                "title": "撕完婚书，摄政王在门外开口了",
                "body": "他踏雪进门只说一句：本王来娶" if no_offer else f"享{offer_short}，回来接着看退婚算账",
                "hashtags": [],
                "cta": "点击直达上次断更章节",
                "extra_fields": {
                    "deep_link_tip": "直跳第 1-2 章摄政王入府对峙处",
                    "send_timing": "晚间 20:30-22:00 睡前阅读高峰",
                },
            },
            "sms": {
                "title": "嫡女重生退婚后续提醒",
                "body": (
                    "【番茄小说】{用户昵称}，苏锦宁刚撕婚书，摄政王已踏雪进门！戳 t.cn/y101 看下章验茶算账，回TD退订"
                    if no_offer
                    else f"【番茄小说】{{用户昵称}}，嫡女重生享{offer_short}！苏锦宁撕婚书后摄政王进门，戳 t.cn/y101 续读，回TD退订"
                ),
                "hashtags": [],
                "cta": "短链直达第 2 章",
                "extra_fields": {
                    "sms_signature": "【番茄小说】",
                    "compliance_suffix": "回TD退订",
                },
            },
            "wechat_group": {
                "title": "这婚不退了？摄政王门外等我",
                "body": (
                    "姐妹们谁懂《嫡女重生》这段啊！苏锦宁刚把婚书撕成两半，庶妹还在装无辜尖叫，结果正厅大门风雪里直接被推开，摄政王站在门外那句话看得我直接屏住呼吸！"
                    if no_offer
                    else f"刚刷《嫡女重生》停在摄政王踏雪进门那句心痒死了！今天正好有{offer_text}，后面侯府怎么收场我先冲了。"
                ),
                "hashtags": ["#古言重生", "#爽感拉满"],
                "cta": "进群卡接着看后续对峙",
                "extra_fields": {
                    "attach_panel_tip": "配【第 4 格风雪破门分镜图】发群里很吸睛",
                    "group_prompt": "如果是你重生回拜堂前，会先撕婚书还是先当众揭穿那杯茶？",
                    "miniapp_desc": "番茄小说 · 退婚风波后续章节",
                },
            },
            "in_app_modal": {
                "title": "摄政王当众抢亲，侯府慌了",
                "body": (
                    "顾家与庶妹的算计全盘落空，下一章看苏锦宁如何当场验茶定罪。"
                    if no_offer
                    else f"顾家与庶妹的算计落空，下章看她当场验茶定罪。当前可享{offer_text}。"
                ),
                "hashtags": [],
                "cta": "立即解锁下一章看验茶对质",
                "extra_fields": {
                    "button_text": "立即解锁下章",
                    "secondary_button": "先加书架",
                },
            },
            "chapter_end_guide": {
                "title": "本章完 · 下一章当场验毒算账",
                "body": (
                    "婚书撕了，摄政王也开了口，可那杯还端在庶妹手里的合卺茶怎么处置？"
                    "下一章裴砚递出随身银针，侯府众人脸色彻底挂不住了，点继续阅读往下看。"
                ),
                "hashtags": ["#古言追更", "#下章算账"],
                "cta": "点击继续进入下一章",
                "extra_fields": {
                    "next_chapter_preview": "银针验毒抓现行 + 裴砚私下留给苏锦宁的真正条件",
                    "action_prompt": "加书架继续看下一章",
                },
            },
        }
    else:
        douyin_segs = _build_video_segments(
            [
                ("中景推进 + 环境铺底音", _short_title(hook.opening_hook, 12), f"{hook.opening_hook}。"),
                ("侧向特写 + 节奏加重", "局势正面升级", f"{hook.escalation}。"),
                ("急推特写 + 顿挫音效", "关键反转出现", f"原本众人都以为局面定死，谁料{hook.cliffhanger}。"),
                ("画面定格 + 留白收声", f"搜《{_short_title(title, 8)}》看后续", f"想看后面怎么发展，去番茄小说搜《{title}》第一章试试。"),
            ],
            panel_count,
            title,
        )
        templates = {
            "douyin": {
                "title": f"《{_short_title(title, 18)}》这段反转很有看头",
                "body": "\n".join(seg.voiceover for seg in douyin_segs),
                "hashtags": ["#小说漫剧", "#好书分享", "#故事反转"],
                "cta": f"置顶评论搜《{title}》试读第一章",
                "video_segments": douyin_segs,
                "extra_fields": {
                    "bgm_style": "节奏型剧情配乐 + 转折顿挫音效",
                    "pinned_comment": f"书名《{title}》，第一章免费可读开篇反转",
                    "search_keyword": title,
                },
            },
            "xiaohongshu": {
                "title": f"看《{_short_title(title, 14)}》开头停不下来",
                "body": (
                    f"最近在看这本《{title}》，开头一上来就把局面推到了紧绷处：{hook.opening_hook}。\n"
                    f"原本以为角色会退让，结果转头{hook.escalation}。\n"
                    f"卡在末尾这句也很吊胃口——{hook.cliffhanger}。\n"
                    "整体节奏不算拖沓，你们平时更偏爱快节奏反转还是慢热铺垫？"
                ),
                "hashtags": ["#推文", "#小说分享", "#书荒救星"],
                "cta": "搜书名试读开篇章节",
                "extra_fields": {
                    "cover_line": _short_title(hook.opening_hook, 20),
                    "slide_plan": "封面大字 -> 图2-3 冲突推进 -> 图4 悬念停顿 -> 尾图搜书指引",
                    "interaction_question": "遇到这个局面，你站主角的决定吗？",
                },
            },
            "wechat_oa": {
                "title": f"《{_short_title(title, 16)}》开篇片段：冲突与反转来得很快",
                "body": (
                    f"今天分享一篇开头节奏紧凑的小说《{title}》，核心矛盾很直接：{req.core_conflict}\n\n"
                    "[插入分镜 1-2]\n\n"
                    f"{hook.opening_hook}。面对对手步步紧逼，角色没有按常理退让，反而{hook.escalation}。\n\n"
                    "[插入分镜 3-4]\n\n"
                    f"原本以为局势就此稳住，可故事末尾偏偏停在了这里：“{hook.cliffhanger}”。"
                    "想看接下来的正面交锋与暗线揭晓，可以点左下角阅读原文试读第一章。"
                ),
                "hashtags": ["#小说推文", "#条漫长图文", f"#{_short_title(title, 10)}"],
                "cta": "点击「阅读原文」试读第一章",
                "extra_fields": {
                    "digest": _short_title(req.core_conflict, 32),
                    "read_more_cta": "阅读原文 · 免费试读第一章",
                    "highlight_quote": hook.cliffhanger,
                },
            },
            "app_push": {
                "title": f"《{_short_title(title, 10)}》后续已更新",
                "body": "断更处的反转已经在下一章揭晓" if no_offer else f"{offer_short}开放中，点开续读",
                "hashtags": [],
                "cta": "点击回到上次阅读章节",
                "extra_fields": {
                    "deep_link_tip": "直跳用户上次阅读断更位置",
                    "send_timing": "晚间 20:30-22:00 睡前时段",
                },
            },
            "sms": {
                "title": f"《{_short_title(title, 10)}》召回提醒",
                "body": (
                    f"【番茄小说】{{用户昵称}}，《{_short_title(title, 10)}》关键转折已更新，戳 t.cn/y001 续读，回TD退订"
                    if no_offer
                    else f"【番茄小说】{{用户昵称}}，《{_short_title(title, 8)}》享{offer_short}，戳 t.cn/y001 接着看下文，回TD退订"
                ),
                "hashtags": [],
                "cta": "短链直达后续章节",
                "extra_fields": {
                    "sms_signature": "【番茄小说】",
                    "compliance_suffix": "回TD退订",
                },
            },
            "wechat_group": {
                "title": f"《{_short_title(title, 12)}》卡点太狠了",
                "body": (
                    f"刚刷《{_short_title(title, 10)}》正看到“{_short_title(hook.cliffhanger, 22)}”直接断在这儿，憋得我心慌，有没有同追这本的来聊聊后面要怎么破局？"
                    if no_offer
                    else f"追《{_short_title(title, 10)}》一直卡在“{_short_title(hook.cliffhanger, 16)}”那段，刚看到今天有{offer_text}，准备顺着往下刷。"
                ),
                "hashtags": ["#书友闲聊", "#悬念卡点"],
                "cta": "进群卡接着往下看",
                "extra_fields": {
                    "attach_panel_tip": "配【尾格悬念分镜图】发群里一起猜剧情",
                    "group_prompt": "你们猜接下来这一步主角会怎么反制？",
                    "miniapp_desc": f"番茄小说 · 《{_short_title(title, 12)}》后续章",
                },
            },
            "in_app_modal": {
                "title": "关键转折就在下一章",
                "body": (
                    "刚才留下的悬念将在下一章直接揭晓，点击立即解锁下一章继续阅读。"
                    if no_offer
                    else f"刚才留下的悬念将在下一章揭晓，当前可享{offer_text}。"
                ),
                "hashtags": [],
                "cta": "立即解锁下一章",
                "extra_fields": {
                    "button_text": "立即解锁下章",
                    "secondary_button": "先加书架",
                },
            },
            "chapter_end_guide": {
                "title": "本章完 · 下一章揭晓后续",
                "body": (
                    f"故事正好卡在“{_short_title(hook.cliffhanger, 28)}”这一幕，"
                    "下一章将直接交代冲突结果与新人物来意，点击继续阅读往下追。"
                ),
                "hashtags": ["#继续阅读", "#下章精彩"],
                "cta": "点击进入下一章",
                "extra_fields": {
                    "next_chapter_preview": "承接本章末转折的正面回应",
                    "action_prompt": "加书架继续看下一章",
                },
            },
        }

    _apply_audience_tone(templates, aud)

    items: List[ChannelCopyItem] = []
    for spec in channels:
        tpl = templates.get(spec.channel_id)
        if not tpl:
            continue
        segments = tpl.get("video_segments") or []
        extra_texts = [s.screen_text for s in segments] + [s.voiceover for s in segments]
        passed, char_counts, warnings = validate_channel_copy(
            spec.channel_id,
            tpl["title"],
            tpl["body"],
            tpl["extra_fields"],
            offer_incentive=req.offer_incentive,
            extra_texts=extra_texts if segments else None,
        )
        items.append(
            ChannelCopyItem(
                channel_id=spec.channel_id,
                channel_name=spec.channel_name,
                format_label=spec.format_label,
                media_type=spec.media_type,
                title=tpl["title"],
                body=tpl["body"],
                hashtags=tpl["hashtags"],
                cta=tpl["cta"],
                extra_fields=tpl["extra_fields"],
                video_segments=segments,
                compliance=ComplianceReport(
                    passed=passed,
                    char_counts=char_counts,
                    warnings=warnings,
                ),
            )
        )

    return GenerateCopyResponse(
        mode="mock_preview",
        model_used="offline-preview-fixture",
        crm_stage=req.crm_stage,
        stage_label=stage_spec.stage_label,
        strategy_rationale=f"面向【{stage_spec.stage_label} · {sub_scenario.label} · {aud.label}】（触发：{sub_scenario.trigger}）：{sub_scenario.strategy_hint}；人群侧重「{aud.focus}」，核心关注「{sub_scenario.kpi}」。",
        cta_framework=list(stage_spec.cta_framework),
        channel_copies=items,
    )
