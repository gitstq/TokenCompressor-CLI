"""
文本去重压缩策略
检测并移除重复/近似重复的句子和段落
"""

from typing import List, Set
from .base import CompressStrategy, CompressionResult


class DeduplicationStrategy(CompressStrategy):
    """去重策略 - 移除内容和语义上的重复片段"""

    def __init__(self):
        super().__init__(
            name="dedup",
            description="检测并移除重复和近似重复的内容"
        )

    def _simple_hash(self, text: str) -> str:
        """简单归一化哈希用于去重比较"""
        # 转小写、去空格、去标点
        normalized = ''.join(c.lower() for c in text if c.isalnum() or c.isspace())
        return ' '.join(normalized.split())

    def _dedup_sentences(self, sentences: List[str]) -> List[str]:
        """句子级去重"""
        seen: Set[str] = set()
        result = []
        for s in sentences:
            key = self._simple_hash(s)
            # 忽略过短的句子
            if len(key) < 3:
                result.append(s)
                continue
            if key not in seen:
                seen.add(key)
                result.append(s)
        return result

    def _dedup_paragraphs(self, paragraphs: List[str]) -> List[str]:
        """段落级去重"""
        seen: Set[str] = set()
        # 存储段落和其简化版本用于模糊去重
        result = []
        for p in paragraphs:
            key_words = set(self._simple_hash(p).split())
            # 检查是否有显著重叠
            is_duplicate = False
            for seen_key_words in seen:
                if len(key_words) > 0 and len(key_words & seen_key_words) / max(len(key_words), 1) > 0.7:
                    is_duplicate = True
                    break
            if not is_duplicate:
                seen.add(frozenset(key_words))
                result.append(p)
        return result

    def compress(self, text: str, **kwargs) -> CompressionResult:
        if not text:
            return CompressionResult(
                original_text=text,
                compressed_text=text,
                strategy_name=self.name
            )

        sentences = self.split_sentences(text)
        deduped_sentences = self._dedup_sentences(sentences)
        text_after_sentence = ''.join(deduped_sentences)

        paragraphs = self.split_paragraphs(text_after_sentence)
        deduped_paras = self._dedup_paragraphs(paragraphs)
        result = '\n\n'.join(deduped_paras)

        return CompressionResult(
            original_text=text,
            compressed_text=result,
            strategy_name=self.name,
            original_chars=len(text),
            compressed_chars=len(result),
            details={
                "original_sentences": len(sentences),
                "deduped_sentences": len(deduped_sentences),
                "original_paragraphs": len(paragraphs),
                "deduped_paragraphs": len(deduped_paras),
            }
        )