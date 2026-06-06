"""
关键词提取压缩策略
保留文本中最关键的信息，去除冗余内容
"""

import re
from .base import CompressStrategy, CompressionResult


class KeywordExtractStrategy(CompressStrategy):
    """关键词提取策略 - 保留关键信息，去除冗余修饰"""

    def __init__(self):
        super().__init__(
            name="keyword",
            description="提取关键信息，去除冗余修饰和填充词"
        )

        # 中文常见冗余词
        self._zh_fillers = [
            '那么', '然后', '就是', '这个', '那个', '其实', '当然',
            '另外', '此外', '而且', '并且', '然而', '不过', '但是',
            '因为', '所以', '如果', '虽然', '由于', '因此', '总之',
            '也就是说', '换句话说', '众所周知', '值得一提的是',
            '需要注意的是', '毋庸置疑', '毫无疑问',
            '在此基础上', '从某种意义上说', '在很大程度上',
            '实际上', '本质上', '从某种程度来说',
            '我们', '大家', '各位',
        ]

        # 英文常见冗余词
        _en_fillers = [
            r'\bactually\b', r'\bbasically\b', r'\bessentially\b',
            r'\bfrankly\b', r'\bhonestly\b', r'\bseriously\b',
            r'\bliterally\b', r'\bquite\b', r'\brather\b',
            r'\bsomewhat\b', r'\bvery\b', r'\breally\b',
            r'\bjust\b', r'\bwell\b', r'\bso\b',
            r'\bimportantly\b', r'\bnotably\b',
            r'\bneedless to say\b', r'\bit goes without saying\b',
            r'\bin other words\b', r'\bmoreover\b',
            r'\bfurthermore\b', r'\bnevertheless\b',
        ]
        self._en_pattern = re.compile('|'.join(_en_fillers), re.IGNORECASE)

        # 重复标点清理
        self._punct_pattern = re.compile(r'([。！？，、；：.!?,;:])\1+')
        self._space_pattern = re.compile(r'[ \t]+')
        self._empty_line_pattern = re.compile(r'\n{3,}')

    def _clean_zh_fillers(self, text: str) -> str:
        """清理中文冗余填充词"""
        for filler in self._zh_fillers:
            # 只删除作为独立词的填充词（前后有标点或空格边界）
            text = re.sub(
                rf'(?<=[，。！？、；：\n\s]){re.escape(filler)}(?=[，。！？、；：\n\s])',
                '',
                text
            )
        return text

    def compress(self, text: str, **kwargs) -> CompressionResult:
        if not text:
            return CompressionResult(
                original_text=text,
                compressed_text=text,
                strategy_name=self.name
            )

        result = text

        # 1. 清理中文填充词
        result = self._clean_zh_fillers(result)

        # 2. 清理英文填充词
        result = self._en_pattern.sub('', result)

        # 3. 清理重复标点
        result = self._punct_pattern.sub(r'\1', result)

        # 4. 规范化空白
        result = self._space_pattern.sub(' ', result)
        result = self._empty_line_pattern.sub('\n\n', result)

        # 5. 去除纯修饰性独立短句（过长对话中的"好的"、"明白了"等）
        lines = result.split('\n')
        cleaned_lines = []
        for line in lines:
            stripped = line.strip()
            if stripped and len(stripped) > 4:
                cleaned_lines.append(line)
        result = '\n'.join(cleaned_lines)

        result = result.strip()

        return CompressionResult(
            original_text=text,
            compressed_text=result,
            strategy_name=self.name,
            original_chars=len(text),
            compressed_chars=len(result),
            details={
                "zh_fillers_removed": len(text) - len(result),
            }
        )