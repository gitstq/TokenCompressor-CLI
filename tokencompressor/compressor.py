"""
TokenCompressor 核心引擎
整合多种压缩策略和 Token 估算器
"""

from typing import List, Optional, Dict
from .strategies import (
    CompressStrategy, CompressionResult,
    KeywordExtractStrategy, DeduplicationStrategy,
    SmartSummarizeStrategy, AggressiveCompressStrategy,
)
from .tokenizers import create_tokenizer, BaseTokenizer, get_supported_models
from .utils import generate_report


class TokenCompressor:
    """Token 压缩引擎主类"""

    def __init__(self, model_name: str = "auto"):
        """
        Args:
            model_name: 模型名称，用于 Token 估算和成本计算
        """
        self.model_name = model_name
        self.tokenizer: Optional[BaseTokenizer] = None
        if model_name and model_name.lower() != "auto":
            self.tokenizer = create_tokenizer(model_name)

        # 注册默认策略
        self._strategies: Dict[str, CompressStrategy] = {
            "keyword": KeywordExtractStrategy(),
            "dedup": DeduplicationStrategy(),
            "summarize": SmartSummarizeStrategy(),
            "aggressive": AggressiveCompressStrategy(),
        }

    def register_strategy(self, name: str, strategy: CompressStrategy) -> None:
        """注册自定义策略"""
        self._strategies[name] = strategy

    def get_strategies(self) -> Dict[str, CompressStrategy]:
        """获取所有已注册策略"""
        return dict(self._strategies)

    def get_strategy(self, name: str) -> Optional[CompressStrategy]:
        """获取指定名称的策略"""
        return self._strategies.get(name)

    def compress(
        self,
        text: str,
        strategies: Optional[List[str]] = None,
        **kwargs
    ) -> CompressionResult:
        """
        执行文本压缩

        Args:
            text: 待压缩文本
            strategies: 要使用的策略列表，默认使用全部
            **kwargs: 传递给策略的额外参数

        Returns:
            CompressionResult 包含压缩结果
        """
        if not text:
            return CompressionResult(
                original_text=text,
                compressed_text=text,
                strategy_name="none"
            )

        # 确定使用哪些策略
        active_strategies = []
        if strategies:
            for name in strategies:
                s = self._strategies.get(name)
                if s:
                    active_strategies.append(s)
        else:
            active_strategies = [
                self._strategies["keyword"],
                self._strategies["dedup"],
            ]

        if not active_strategies:
            # 默认使用 keyword + dedup
            active_strategies = [
                self._strategies["keyword"],
                self._strategies["dedup"],
            ]

        # 串行执行策略
        current_text = text
        strategy_names = []
        total_details = {}

        for strategy in active_strategies:
            strat_kwargs = kwargs.get(strategy.name, {})
            if isinstance(strat_kwargs, dict):
                result = strategy.compress(current_text, **strat_kwargs)
            else:
                result = strategy.compress(current_text)
            current_text = result.compressed_text
            strategy_names.append(strategy.name)
            if result.details:
                total_details.update(result.details)

        # 计算 Token 和成本
        original_tokens = 0
        compressed_tokens = 0
        cost_saved = 0.0

        if self.tokenizer:
            original_tokens = self.tokenizer.estimate_tokens(text)
            compressed_tokens = self.tokenizer.estimate_tokens(current_text)
            cost_before = self.tokenizer.estimate_cost(original_tokens, is_input=True)
            cost_after = self.tokenizer.estimate_cost(compressed_tokens, is_input=True)
            cost_saved = cost_before - cost_after
        else:
            from .tokenizers import estimate_tokens_quick
            original_tokens = estimate_tokens_quick(text)
            compressed_tokens = estimate_tokens_quick(current_text)

        return CompressionResult(
            original_text=text,
            compressed_text=current_text,
            strategy_name=" + ".join(strategy_names),
            original_tokens=original_tokens,
            compressed_tokens=compressed_tokens,
            original_chars=len(text),
            compressed_chars=len(current_text),
            cost_saved=cost_saved,
            details=total_details,
        )

    def report(self, result: CompressionResult) -> str:
        """生成压缩报告"""
        return generate_report(
            original_text=result.original_text,
            compressed_text=result.compressed_text,
            strategy_name=result.strategy_name,
            model_name=self.model_name,
            original_tokens=result.original_tokens,
            compressed_tokens=result.compressed_tokens,
            cost_saved=result.cost_saved,
            details=result.details,
        )


def create_compressor(model_name: str = "auto") -> TokenCompressor:
    """便捷工厂函数"""
    return TokenCompressor(model_name=model_name)