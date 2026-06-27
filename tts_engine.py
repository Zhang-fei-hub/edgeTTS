"""
AI配音工坊 — TTS 合成引擎
=========================
基于微软 Edge TTS 免费接口，支持文本分段合成、自动重试、MP3 拼接。
"""

from __future__ import annotations

import asyncio
import os
import re
import shutil
import tempfile
import threading
from typing import Callable

import edge_tts
from pydub import AudioSegment

# ─────────────────────────────────────────────────────
# 配置
# ─────────────────────────────────────────────────────
_MAX_TTS_CHARS = 500  # 单次 TTS 建议上限
_MAX_RETRIES = 3       # 最大重试次数
# Characters that are pure punctuation/whitespace (no content)
_PUNCT_CHARS = set(
    ' \t\n\r\xa0　'
    '，。！？、；：""''」「『』【】…—·'
    '.,!?;:()[]-'
    '"\''
)

def _is_punct_only(text: str) -> bool:
    """Check if text contains only whitespace/punctuation (no meaningful content)."""
    if not text or not text.strip():
        return True
    return all(ch in _PUNCT_CHARS or ch.isspace() for ch in text)


def _clean_text(text: str) -> list[str]:
    """
    清洗文本，返回可安全合成的片段列表。
    - 过滤纯标点/空白
    - 超长文本按句子边界分割
    """
    text = text.strip()
    if not text or _is_punct_only(text):
        return []
    if len(text) <= _MAX_TTS_CHARS:
        return [text]

    # 按句子边界分割
    chunks, current = [], ""
    for sent in re.split(r'(?<=[。！？\n.!?])', text):
        if len(current) + len(sent) > _MAX_TTS_CHARS:
            if current:
                chunks.append(current.strip())
            current = sent
        else:
            current += sent
    if current.strip():
        chunks.append(current.strip())
    return [c for c in chunks if c and not _is_punct_only(c)]


async def _synthesize_chunk(text: str, voice: str, rate: str, pitch: str, out_path: str):
    """合成单个文本片段，失败自动重试（指数退避）。"""
    for attempt in range(_MAX_RETRIES):
        try:
            communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
            await communicate.save(out_path)
            return
        except Exception as e:
            if attempt == _MAX_RETRIES - 1:
                raise
            await asyncio.sleep(2 ** attempt)


async def _synthesize_all(
    text: str,
    voice: str,
    rate: str,
    pitch: str,
    output_path: str,
    progress_cb: Callable[[float, str], None] | None = None,
):
    """异步合成主流程：分段 → 逐段合成 → 拼接导出。"""
    chunks = _clean_text(text)
    if not chunks:
        raise ValueError("文本为空或仅含标点符号，无法合成")

    tmpdir = tempfile.mkdtemp()
    paths = []

    try:
        for i, chunk in enumerate(chunks):
            out = os.path.join(tmpdir, f"chunk_{i:04d}.mp3")
            await _synthesize_chunk(chunk, voice, rate, pitch, out)
            paths.append(out)

            if progress_cb:
                progress_cb((i + 1) / len(chunks), f"正在合成第 {i+1}/{len(chunks)} 段...")

            # 避免触发限流
            if i < len(chunks) - 1:
                await asyncio.sleep(0.3)

        # 拼接音频
        if progress_cb:
            progress_cb(0.95, "正在拼接音频...")

        combined = AudioSegment.empty()
        for p in paths:
            combined += AudioSegment.from_mp3(p)

        os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
        combined.export(output_path, format="mp3", bitrate="192k")

        if progress_cb:
            progress_cb(1.0, "合成完成！")

    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def synthesize(
    text: str,
    voice: str,
    rate: str = "+0%",
    pitch: str = "+0Hz",
    output_path: str = "output.mp3",
    progress_cb: Callable[[float, str], None] | None = None,
):
    """
    同步接口：合成文本为 MP3 音频。

    Args:
        text:        要合成的文本内容
        voice:       语音 ShortName（如 "zh-CN-XiaoxiaoNeural"）
        rate:        语速，格式如 "+20%" 或 "-10%"
        pitch:       音调，格式如 "+5Hz" 或 "-10Hz"
        output_path: 输出 MP3 文件路径
        progress_cb: 进度回调 (0.0~1.0, 描述文本)

    Returns:
        output_path

    Raises:
        ValueError: 文本为空
        Exception:  合成失败
    """
    asyncio.run(_synthesize_all(text, voice, rate, pitch, output_path, progress_cb))
    return output_path


def get_audio_duration(file_path: str) -> float:
    """获取音频文件时长（秒）。"""
    audio = AudioSegment.from_file(file_path)
    return len(audio) / 1000.0


# ─────────────────────────────────────────────────────
# 异步合成线程包装（供 GUI 使用，避免阻塞主线程）
# ─────────────────────────────────────────────────────
class SynthesisThread(threading.Thread):
    """
    合成线程，在后台运行 asyncio 事件循环。
    GUI 通过轮询 `finished` / `error` / `progress` 获取状态。
    """

    def __init__(
        self, text: str, voice: str, rate: str, pitch: str, output_path: str,
    ):
        super().__init__(daemon=True)
        self.text = text
        self.voice = voice
        self.rate = rate
        self.pitch = pitch
        self.output_path = output_path

        self.finished = False
        self.error: str | None = None
        self.progress = 0.0
        self.status_text = "准备中..."

    def run(self):
        def _progress(v: float, desc: str):
            self.progress = v
            self.status_text = desc

        try:
            synthesize(
                text=self.text,
                voice=self.voice,
                rate=self.rate,
                pitch=self.pitch,
                output_path=self.output_path,
                progress_cb=_progress,
            )
            self.finished = True
            self.progress = 1.0
            self.status_text = "合成完成！"
        except Exception as e:
            self.error = str(e)
            self.status_text = f"合成失败: {e}"
