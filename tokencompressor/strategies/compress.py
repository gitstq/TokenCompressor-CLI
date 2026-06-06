"""
激进压缩策略
移除代码注释、日志噪声、格式化空格、URL 等低信息密度内容
"""

import re
from .base import CompressStrategy, CompressionResult


class AggressiveCompressStrategy(CompressStrategy):
    """激进压缩策略 - 移除低信息密度内容"""

    def __init__(self):
        super().__init__(
            name="aggressive",
            description="激进压缩，移除注释、日志、URL 等低价值内容"
        )

    def compress(self, text: str, **kwargs) -> CompressionResult:
        if not text:
            return CompressionResult(
                original_text=text,
                compressed_text=text,
                strategy_name=self.name
            )

        result = text

        # 1. 移除代码注释 (# 和 // 风格)
        result = re.sub(r'# .*$', '', result, flags=re.MULTILINE)
        result = re.sub(r'// .*$', '', result, flags=re.MULTILINE)

        # 2. 移除 URL
        result = re.sub(r'https?://\S+', '[URL]', result)

        # 3. 移除邮箱地址
        result = re.sub(r'\S+@\S+\.\S+', '[EMAIL]', result)

        # 4. 压缩多余空白
        result = re.sub(r'[ \t]+', ' ', result)
        result = re.sub(r'\n{3,}', '\n\n', result)

        # 5. 移除纯数字/符号行
        lines = result.split('\n')
        filtered = []
        for line in lines:
            stripped = line.strip()
            if not stripped:
                filtered.append(line)
                continue
            # 如果一行中数字和符号占比超过80%，移除
            alnum = sum(c.isalnum() for c in stripped)
            if alnum / max(len(stripped), 1) < 0.2:
                continue
            filtered.append(line)
        result = '\n'.join(filtered)

        # 6. 移除连续的重复字符（如 ----, ====）
        result = re.sub(r'(.)\1{4,}', r'\1\1\1', result)

        result = result.strip()

        return CompressionResult(
            original_text=text,
            compressed_text=result,
            strategy_name=self.name,
            original_chars=len(text),
            compressed_chars=len(result),
            details={
                "urls_shortened": len(re.findall(r'https?://\S+', text)),
            }
        )