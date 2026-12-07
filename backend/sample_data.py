"""Built-in sample novels and explicit offline preview fixtures (never used to spoof live LLM calls)."""

from __future__ import annotations

from typing import Any, Dict, List

from backend.crm_rules import CHANNEL_SPECS, get_stage_spec, is_no_offer, resolve_channels, validate_channel_copy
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
        "label": "样章一",
        "title": "嫡女重生：退婚那日，摄政王在门外等我",
        "target_audience": "18-30 女性",
        "visual_style": "自动匹配",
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
        "label": "样章二",
        "title": "实习生退场那天，整个投行跪求我签字",
        "target_audience": "18-30 男性",
        "visual_style": "自动匹配",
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
        "label": "样章三",
        "title": "第404号病历：医生，昨天那个病人是你自己",
        "target_audience": "25-40 女性",
        "visual_style": "自动匹配",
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
                    why_fit_crm=f"用身份认知错位制造悬念，适合吸引【{stage_spec.stage_label}】读者点击下文。",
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
                    why_fit_crm=f"用十秒倒计时接上对面高薪邀约，适合【{stage_spec.stage_label}】读者快速代入。",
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
                why_fit_crm=f"开篇直接进入退婚对峙与门外抢亲，满足【{stage_spec.stage_label}】读者对快节奏反杀的偏好。",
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


def build_mock_copy(req: GenerateCopyRequest) -> GenerateCopyResponse:
    """Return stage-differentiated, natural-toned offline preview copy with compliance validation."""
    stage_spec = get_stage_spec(req.crm_stage)
    channels = resolve_channels(req.crm_stage, req.channels)
    title = req.novel_title
    hook = req.selected_hook
    no_offer = is_no_offer(req.offer_incentive)
    offer_text = _short_title((req.offer_incentive or "").strip(), 12) or "专属活动福利"
    offer_push = _short_title((req.offer_incentive or "").strip(), 8) or "专属福利"

    is_suspense = "陈默" in req.novel_text or "404" in title
    is_urban = "林舟" in req.novel_text or "投行" in title
    is_ancient = "苏锦宁" in req.novel_text or "摄政王" in title

    if is_suspense:
        templates: Dict[str, Dict[str, Any]] = {
            "douyin": {
                "title": f"#悬疑小说 查完监控才发现，404号病人居然是他自己",
                "body": (
                    "凌晨两点四十，心理医生陈默在值班室翻开刚收治的 404 号病人档案。\n"
                    "病历背面画满了停在三点十五分的红色钟表——和他三年前失踪的妹妹日记里一模一样。\n"
                    "他拎着手电冲去 404 病房，床铺叠得整整齐齐，墙上却用指甲刻着：别信白天的院长。\n"
                    "冲进监控室调录像，凌晨两点十八分，穿白大褂走进病房换上病号服的，正是他自己。\n"
                    f"门外护士轻声喊他回病房吃药。搜《{title}》，看后面到底谁在说谎。"
                ),
                "hashtags": ["#悬疑小说", "#反转", "#推文", "#睡前故事"],
                "cta": f"搜《{title}》看下一章真相",
                "extra_fields": {
                    "estimated_duration": "约 45 秒",
                    "opening_3s_hook": "404 号病人的病历上，画着失踪妹妹三年前的暗号",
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
                    "interaction_question": "到底是院长在洗记忆，还是陈默一直在发病？",
                },
            },
            "weibo": {
                "title": "这本悬疑开篇节奏很紧凑，最后一句话很抓人",
                "body": (
                    f"推一本开篇信息量很大的悬疑文《{title}》。\n"
                    "值班心理医生顺着病人留下的钟表标记去查房，结果在空病房看到“别信院长”的刻字，"
                    "调出走廊监控后却看见穿着白大褂的自己走进病房换上了病号服。\n"
                    "最后值班护士隔着玻璃问他“404号，你怎么又跑出来了”，悬念留得很足，喜欢烧脑线的可以试读第一章。"
                ),
                "hashtags": ["#悬疑推文#", f"#{title}#", "#小说推荐#"],
                "cta": "搜索书名试读第一章",
                "extra_fields": {
                    "topic_tag": f"#{title}#",
                    "highlight_quote": "404 号，你怎么又跑到医生值班室来了？该吃今晚的镇静剂了。",
                },
            },
            "app_push": {
                "title": "监控里换上病号服的是他自己",
                "body": "门外护士轻笑：404号，该吃药了" if no_offer else f"404号病例{offer_push}，回来看真相",
                "hashtags": [],
                "cta": "点击回到上次阅读章节",
                "extra_fields": {
                    "deep_link_tip": "直跳第 2 章监控室对峙处",
                    "send_timing": "晚间 21:30-23:00 夜间阅读时段",
                },
            },
            "sms_community": {
                "title": "第404号病历后续已更新" if no_offer else f"第404号病历{offer_push}已开启",
                "body": (
                    "{用户昵称}，上次你看到监控回放那一幕还没揭晓！"
                    f"《{_short_title(title, 12)}》第2章已交代那五分钟的去向，点开继续看。拒收请回R"
                    if no_offer
                    else "{用户昵称}，上次你看到监控回放那一幕还没揭晓！"
                    f"《{_short_title(title, 12)}》已开启{offer_text}，点开继续看护士门外真相。拒收请回R"
                ),
                "hashtags": ["#悬疑更新", "#剧情直达"] if no_offer else ["#读者福利", "#剧情直达"],
                "cta": "回到断点继续读" if no_offer else "领取福利继续读",
                "extra_fields": {
                    "benefit_hook": "纯剧情悬念召回" if no_offer else offer_text,
                    "compliance_suffix": "拒收请回R",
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
        templates = {
            "douyin": {
                "title": f"#职场小说 实习生刚交工牌，投行大屏十秒后全线飙红",
                "body": (
                    "周五晚上十点半，投行三十八楼会议室，总监把林舟熬三个通宵写的风控模型拍在桌上，"
                    "署名写给了关系户，当着二十多个合伙人宣布林舟明天走人。\n"
                    "林舟没争一句，放下工牌签完离职单，只淡淡留了一句：核心校验密钥十秒后自动解绑。\n"
                    "总监嗤笑他吓唬人。十秒一到，大屏一片猩红，三台服务器齐鸣报警，关系户对着报错一行都改不动。\n"
                    f"正乱着呢，对家顶级私募老总拿着千万年薪合同推门进来。搜《{title}》，第一章免费看。"
                ),
                "hashtags": ["#职场爽文", "#小说推荐", "#商战", "#打脸"],
                "cta": f"搜《{title}》看投行怎么收场",
                "extra_fields": {
                    "estimated_duration": "约 45 秒",
                    "opening_3s_hook": "模型被改了署名，总监当着二十位合伙人宣布淘汰他",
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
                    "interaction_question": "遇到被抢功还被扫地出门的情况，你会当场掀桌还是留一手？",
                },
            },
            "weibo": {
                "title": f"《{title}》开篇这段职场反杀写得很利落",
                "body": (
                    f"推荐一本都市技术流《{title}》。\n"
                    "核心风控模型被总监强改署名后，实习生林舟二话不说交回门禁卡走人，"
                    "只提醒了一句个人测试凭证十秒后自动解绑。\n"
                    "刚走出会议室，全厅行情监控瞬间飘红报警，而对家私募掌门人已经拿着千万年薪合同在玻璃门外候着。"
                    "不靠大喊大叫，用专业壁垒完成反杀，节奏很顺。"
                ),
                "hashtags": ["#小说推文#", f"#{title}#", "#都市职场#"],
                "cta": "点击搜索书名试读第一章",
                "extra_fields": {
                    "topic_tag": f"#{title}#",
                    "highlight_quote": "林工，车在楼下，我们的风控台等你签字。",
                },
            },
            "app_push": {
                "title": "密钥解绑后，投行大屏全红了",
                "body": "千万年薪合同已递到门口，点开续读" if no_offer else f"含{offer_push}，回来看他怎么签约",
                "hashtags": [],
                "cta": "直达林舟离职后的下一幕",
                "extra_fields": {
                    "deep_link_tip": "跳转第 2 章私募签约与总监求饶段落",
                    "send_timing": "晚间 20:30-22:00 下班通勤及睡前时段",
                },
            },
            "sms_community": {
                "title": "投行大屏报警之后，新章节已出" if no_offer else f"投行报警后续{offer_push}已开",
                "body": (
                    "{用户昵称}，上次你看到林舟交完门禁卡、私募老总带着合同推门刚好停住！"
                    f"《{_short_title(title, 12)}》第2章看总监怎么求他签字。拒收请回R"
                    if no_offer
                    else "{用户昵称}，上次你看到林舟交完门禁卡、私募老总推门刚好停住！"
                    f"《{_short_title(title, 12)}》已开启{offer_text}，回来看总监求他签字。拒收请回R"
                ),
                "hashtags": ["#职场后续", "#剧情直达"] if no_offer else ["#读者回流", "#剧情直达"],
                "cta": "回到断点继续阅读" if no_offer else "领取福利继续阅读",
                "extra_fields": {
                    "benefit_hook": "纯剧情悬念召回" if no_offer else offer_text,
                    "compliance_suffix": "拒收请回R",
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
        templates = {
            "douyin": {
                "title": "#古言重生 拜堂前撕了婚书，门外摄政王却带雪来抢亲",
                "body": (
                    "红烛燃到第三寸，苏锦宁醒过来的时候，庶妹正端着那盏合卺茶笑眯眯劝她喝下去。\n"
                    "上一世她信了这一声姐姐，一杯茶下肚哑了嗓子，侯府满门跟着被扣上通敌罪名。\n"
                    "这一回，她看见茶沫上那一丝淡得几乎察觉不到的碧色，没有伸手接茶，直接把桌面签着名字的婚书撕成了两半。\n"
                    "庶妹当场变脸尖叫，问她退了顾家的亲全京城谁还敢娶。\n"
                    f"话音没落，大门被风雪推开，摄政王裴砚立在逆光里：顾家不要的，本王来娶。搜《{title}》看后续。"
                ),
                "hashtags": ["#古言推文", "#重生复仇", "#小说推荐", "#强强"],
                "cta": f"搜书名《{title}》试读第一章",
                "extra_fields": {
                    "estimated_duration": "约 45 秒",
                    "opening_3s_hook": "拜堂前夜睁眼，庶妹正笑着递来前世那杯毒茶",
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
                    "interaction_question": "遇到这种局，你支持当场撕破脸退婚，还是先假意应付再算账？",
                },
            },
            "weibo": {
                "title": "推荐一本古言开篇，退婚和抢亲衔接得很顺",
                "body": (
                    f"分享一本开篇冲突很立得住的古言《{title}》。\n"
                    "女主在拜堂前夜醒来，看穿庶妹茶盏里的毒计后没有隐忍周旋，直接当着全厅宾客撕碎婚书。\n"
                    "就在庶妹讥讽她自断退路的那一刻，门外风雪里的摄政王踏进暖阁留下一句“顾家不要的，本王来娶”。"
                    "人物立得很快，试读第一章就能看下去。"
                ),
                "hashtags": ["#古言推文#", f"#{title}#", "#重生小说#"],
                "cta": "搜索书名免费试读第一章",
                "extra_fields": {
                    "topic_tag": f"#{title}#",
                    "highlight_quote": "顾家不要的，本王来娶。",
                },
            },
            "app_push": {
                "title": "撕完婚书，摄政王在门外开口了",
                "body": "他踏雪进门只说一句：本王来娶" if no_offer else f"享{offer_push}，回来接着看退婚算账",
                "hashtags": [],
                "cta": "点击直达上次断更章节",
                "extra_fields": {
                    "deep_link_tip": "直跳第 1-2 章摄政王入府对峙处",
                    "send_timing": "晚间 20:30-22:00 睡前阅读高峰",
                },
            },
            "sms_community": {
                "title": "《嫡女重生》退婚后续已更新" if no_offer else f"《嫡女重生》{offer_push}已开启",
                "body": (
                    "{用户昵称}，上次你看到苏锦宁当众撕毁婚书、摄政王推门进来刚好停住！"
                    f"《{_short_title(title, 12)}》第2章看她当场清算旧账。拒收请回R"
                    if no_offer
                    else "{用户昵称}，上次你看到苏锦宁撕毁婚书、摄政王推门刚好停住！"
                    f"《{_short_title(title, 12)}》已开启{offer_text}，回来看她清算旧账。拒收请回R"
                ),
                "hashtags": ["#古言更新", "#剧情直达"] if no_offer else ["#老读者福利", "#古言更新"],
                "cta": "点击回到断点继续读" if no_offer else "点击领取福利继续读",
                "extra_fields": {
                    "benefit_hook": "纯剧情悬念召回" if no_offer else offer_text,
                    "compliance_suffix": "拒收请回R",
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
        templates = {
            "douyin": {
                "title": f"#{req.genre.split('·')[0].strip()} 《{_short_title(title, 16)}》开头这段反转挺有意思",
                "body": (
                    f"{hook.opening_hook}。\n"
                    f"紧接着，{hook.escalation}。\n"
                    f"原本众人以为局势已经定死，谁料下一秒{hook.cliffhanger}。\n"
                    f"想看后面的走向，去小说平台搜《{title}》，第一章可以直接试读。"
                ),
                "hashtags": ["#小说推荐", "#好书分享", "#故事"],
                "cta": f"搜书名《{title}》试读第一章",
                "extra_fields": {
                    "estimated_duration": "约 40 秒",
                    "opening_3s_hook": hook.opening_hook,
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
                    "interaction_question": "遇到这个局面，你站主角的决定吗？",
                },
            },
            "weibo": {
                "title": f"分享小说《{_short_title(title, 16)}》开篇片段",
                "body": (
                    f"整理一下《{title}》开头的主线矛盾：{req.core_conflict}\n"
                    f"{hook.opening_hook}，随后{hook.escalation}，末尾停在“{hook.cliffhanger}”。\n"
                    "开篇铺陈简洁，可以直接去试读第一章。"
                ),
                "hashtags": ["#小说推文#", f"#{title}#"],
                "cta": "搜索书名免费试读第一章",
                "extra_fields": {
                    "topic_tag": f"#{title}#",
                    "highlight_quote": hook.cliffhanger,
                },
            },
            "app_push": {
                "title": f"《{_short_title(title, 10)}》后续已更新",
                "body": "断更处的反转已经在下一章揭晓" if no_offer else f"{offer_push}开放中，点开续读",
                "hashtags": [],
                "cta": "点击回到上次阅读章节",
                "extra_fields": {
                    "deep_link_tip": "直跳用户上次阅读断更位置",
                    "send_timing": "晚间 20:30-22:00 睡前时段",
                },
            },
            "sms_community": {
                "title": f"《{_short_title(title, 12)}》断更后续提醒" if no_offer else f"《{_short_title(title, 12)}》{offer_push}提醒",
                "body": (
                    "{用户昵称}，你之前看过的《"
                    f"{_short_title(title, 12)}》正卡在关键转折处，点开接着看下一章揭晓结果。拒收请回R"
                    if no_offer
                    else "{用户昵称}，你之前看过的《"
                    f"{_short_title(title, 12)}》已开启{offer_text}，点开接着看后续转折。拒收请回R"
                ),
                "hashtags": ["#追更提醒", "#剧情直达"] if no_offer else ["#读者福利", "#剧情直达"],
                "cta": "点链接继续阅读" if no_offer else "点链接领取福利",
                "extra_fields": {
                    "benefit_hook": "纯剧情悬念召回" if no_offer else offer_text,
                    "compliance_suffix": "拒收请回R",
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
            offer_incentive=req.offer_incentive,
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
        strategy_rationale=f"面向{stage_spec.target_segment}：{stage_spec.hook_selection_rule}，并按各渠道阅读习惯控制篇幅与收口动作。",
        cta_framework=list(stage_spec.cta_framework),
        channel_copies=items,
    )
