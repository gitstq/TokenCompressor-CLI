"""
统计与报告工具
"""

from typing import List, Optional
from ..tokenizers import estimate_tokens_quick


def format_bytes(n: int) -> str:
    """格式化字节数"""
    if n < 1024:
        return f"{n} B"
    elif n < 1024 * 1024:
        return f"{n / 1024:.1f} KB"
    return f"{n / 1024 / 1024:.1f} MB"


def format_cost(usd: float) -> str:
    """格式化成本"""
    if usd < 0.01:
        return f"${usd:.6f}"
    elif usd < 1:
        return f"${usd:.4f}"
    return f"${usd:.2f}"


def generate_report(
    original_text: str,
    compressed_text: str,
    strategy_name: str,
    model_name: Optional[str] = None,
    original_tokens: int = 0,
    compressed_tokens: int = 0,
    cost_saved: float = 0.0,
    details: Optional[dict] = None,
) -> str:
    """生成压缩报告"""
    og_chars = len(original_text)
    cp_chars = len(compressed_text)
    og_tokens = original_tokens or estimate_tokens_quick(original_text)
    cp_tokens = compressed_tokens or estimate_tokens_quick(compressed_text)

    ratio = (1 - cp_tokens / max(og_tokens, 1)) * 100

    report = [
        "╔══════════════════════════════════════════╗",
        "║         Token Compression Report          ║",
        "╚══════════════════════════════════════════╝",
        "",
        f"  Strategy    : {strategy_name}",
        f"  Model       : {model_name or 'Auto'}",
        "",
        "  ┌─ Before Compression ──────────────────┐",
        f"  │ Characters : {format_bytes(og_chars):>16} │",
        f"  │ Tokens     : {og_tokens:>16,} │",
        "  └─────────────────────────────────────────┘",
        "",
        "  ┌─ After Compression ───────────────────┐",
        f"  │ Characters : {format_bytes(cp_chars):>16} │",
        f"  │ Tokens     : {cp_tokens:>16,} │",
        "  └─────────────────────────────────────────┘",
        "",
        f"  Compression Ratio : {ratio:.1f}%",
        f"  Tokens Saved      : {og_tokens - cp_tokens:,}",
        f"  Cost Saved        : {format_cost(cost_saved)}",
        "",
    ]

    if details:
        report.append("  ┌─ Strategy Details ───────────────────┐")
        for key, value in details.items():
            key_display = key.replace('_', ' ').title()
            report.append(f"  │ {key_display:<22}: {str(value):>10} │")
        report.append("  └─────────────────────────────────────────┘")

    report.append("")
    report.append("  ⚡ Tip: Combine multiple strategies for better results!")
    report.append("")

    return '\n'.join(report)