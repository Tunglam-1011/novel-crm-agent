"""Built-in sample novels and explicit offline preview fixtures (never used to spoof live LLM calls)."""

from __future__ import annotations

from typing import Any, Dict, List

from backend.crm_rules import CHANNEL_SPECS, get_stage_spec, resolve_channels, validate_channel_copy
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
)

SAMPLE_NOVELS: List[Dict[str, Any]] = [
    {
        "id": "rebirth_ancient",
        "label": "古言 · 重生复仇",
        "title": "嫡女重生：退婚那日，摄政王在门外等我",
        "genre": "古言 · 重生复仇",
        "target_audience": "18-30 女性",
        "visual_style": "Q版古风漫画",
        "content_format": "30 秒短视频",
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
        "label": "都市 · 职场逆袭",
        "title": "实习生退场那天，整个投行跪求我签字",
        "genre": "都市 · 逆袭打脸",
        "target_audience": "18-30 男性",
        "visual_style": "现代都市漫",
        "content_format": "60 秒口播",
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
        "label": "悬疑 · 烧脑反转",
        "title": "第404号病历：医生，昨天那个病人是你自己",
        "genre": "悬疑 · 反转",
        "target_audience": "25-40 女性",
        "visual_style": "日系黑白",
        "content_format": "纯图文",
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
    inferred_title = req.novel_title or "嫡女重生：退婚那日，摄政王在门外等我"

    if "陈默" in req.novel_text:
        inferred_title = req.novel_title or "第404号病历：医生，昨天那个病人是你自己"
        return AnalyzeResponse(
            mode="mock_preview",
            model_used="offline-preview-fixture",
            crm_stage=req.crm_stage,
            inferred_title=inferred_title,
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
                    name=f"{stage_spec.stage_label}·监控身份倒置流",
                    angle="从医生查房到自己变成病人的极致反转",
                    opening_hook="深夜收治的失忆病人，在病历背面画满了我三年前失踪妹妹的暗号",
                    escalation="病房空无一人只留指甲刻字警告，我冲进监控室却看到昨晚的自己换上了病号服",
                    cliffhanger="门外脚步声停下，值班护士看着我轻笑：404号，该吃今晚的镇静剂了",
                    why_fit_crm=f"强悬念结构精准撬动【{stage_spec.stage_label}】人群的解密好奇心。",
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
                    name=f"{stage_spec.stage_label}·十秒反杀倒计时流",
                    angle="用十秒倒计时和千万合约形成极速反转",
                    opening_hook="熬三个通宵写的核心代码被抢署名，实习生被当众扫地出门却笑而不语",
                    escalation="交完门禁卡只留一句“十秒后密钥自动解绑”，全投行大屏瞬间飙红蜂鸣",
                    cliffhanger="总监慌神想留人，玻璃门外却走来死对头私募大佬：车在楼下，千万年薪等你签字",
                    why_fit_crm=f"精准契合【{stage_spec.stage_label}】人群：{stage_spec.user_mindset}",
                    selected_climax_ids=["climax_1", "climax_2", "climax_3"],
                ),
                HookPlan(
                    id="hook_2",
                    name="抢功者当众崩溃流",
                    angle="聚焦窃取者赵凯敲不出报错的狼狈瞬间",
                    opening_hook="总监把我的代码改成关系户的名字，当着合伙人宣布淘汰我",
                    escalation="关系户自信接盘三分钟后，跨境套利敞口失控无人能修",
                    cliffhanger="他们跪求我回去救场时，门口递来了十倍身价的新工牌",
                    why_fit_crm="强代入感职场爽点，适合情绪共鸣拉升点击。",
                    selected_climax_ids=["climax_1", "climax_3"],
                ),
            ],
        )

    return AnalyzeResponse(
        mode="mock_preview",
        model_used="offline-preview-fixture",
        crm_stage=req.crm_stage,
        inferred_title=inferred_title,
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
            ClimaxCandidate(id="climax_3", title="红烛重燃识破茶汤毒计", category="信息差", score=90, source_quote="看着茶汤浮沫上那一丝几乎不可察的碧色，唇角缓缓勾起冷笑。", reason="3秒内建立重生者独享的生死信息差", recommended_for_stage=True),
        ],
        hook_plans=[
            HookPlan(
                id="hook_1",
                name=f"{stage_spec.stage_label}·重生撕婚书+门外新人物",
                angle="信息差开局 + 当众反杀 + 门外霸道接盘悬念",
                opening_hook="红烛刚燃到第三寸，她睁眼认出这杯合卺茶就是前世毒哑自己的索命汤",
                escalation="庶妹还在装好心劝饮，她反手把婚书扯成两半：这门亲事，侯府高攀不起",
                cliffhanger="满堂讥笑没人敢娶时，朱漆大门被风雪推开，门外玄衣男人只留下一句：顾家不要的，本王来娶",
                why_fit_crm=f"针对【{stage_spec.stage_label}】人群心态：{stage_spec.user_mindset}",
                selected_climax_ids=["climax_3", "climax_1", "climax_2"],
            ),
            HookPlan(
                id="hook_2",
                name="毒茶反杀对峙流",
                angle="强化姐妹正面交锋的紧张窒息感",
                opening_hook="大喜之日，庶妹亲手递来的安神茶水面泛着一缕碧色剧毒",
                escalation="她冷笑推开茶盏当众撕毁婚书，让算计落空",
                cliffhanger="众人以为她自断后路，殊不知门外雪夜里早有一双眼睛等了她两世",
                why_fit_crm="强冲突对话结构，适合情感张力拉满。",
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
        story_arc_summary=f"基于【{req.selected_hook.name}】拆分为 {req.panel_count} 格条漫：前格定妆建信息差，中段爆发反杀，末格强悬念截断。",
        consistency_strategy="将主角外貌、服饰与主色调固化为 fixed_prompt_anchor，Phase 2 生成第 1 格定妆图后作为参考图注入第 2 至末格，最后由程序叠放无乱码字幕并拼版。",
        character_lock=req.existing_character_lock or locks,
        panels=panels,
    )


def build_mock_copy(req: GenerateCopyRequest) -> GenerateCopyResponse:
    """Return stage-differentiated offline preview copy with live compliance validation."""
    stage_spec = get_stage_spec(req.crm_stage)
    channels = resolve_channels(req.crm_stage, req.channels)
    title = req.novel_title
    hook = req.selected_hook

    templates: Dict[str, Dict[str, Any]] = {
        "douyin": {
            "title": f"#{req.genre.split('·')[0].strip()} 退婚当场他推门进来了！《{title[:12]}》",
            "body": (
                f"前3秒：{hook.opening_hook}。\n"
                f"接着更绝的是——{hook.escalation}！\n"
                f"换作别人早就忍气吞声了，偏偏主角一步不退，直接当众掀桌。\n"
                f"就在全场以为彻底收不了场时，{hook.cliffhanger}！\n"
                f"后续反杀到底有多解气？去小说平台搜《{title}》，第一章免费直接看！"
            ),
            "hashtags": ["#小说推荐", "#高能反转", "#推文漫画", "#熬夜必看"],
            "cta": f"搜书名《{title}》看完整下一幕",
            "extra_fields": {
                "estimated_duration": "约 45 秒",
                "opening_3s_hook": hook.opening_hook,
            },
        },
        "xiaohongshu": {
            "title": "一开局就当众掀桌！这本太解压了",
            "body": (
                f"姐妹们，好久没看到不内耗、有仇当场就报的主角了！\n"
                f"开篇直接就是高压名场面：{hook.opening_hook}。\n"
                f"最爽的是主角完全不按套路出牌，{hook.escalation}，看得我鸡皮疙瘩都起来了！\n"
                f"本来以为这就够解气了，结果结尾直接空降狠角色：{hook.cliffhanger}……\n"
                f"你们觉得这种开局直接硬刚还是先隐忍更带感？评论区聊聊，书名《{title}》先码住！"
            ),
            "hashtags": ["#推文", "#小说安利", "#爽文", "#反转结局", "#书荒救星"],
            "cta": "点赞收藏防走丢，搜书名追全本",
            "extra_fields": {
                "cover_line": "前3秒就开撕，这主角绝不内耗",
                "interaction_question": "遇到这种局，你选当场撕破脸还是暗中反杀？",
            },
        },
        "weibo": {
            "title": f"【高能书单】《{title[:16]}》开篇直接拉满张力",
            "body": (
                f"分享一本开篇三分钟就进入高潮的宝藏文《{title}》！\n"
                f"主线就是一句话：{req.core_conflict}\n"
                f"高光名场面节选：{hook.escalation}——紧接着{hook.cliffhanger}。\n"
                f"节奏飞快不注水，强推点开试读第一章！"
            ),
            "hashtags": ["#小说推文#", f"#{title}#", "#高能名场面#"],
            "cta": "点击搜索书名免费试读第一章",
            "extra_fields": {
                "topic_tag": f"#{title}#",
                "highlight_quote": hook.cliffhanger,
            },
        },
        "app_push": {
            "title": "别走！门外那位已开口",
            "body": "限免券到账，快看退婚后怎么打脸",
            "hashtags": [],
            "cta": "点击直达上次断更章节",
            "extra_fields": {
                "deep_link_tip": "直跳第 1-2 章交锋断更处并自动弹窗领赠币",
                "send_timing": "晚间 20:30-22:00 睡前阅读高峰",
            },
        },
        "sms_community": {
            "title": "断更处限免已开！反杀就在下章",
            "body": (
                "{用户昵称}，上次你看到主角被逼到绝境刚好停住！"
                f"《{title[:14]}》第2-5章已开放限时免费，神秘人物刚登场，马上回来看反杀后续！拒收请回R"
            ),
            "hashtags": ["#限时免费", "#老读者回归福利"],
            "cta": "点专属链接领取限免券继续读",
            "extra_fields": {
                "benefit_hook": "限时免费 4 章 + 50 书币回归礼",
                "compliance_suffix": "拒收请回R",
            },
        },
        "in_app_modal": {
            "title": "下一秒当场反杀！",
            "body": "新人物已推门入场，真相就在下章揭晓。现在加入追更享首章半价解锁！",
            "hashtags": [],
            "cta": "立即解锁下一章揭晓后续",
            "extra_fields": {
                "button_text": "立即解锁下章",
                "secondary_button": "先加书架",
            },
        },
        "chapter_end_guide": {
            "title": "本章完 · 大反转就在下一章",
            "body": (
                "卡在这里是不是心痒难耐？神秘强援刚刚推门入局，"
                "下一章主角不仅要当场算清旧账，更深层的暗线也会揭开！点击继续阅读追更不迷路。"
            ),
            "hashtags": ["#追更不停", "#下章高能"],
            "cta": "点右下角立即进入下一章",
            "extra_fields": {
                "next_chapter_preview": "主角当场摊牌 + 神秘人物真实身份初露端倪",
                "action_prompt": "加书架防丢 + 自动解锁下一章",
            },
        },
    }

    items: List[ChannelCopyItem] = []
    for spec in channels:
        tpl = templates.get(spec.channel_id)
        if not tpl:
            continue
        passed, char_counts, warnings = validate_channel_copy(
            spec.channel_id,
            tpl["title"],
            tpl["body"],
            tpl["extra_fields"],
        )
        items.append(
            ChannelCopyItem(
                channel_id=spec.channel_id,
                channel_name=spec.channel_name,
                title=tpl["title"],
                body=tpl["body"],
                hashtags=tpl["hashtags"],
                cta=tpl["cta"],
                extra_fields=tpl["extra_fields"],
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
        strategy_rationale=f"当前面向【{stage_spec.target_segment}】，采用“{stage_spec.hook_selection_rule}”的切入策略，确保各渠道在长度、福利与悬念停顿点上形成清晰区分。",
        cta_framework=list(stage_spec.cta_framework),
        channel_copies=items,
    )
