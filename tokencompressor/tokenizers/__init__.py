"""
Tokenizer 基类与工厂函数
支持 GLM-5.1 / OpenAI / Claude 等模型的 Token 估算
"""

import re
import math
from abc import ABC, abstractmethod


class BaseTokenizer(ABC):
    """Token 估算器基类"""

    def __init__(self, model_name: str):
        self.model_name = model_name

    @abstractmethod
    def estimate_tokens(self, text: str) -> int:
        """估算文本的 Token 数量"""
        ...

    @abstractmethod
    def estimate_cost(self, token_count: int, is_input: bool = True) -> float:
        """估算 Token 成本 (USD)"""
        ...

    def describe(self) -> str:
        """返回模型描述"""
        return f"{self.model_name} Tokenizer"


class OpenAITokenizer(BaseTokenizer):
    """OpenAI GPT-4o 系列 Token 估算器
    参考: tiktoken 的 cl100k_base 编码规则
    英文: 约 1 token / 4 chars
    中文: 约 1 token / 1.5 chars
    通用: 约 1 token / 2 chars
    """

    _INPUT_PRICE_PER_1K = 0.0025  # GPT-4o input price per 1K tokens (USD)
    _OUTPUT_PRICE_PER_1K = 0.010  # GPT-4o output price per 1K tokens (USD)

    def estimate_tokens(self, text: str) -> int:
        if not text:
            return 0
        # 统计中文字符数量
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff\u3400-\u4dbf]', text))
        other_chars = len(text) - chinese_chars
        # 中文字符: ~1.5 chars/token, 其他字符: ~4 chars/token
        estimated = math.ceil(chinese_chars / 1.3 + other_chars / 4.0)
        return max(1, estimated)

    def estimate_cost(self, token_count: int, is_input: bool = True) -> float:
        price = self._INPUT_PRICE_PER_1K if is_input else self._OUTPUT_PRICE_PER_1K
        return (token_count / 1000) * price


class CLMTokenizer(BaseTokenizer):
    """GLM-5.1 / ChatGLM 系列 Token 估算器
    GLM 使用自家分词器，对中文友好
    中文: 约 1 token / 1.8 chars
    英文: 约 1 token / 3.5 chars
    """

    _INPUT_PRICE_PER_1K = 0.0005  # GLM-5.1 input price (参考价, USD)
    _OUTPUT_PRICE_PER_1K = 0.002  # GLM-5.1 output price (参考价, USD)

    def estimate_tokens(self, text: str) -> int:
        if not text:
            return 0
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff\u3400-\u4dbf]', text))
        other_chars = len(text) - chinese_chars
        # GLM 对中文更高效
        estimated = math.ceil(chinese_chars / 1.8 + other_chars / 3.5)
        return max(1, estimated)

    def estimate_cost(self, token_count: int, is_input: bool = True) -> float:
        price = self._INPUT_PRICE_PER_1K if is_input else self._OUTPUT_PRICE_PER_1K
        return (token_count / 1000) * price


class ClaudeTokenizer(BaseTokenizer):
    """Claude 系列 Token 估算器
    Claude 使用自家分词器
    中文: 约 1 token / 2 chars
    英文: 约 1 token / 3.5 chars
    """

    _INPUT_PRICE_PER_1K = 0.003  # Claude 3.5 Sonnet input price (USD)
    _OUTPUT_PRICE_PER_1K = 0.015  # Claude 3.5 Sonnet output price (USD)

    def estimate_tokens(self, text: str) -> int:
        if not text:
            return 0
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff\u3400-\u4dbf]', text))
        other_chars = len(text) - chinese_chars
        estimated = math.ceil(chinese_chars / 2.0 + other_chars / 3.5)
        return max(1, estimated)

    def estimate_cost(self, token_count: int, is_input: bool = True) -> float:
        price = self._INPUT_PRICE_PER_1K if is_input else self._OUTPUT_PRICE_PER_1K
        return (token_count / 1000) * price


class DeepSeekTokenizer(BaseTokenizer):
    """DeepSeek V3 / R1 系列 Token 估算器"""

    _INPUT_PRICE_PER_1K = 0.00027
    _OUTPUT_PRICE_PER_1K = 0.0011

    def estimate_tokens(self, text: str) -> int:
        if not text:
            return 0
        chinese_chars = len(re.findall(r'[\u4e00-\u9fff\u3400-\u4dbf]', text))
        other_chars = len(text) - chinese_chars
        estimated = math.ceil(chinese_chars / 1.6 + other_chars / 3.8)
        return max(1, estimated)

    def estimate_cost(self, token_count: int, is_input: bool = True) -> float:
        price = self._INPUT_PRICE_PER_1K if is_input else self._OUTPUT_PRICE_PER_1K
        return (token_count / 1000) * price


# Tokenizer 工厂
_TOKENIZER_MAP = {
    "gpt-4o": OpenAITokenizer,
    "gpt-4o-mini": OpenAITokenizer,
    "glm-5": CLMTokenizer,
    "glm-5.1": CLMTokenizer,
    "glm-4": CLMTokenizer,
    "claude-3.5": ClaudeTokenizer,
    "claude-3": ClaudeTokenizer,
    "claude-4": ClaudeTokenizer,
    "deepseek": DeepSeekTokenizer,
    "deepseek-v3": DeepSeekTokenizer,
    "deepseek-r1": DeepSeekTokenizer,
}


def create_tokenizer(model_name: str) -> BaseTokenizer:
    """根据模型名称创建对应的 Tokenizer"""
    for key, cls in _TOKENIZER_MAP.items():
        if key in model_name.lower():
            return cls(model_name)
    # 默认使用通用估算
    return OpenAITokenizer(model_name)


def get_supported_models() -> list:
    """返回支持的模型列表"""
    return sorted(set(k for k in _TOKENIZER_MAP.keys()))


def estimate_tokens_quick(text: str) -> int:
    """快速通用 Token 估算（不依赖模型）"""
    if not text:
        return 0
    chinese_chars = len(re.findall(r'[\u4e00-\u9fff\u3400-\u4dbf]', text))
    other_chars = len(text) - chinese_chars
    return max(1, math.ceil(chinese_chars / 1.5 + other_chars / 4.0))