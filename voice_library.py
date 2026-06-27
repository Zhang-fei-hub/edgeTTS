"""
AI配音工坊 — 精选人声库
======================
从微软 Edge TTS 322 个语音中精选 25+ 最热门、最自然的人声，
覆盖中文、英文、日文、韩文等主流语言，按风格分类方便选择。
"""

# ─────────────────────────────────────────────────────
# 精选人声列表
# 字段: ShortName / display_name / language / gender / style_tags / description
# ─────────────────────────────────────────────────────
VOICES = [
    # ═══ 中文（普通话） ═══
    {
        "short_name": "zh-CN-XiaoxiaoNeural",
        "display_name": "晓晓 · 温柔女声",
        "language": "中文",
        "locale": "zh-CN",
        "gender": "女",
        "style_tags": ["温柔", "自然", "旁白"],
        "description": "微软最受欢迎的中文女声，声音温柔自然，适合短视频配音、有声书旁白、情感表达",
    },
    {
        "short_name": "zh-CN-YunxiNeural",
        "display_name": "云希 · 阳光男声",
        "language": "中文",
        "locale": "zh-CN",
        "gender": "男",
        "style_tags": ["阳光", "活泼", "播客"],
        "description": "年轻活力男声，适合播客节目、知识科普、Vlog 解说、产品介绍",
    },
    {
        "short_name": "zh-CN-XiaoyiNeural",
        "display_name": "晓伊 · 活泼女声",
        "language": "中文",
        "locale": "zh-CN",
        "gender": "女",
        "style_tags": ["活泼", "甜美", "带货"],
        "description": "活泼甜美的年轻女声，适合带货直播、广告配音、社交媒体短视频",
    },
    {
        "short_name": "zh-CN-YunjianNeural",
        "display_name": "云健 · 沉稳男声",
        "language": "中文",
        "locale": "zh-CN",
        "gender": "男",
        "style_tags": ["沉稳", "专业", "新闻"],
        "description": "沉稳大气的专业男声，适合新闻播报、纪录片旁白、企业宣传片、教育培训",
    },
    {
        "short_name": "zh-CN-XiaohanNeural",
        "display_name": "晓涵 · 甜美少女",
        "language": "中文",
        "locale": "zh-CN",
        "gender": "女",
        "style_tags": ["甜美", "少女", "二次元"],
        "description": "甜美可爱的少女音，适合二次元内容、游戏配音、青少年向内容",
    },
    {
        "short_name": "zh-CN-YunfengNeural",
        "display_name": "云枫 · 磁性男声",
        "language": "中文",
        "locale": "zh-CN",
        "gender": "男",
        "style_tags": ["磁性", "情感", "深夜"],
        "description": "带磁性的情感男声，适合深夜电台、情感文案、散文朗读",
    },
    {
        "short_name": "zh-CN-XiaoshuangNeural",
        "display_name": "晓双 · 知性女声",
        "language": "中文",
        "locale": "zh-CN",
        "gender": "女",
        "style_tags": ["知性", "教育", "课程"],
        "description": "知性优雅的女声，适合在线教育、课程录制、企业培训、知识付费内容",
    },
    {
        "short_name": "zh-CN-YunyangNeural",
        "display_name": "云扬 · 专业男声",
        "language": "中文",
        "locale": "zh-CN",
        "gender": "男",
        "style_tags": ["专业", "大气", "宣传"],
        "description": "大气磅礴的专业播音男声，适合企业宣传片、广告大片、品牌配音",
    },
    {
        "short_name": "zh-CN-YunhaoNeural",
        "display_name": "云皓 · 综艺男声",
        "language": "中文",
        "locale": "zh-CN",
        "gender": "男",
        "style_tags": ["综艺", "幽默", "娱乐"],
        "description": "综艺感强、风趣幽默的男声，适合综艺节目、搞笑视频、娱乐内容",
    },
    {
        "short_name": "zh-CN-XiaoruiNeural",
        "display_name": "晓瑞 · 温暖女声",
        "language": "中文",
        "locale": "zh-CN",
        "gender": "女",
        "style_tags": ["温暖", "治愈", "亲子"],
        "description": "温暖治愈系女声，适合亲子阅读、绘本故事、睡前故事、冥想引导",
    },
    {
        "short_name": "zh-CN-YunzeNeural",
        "display_name": "云泽 · 深情男声",
        "language": "中文",
        "locale": "zh-CN",
        "gender": "男",
        "style_tags": ["深情", "文艺", "朗读"],
        "description": "深情款款的文艺男声，适合诗歌朗诵、文艺短片、表白视频",
    },
    # ═══ 中文（粤语） ═══
    {
        "short_name": "zh-HK-HiuGaaiNeural",
        "display_name": "晓佳 · 粤语女声",
        "language": "中文（粤语）",
        "locale": "zh-HK",
        "gender": "女",
        "style_tags": ["粤语", "香港", "本地"],
        "description": "地道港式粤语女声，适合粤语地区短视频、香港本地化内容",
    },
    {
        "short_name": "zh-HK-WanLungNeural",
        "display_name": "云龙 · 粤语男声",
        "language": "中文（粤语）",
        "locale": "zh-HK",
        "gender": "男",
        "style_tags": ["粤语", "香港", "本地"],
        "description": "地道粤语男声，适合粤语播客、香港本地广告配音",
    },
    # ═══ 中文（台湾） ═══
    {
        "short_name": "zh-TW-HsiaoChenNeural",
        "display_name": "晓臻 · 台腔女声",
        "language": "中文（台湾）",
        "locale": "zh-TW",
        "gender": "女",
        "style_tags": ["台腔", "软萌", "生活"],
        "description": "软萌台湾腔女声，适合台湾市场短视频、生活类内容",
    },
    {
        "short_name": "zh-TW-YunJheNeural",
        "display_name": "云哲 · 台腔男声",
        "language": "中文（台湾）",
        "locale": "zh-TW",
        "gender": "男",
        "style_tags": ["台腔", "阳光", "生活"],
        "description": "阳光台腔男声，适合台湾市场播客、YouTube 解说",
    },
    # ═══ 英文（美式） ═══
    {
        "short_name": "en-US-JennyNeural",
        "display_name": "Jenny · 美式女声",
        "language": "English",
        "locale": "en-US",
        "gender": "女",
        "style_tags": ["美式", "自然", "Vlog"],
        "description": "Most popular US English female voice, natural & friendly. Great for Vlogs, YouTube, social media",
    },
    {
        "short_name": "en-US-GuyNeural",
        "display_name": "Guy · 美式男声",
        "language": "English",
        "locale": "en-US",
        "gender": "男",
        "style_tags": ["美式", "专业", "商务"],
        "description": "Professional US English male voice, perfect for business, narration, corporate videos",
    },
    {
        "short_name": "en-US-AriaNeural",
        "display_name": "Aria · 美式新闻",
        "language": "English",
        "locale": "en-US",
        "gender": "女",
        "style_tags": ["美式", "新闻", "专业"],
        "description": "Clear, confident US English female voice. Ideal for news, presentations, educational content",
    },
    # ═══ 英文（英式） ═══
    {
        "short_name": "en-GB-SoniaNeural",
        "display_name": "Sonia · 英式女声",
        "language": "English",
        "locale": "en-GB",
        "gender": "女",
        "style_tags": ["英式", "优雅", "纪录片"],
        "description": "Elegant British female voice, perfect for documentaries, luxury brands, formal narration",
    },
    {
        "short_name": "en-GB-RyanNeural",
        "display_name": "Ryan · 英式男声",
        "language": "English",
        "locale": "en-GB",
        "gender": "男",
        "style_tags": ["英式", "播客", "教育"],
        "description": "Warm British male voice, great for podcasts, audiobooks, educational content",
    },
    # ═══ 日文 ═══
    {
        "short_name": "ja-JP-NanamiNeural",
        "display_name": "Nanami · 日系女声",
        "language": "日本語",
        "locale": "ja-JP",
        "gender": "女",
        "style_tags": ["温柔", "日系", "动漫"],
        "description": "優しい女性の声。アニメ風ナレーション、ゲーム実況、日本語コンテンツに最適",
    },
    {
        "short_name": "ja-JP-KeitaNeural",
        "display_name": "Keita · 日系男声",
        "language": "日本語",
        "locale": "ja-JP",
        "gender": "男",
        "style_tags": ["活力", "日系", "播客"],
        "description": "元気な男性の声。日本語ポッドキャスト、商品紹介、ナレーション向け",
    },
    # ═══ 韩文 ═══
    {
        "short_name": "ko-KR-SunHiNeural",
        "display_name": "SunHi · 韩语女声",
        "language": "한국어",
        "locale": "ko-KR",
        "gender": "女",
        "style_tags": ["韩语", "温柔", "K-pop"],
        "description": "자연스러운 한국어 여성 음성. 유튜브, K-콘텐츠, 광고 나레이션에 적합",
    },
    {
        "short_name": "ko-KR-InJoonNeural",
        "display_name": "InJoon · 韩语男声",
        "language": "한국어",
        "locale": "ko-KR",
        "gender": "男",
        "style_tags": ["韩语", "专业", "商务"],
        "description": "전문적인 한국어 남성 음성. 비즈니스, 뉴스, 교육 콘텐츠에 적합",
    },
    # ═══ 其他热门语言 ═══
    {
        "short_name": "fr-FR-DeniseNeural",
        "display_name": "Denise · 法语女声",
        "language": "Français",
        "locale": "fr-FR",
        "gender": "女",
        "style_tags": ["法语", "优雅", "浪漫"],
        "description": "Voix féminine française élégante, parfaite pour le luxe, la mode, les documentaires",
    },
    {
        "short_name": "de-DE-KatjaNeural",
        "display_name": "Katja · 德语女声",
        "language": "Deutsch",
        "locale": "de-DE",
        "gender": "女",
        "style_tags": ["德语", "专业", "工业"],
        "description": "Klare deutsche Frauenstimme, ideal für Industrievideos, Technik-Erklärungen, E-Learning",
    },
]

# ─────────────────────────────────────────────────────
# 语言列表（供筛选下拉框使用）
# 手动排序：中文相关优先，然后按常用度排列
# ─────────────────────────────────────────────────────
_LANG_ORDER = {
    "中文": 0, "中文（粤语）": 1, "中文（台湾）": 2,
    "English": 3, "日本語": 4, "한국어": 5,
    "Français": 6, "Deutsch": 7,
}
_ALL_LANGS = list(set(v["language"] for v in VOICES))
LANGUAGES = sorted(_ALL_LANGS, key=lambda x: _LANG_ORDER.get(x, 99))


def get_voices(language: str = "全部") -> list[dict]:
    """按语言筛选人声列表。"""
    if language == "全部":
        return list(VOICES)
    return [v for v in VOICES if v["language"] == language]


def get_voice_display_names(language: str = "全部") -> list[str]:
    """获取人声的显示名称列表（供下拉框使用）。"""
    return [v["display_name"] for v in get_voices(language)]


def find_voice(display_name: str) -> dict | None:
    """根据显示名称查找人声完整信息。"""
    for v in VOICES:
        if v["display_name"] == display_name:
            return v
    return None


def get_default_voice() -> dict:
    """获取默认人声（晓晓·温柔女声）。"""
    return VOICES[0]


def get_voice_short_name(display_name: str) -> str:
    """根据显示名称获取 ShortName。"""
    voice = find_voice(display_name)
    return voice["short_name"] if voice else "zh-CN-XiaoxiaoNeural"
