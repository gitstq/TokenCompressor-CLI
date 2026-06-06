"""
Token 压缩策略模块
提供多种智能压缩策略，可根据场景组合使用
"""

from .base import CompressionResult, CompressStrategy
from .keyword import KeywordExtractStrategy
from .dedup import DeduplicationStrategy
from .summarize import SmartSummarizeStrategy
from .compress import AggressiveCompressStrategy

__all__ = [
    "CompressionResult",
    "CompressStrategy",
    "KeywordExtractStrategy",
    "DeduplicationStrategy",
    "SmartSummarizeStrategy",
    "AggressiveCompressStrategy",
]