"""
压缩策略基类与数据结构
"""

import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Dict, Optional


@dataclass
class CompressionResult:
    """压缩结果"""
    original_text: str
    compressed_text: str
    strategy_name: str
    original_tokens: int = 0
    compressed_tokens: int = 0
    compression_ratio: float = 0.0
    original_chars: int = 0
    compressed_chars: int = 0
    cost_saved: float = 0.0
    details: Dict = field(default_factory=dict)

    @property
    def saved_percent(self) -> str:
        """压缩百分比"""
        if self.original_tokens == 0:
            return "0%"
        pct = (1 - self.compressed_tokens / self.original_tokens) * 100
        return f"{pct:.1f}%"


class CompressStrategy(ABC):
    """压缩策略基类"""

    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description

    @abstractmethod
    def compress(self, text: str, **kwargs) -> CompressionResult:
        """执行压缩"""
        ...

    def estimate_chinese_ratio(self, text: str) -> float:
        """估算文本中中文字符占比"""
        if not text:
            return 0.0
        chinese = len(re.findall(r'[\u4e00-\u9fff\u3400-\u4dbf]', text))
        return chinese / len(text)

    def split_sentences(self, text: str) -> List[str]:
        """将文本分割为句子列表"""
        # 支持中英文标点
        sentences = re.split(r'(?<=[。！？；\n.!?;])\s*', text)
        return [s.strip() for s in sentences if s.strip()]

    def split_paragraphs(self, text: str) -> List[str]:
        """将文本分割为段落"""
        paragraphs = re.split(r'\n\s*\n', text)
        return [p.strip() for p in paragraphs if p.strip()]