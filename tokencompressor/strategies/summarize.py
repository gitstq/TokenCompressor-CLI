"""
智能摘要压缩策略
基于 TF-IDF 和位置加权的关键句提取压缩
"""

import re
import math
from collections import Counter
from typing import List, Tuple
from .base import CompressStrategy, CompressionResult


class SmartSummarizeStrategy(CompressStrategy):
    """智能摘要策略 - 提取关键句生成紧凑摘要"""

    def __init__(self, ratio: float = 0.5):
        """
        Args:
            ratio: 目标压缩比（0.0-1.0），0.5 表示压缩到原内容的 50%
        """
        super().__init__(
            name="summarize",
            description=f"智能提取关键信息 (目标压缩比: {ratio:.0%})"
        )
        self.ratio = max(0.1, min(1.0, ratio))

    def _tokenize_words(self, text: str) -> List[str]:
        """简易分词（中英文混合）"""
        # 提取中文字符序列
        chinese_words = re.findall(r'[\u4e00-\u9fff\u3400-\u4dbf]{2,4}', text)
        # 提取英文单词
        english_words = re.findall(r'[a-zA-Z]{2,}', text.lower())
        # 提取数字
        numbers = re.findall(r'\d+', text)
        return chinese_words + english_words + numbers

    def _compute_tfidf_scores(self, sentences: List[str]) -> List[float]:
        """计算每个句子的 TF-IDF 加权分数"""
        if not sentences:
            return []

        # 分词统计
        sent_words = [self._tokenize_words(s) for s in sentences]
        word_doc_count: Counter = Counter()

        for words in sent_words:
            word_doc_count.update(set(words))

        total_docs = len(sentences)
        scores = []

        for i, words in enumerate(sent_words):
            if not words:
                scores.append(0.0)
                continue

            # TF 分数 - 关键词密度
            word_freq = Counter(words)
            tf_score = sum(word_freq.values()) / max(len(words), 1)

            # 位置权重 - 开头和结尾的句子更重要
            pos_weight = 1.0
            if i / max(len(sentences) - 1, 1) < 0.2:
                pos_weight = 1.5  # 前20%
            elif i / max(len(sentences) - 1, 1) > 0.8:
                pos_weight = 1.3  # 后20%

            # 长度权重 - 过短的句子权重低
            len_weight = min(1.0, len(sentences[i]) / 50)
            len_weight = max(0.3, len_weight)

            # IDF 加权
            idf_sum = sum(
                math.log((total_docs + 1) / (word_doc_count.get(w, 0) + 1) + 1)
                for w in words
            )

            score = tf_score * pos_weight * len_weight * idf_sum
            scores.append(score)

        return scores

    def compress(self, text: str, **kwargs) -> CompressionResult:
        if not text:
            return CompressionResult(
                original_text=text,
                compressed_text=text,
                strategy_name=self.name
            )

        target_ratio = kwargs.get("ratio", self.ratio)
        sentences = self.split_sentences(text)

        if len(sentences) <= 3:
            # 太短的文本直接返回
            return CompressionResult(
                original_text=text,
                compressed_text=text,
                strategy_name=self.name,
                original_chars=len(text),
                compressed_chars=len(text),
                details={"note": "text too short, no compression applied"}
            )

        scores = self._compute_tfidf_scores(sentences)
        n_keep = max(2, int(len(sentences) * target_ratio))

        # 按分数排序选择top-N个句子，保持原文顺序
        ranked = sorted(
            enumerate(scores), key=lambda x: x[1], reverse=True
        )
        keep_indices = set(idx for idx, _ in ranked[:n_keep])
        kept = [
            sentences[i] for i in range(len(sentences))
            if i in keep_indices
        ]

        result = ''.join(kept).strip()

        return CompressionResult(
            original_text=text,
            compressed_text=result,
            strategy_name=self.name,
            original_chars=len(text),
            compressed_chars=len(result),
            details={
                "original_sentences": len(sentences),
                "kept_sentences": len(kept),
                "target_ratio": target_ratio,
            }
        )