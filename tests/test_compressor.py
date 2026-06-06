"""
TokenCompressor-CLI 测试套件
"""

import os
import sys
import json
import tempfile

# 添加项目根目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from tokencompressor.compressor import TokenCompressor, create_compressor
from tokencompressor.strategies import (
    KeywordExtractStrategy, DeduplicationStrategy,
    SmartSummarizeStrategy, AggressiveCompressStrategy,
    CompressionResult,
)
from tokencompressor.tokenizers import (
    create_tokenizer, estimate_tokens_quick,
    get_supported_models, CLMTokenizer, OpenAITokenizer,
)
from tokencompressor.utils import format_cost, format_bytes, generate_report


class TestTokenizers:
    """Token 估算器测试"""

    def test_openai_tokenizer(self):
        tok = OpenAITokenizer("gpt-4o")
        assert tok.estimate_tokens("Hello, world!") > 0
        assert tok.estimate_tokens("你好世界") > 0
        assert tok.estimate_tokens("") == 0

    def test_glm_tokenizer(self):
        tok = CLMTokenizer("glm-5.1")
        tokens_en = tok.estimate_tokens("Hello, world! This is a test.")
        tokens_zh = tok.estimate_tokens("你好世界，这是一段测试文本。")
        assert tokens_en > 0
        assert tokens_zh > 0

    def test_factory(self):
        tok = create_tokenizer("glm-5.1")
        assert isinstance(tok, CLMTokenizer)
        tok2 = create_tokenizer("gpt-4o")
        assert isinstance(tok2, OpenAITokenizer)
        tok3 = create_tokenizer("unknown-model")
        assert tok3 is not None

    def test_quick_estimate(self):
        assert estimate_tokens_quick("") == 0
        assert estimate_tokens_quick("test") == 1
        assert estimate_tokens_quick("你好") >= 1

    def test_supported_models(self):
        models = get_supported_models()
        assert len(models) > 0
        assert "glm-5.1" in models

    def test_cost_estimate(self):
        tok = OpenAITokenizer("gpt-4o")
        cost = tok.estimate_cost(1000)
        assert cost > 0


class TestStrategies:
    """压缩策略测试"""

    def setup_method(self):
        self.sample_zh = (
            "那么，首先让我们来探讨一下关于人工智能这个非常热门的话题。"
            "实际上，人工智能技术正在深刻地改变着我们的日常生活。"
            "值得一提的是，深度学习算法在这方面发挥了非常重要的关键作用。"
            "另外，我们还需要注意到算力基础设施的持续进步。"
            "总而言之，这是一个充满机遇和挑战的时代。"
        )
        self.sample_en = (
            "So, let's talk about artificial intelligence, which is a very hot topic. "
            "Actually, AI technology is profoundly changing our daily lives. "
            "It is worth mentioning that deep learning algorithms play a very important role. "
            "Furthermore, we also need to pay attention to the continuous progress of computing infrastructure. "
            "In conclusion, this is an era full of opportunities and challenges."
        )

    def test_keyword_strategy_zh(self):
        strategy = KeywordExtractStrategy()
        result = strategy.compress(self.sample_zh)
        assert result.compressed_chars <= result.original_chars
        assert result.strategy_name == "keyword"

    def test_keyword_strategy_en(self):
        strategy = KeywordExtractStrategy()
        result = strategy.compress(self.sample_en)
        assert result.compressed_chars <= result.original_chars

    def test_dedup_strategy(self):
        text = "第一段重要内容。\n\n第一段重要内容。\n\n第二段不同内容。"
        strategy = DeduplicationStrategy()
        result = strategy.compress(text)
        # 去重后应该少于原文
        assert result.compressed_chars < result.original_chars

    def test_summarize_strategy(self):
        text = "第一句。第二句也很重要。第三句是核心内容。第四句补充说明。第五句收尾。"
        strategy = SmartSummarizeStrategy(ratio=0.5)
        result = strategy.compress(text)
        assert result.compressed_chars <= result.original_chars

    def test_aggressive_strategy(self):
        text = "正常内容\n# 注释内容\n// 另一种注释\nhttps://example.com\nnormal@email.com"
        strategy = AggressiveCompressStrategy()
        result = strategy.compress(text)
        assert "[URL]" in result.compressed_text or "[EMAIL]" in result.compressed_text

    def test_empty_text(self):
        for Strategy in [KeywordExtractStrategy, DeduplicationStrategy,
                         SmartSummarizeStrategy, AggressiveCompressStrategy]:
            s = Strategy()
            r = s.compress("")
            assert r.compressed_text == ""


class TestCompressor:
    """核心引擎测试"""

    def setup_method(self):
        self.compressor = create_compressor(model_name="glm-5.1")
        self.sample = (
            "那么，首先让我们来探讨一下人工智能这个话题。"
            "实际上，人工智能技术正在深刻地改变着日常生活的方方面面。"
            "值得一提的是，深度学习算法的发展起到了至关重要的推动作用。"
        )

    def test_compress_text(self):
        result = self.compressor.compress(self.sample)
        assert isinstance(result, CompressionResult)
        assert result.original_text == self.sample
        assert len(result.compressed_text) > 0
        assert result.original_tokens > 0
        assert result.compressed_tokens > 0

    def test_compress_without_model(self):
        c = create_compressor(model_name="auto")
        result = c.compress(self.sample)
        assert result.original_tokens > 0

    def test_specific_strategies(self):
        result = self.compressor.compress(
            self.sample,
            strategies=["keyword"]
        )
        assert "keyword" in result.strategy_name

    def test_report_generation(self):
        result = self.compressor.compress(self.sample)
        report = self.compressor.report(result)
        assert "Compression Report" in report
        assert result.saved_percent is not None

    def test_compress_empty(self):
        result = self.compressor.compress("")
        assert result.compressed_text == ""

    def test_register_strategy(self):
        compressor = create_compressor()
        class DummyStrategy(KeywordExtractStrategy):
            pass
        compressor.register_strategy("dummy", DummyStrategy())
        assert "dummy" in compressor.get_strategies()


class TestUtils:
    """工具函数测试"""

    def test_format_bytes(self):
        assert "B" in format_bytes(100)
        assert "KB" in format_bytes(2048)
        assert "MB" in format_bytes(1024 * 1024 * 2)

    def test_format_cost(self):
        assert "$" in format_cost(0.001)
        assert "$" in format_cost(1.5)

    def test_report_with_details(self):
        r = CompressionResult(
            original_text="hello",
            compressed_text="hi",
            strategy_name="test",
            original_chars=5,
            compressed_chars=2,
            details={"test_key": "test_value"},
        )
        report = generate_report(
            r.original_text, r.compressed_text,
            r.strategy_name, "gpt-4o",
            r.original_tokens, r.compressed_tokens,
            details=r.details,
        )
        assert "Test Key" in report or "test_key" in report