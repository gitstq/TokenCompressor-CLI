"""
TokenCompressor-CLI 命令行入口
支持文件/管道/交互式文本压缩
"""

import sys
import os
import argparse
import json
from typing import Optional, List

from . import __version__
from .compressor import TokenCompressor, create_compressor
from .tokenizers import get_supported_models
from .strategies import CompressionResult


def create_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        prog="tc",
        description="🚀 TokenCompressor-CLI - 智能文本Token压缩工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  tc -f input.txt                         # 压缩文件
  tc -t "需要压缩的文本内容"               # 压缩指定文本
  cat input.txt | tc                       # 管道输入压缩
  tc -f input.txt -m glm-5.1              # 按GLM-5.1模型估算Token
  tc -f input.txt -s keyword dedup        # 指定压缩策略
  tc -f input.txt -o output.txt           # 输出到文件
  tc -f input.txt --json                  # JSON格式输出
  tc --list-strategies                    # 查看所有策略
  tc --list-models                        # 查看支持模型
        """
    )

    # 输入来源
    input_group = parser.add_mutually_exclusive_group()
    input_group.add_argument(
        "-f", "--file",
        type=str,
        help="输入文件路径"
    )
    input_group.add_argument(
        "-t", "--text",
        type=str,
        help="直接输入文本"
    )
    input_group.add_argument(
        "--stdin",
        action="store_true",
        help="从标准输入读取 (默认行为)"
    )

    # 输出选项
    parser.add_argument(
        "-o", "--output",
        type=str,
        help="输出文件路径 (默认输出到终端)"
    )

    # 模式选项
    parser.add_argument(
        "-m", "--model",
        type=str,
        default="auto",
        help=f"目标模型 (默认: auto, 支持的模型: {', '.join(get_supported_models())})"
    )
    parser.add_argument(
        "-s", "--strategies",
        type=str,
        nargs="+",
        choices=["keyword", "dedup", "summarize", "aggressive"],
        help="压缩策略 (默认: keyword dedup)"
    )
    parser.add_argument(
        "--ratio",
        type=float,
        default=0.5,
        help="summarize 策略的目标压缩比 (0.0-1.0, 默认: 0.5)"
    )

    # 输出格式
    parser.add_argument(
        "--json",
        action="store_true",
        help="以 JSON 格式输出结果"
    )
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="只输出压缩后的文本，不输出报告"
    )

    # 信息选项
    parser.add_argument(
        "--list-strategies",
        action="store_true",
        help="列出所有可用的压缩策略"
    )
    parser.add_argument(
        "--list-models",
        action="store_true",
        help="列出所有支持的模型"
    )
    parser.add_argument(
        "-V", "--version",
        action="store_true",
        help="显示版本信息"
    )

    return parser


def read_input(file_path: Optional[str] = None) -> Optional[str]:
    """读取输入文本"""
    if file_path:
        if not os.path.exists(file_path):
            print(f"❌ 文件不存在: {file_path}", file=sys.stderr)
            sys.exit(1)
        with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
            return f.read()

    # 尝试从标准输入读取
    if not sys.stdin.isatty():
        return sys.stdin.read()

    return None


def output_result(
    result: CompressionResult,
    compressor: TokenCompressor,
    args: argparse.Namespace
) -> None:
    """输出结果"""
    if args.json:
        data = {
            "version": __version__,
            "model": args.model,
            "strategy": result.strategy_name,
            "original": {
                "chars": result.original_chars,
                "tokens": result.original_tokens,
            },
            "compressed": {
                "chars": result.compressed_chars,
                "tokens": result.compressed_tokens,
                "text": result.compressed_text,
            },
            "compression_ratio": f"{result.saved_percent}",
            "cost_saved": round(result.cost_saved, 8),
        }
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        else:
            print(json.dumps(data, ensure_ascii=False, indent=2))
    elif args.quiet:
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(result.compressed_text)
        else:
            print(result.compressed_text)
    else:
        # 完整报告
        report = compressor.report(result)
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                f.write(report + '\n')
                f.write("═" * 44 + "\n")
                f.write(result.compressed_text + '\n')
        else:
            print(report)
            print("  ┌─ Compressed Output ─────────────────┐")
            # 显示压缩后的内容（截取前500字符）
            preview = result.compressed_text[:500]
            if len(result.compressed_text) > 500:
                preview += "...\n  │  (truncated, use --quiet for full output)"
            for line in preview.split('\n'):
                print(f"  │ {line}")
            print("  └─────────────────────────────────────────┘")


def list_strategies() -> None:
    """列出所有策略"""
    compressor = create_compressor()
    strategies = compressor.get_strategies()
    print("╔══════════════════════════════════════════╗")
    print("║       Available Compression Strategies    ║")
    print("╚══════════════════════════════════════════╝")
    print()
    for name, strategy in strategies.items():
        print(f"  📦 {name}")
        print(f"     {strategy.description}")
        print()


def list_models() -> None:
    """列出所有支持的模型"""
    models = get_supported_models()
    print("╔══════════════════════════════════════════╗")
    print("║         Supported Models                 ║")
    print("╚══════════════════════════════════════════╝")
    print()
    for model in models:
        print(f"  🤖 {model}")
    print()


def main() -> None:
    """主入口"""
    parser = create_parser()
    args = parser.parse_args()

    # 信息命令
    if args.version:
        print(f"TokenCompressor-CLI v{__version__}")
        return
    if args.list_strategies:
        list_strategies()
        return
    if args.list_models:
        list_models()
        return

    # 读取输入
    text = args.text or read_input(args.file)

    if not text:
        # 尝试交互式输入
        print("📝 请输入要压缩的文本 (Ctrl+D 结束):", file=sys.stderr)
        try:
            text = sys.stdin.read()
        except KeyboardInterrupt:
            print("\n❌ 已取消", file=sys.stderr)
            sys.exit(0)

    if not text or not text.strip():
        print("❌ 未提供输入文本", file=sys.stderr)
        parser.print_help()
        sys.exit(1)

    # 创建压缩器
    compressor = create_compressor(model_name=args.model)

    # 构建策略参数
    kwargs = {}
    if "summarize" in (args.strategies or []):
        kwargs["summarize"] = {"ratio": args.ratio}

    # 执行压缩
    try:
        result = compressor.compress(text, strategies=args.strategies, **kwargs)
    except Exception as e:
        print(f"❌ 压缩失败: {e}", file=sys.stderr)
        sys.exit(1)

    # 输出结果
    output_result(result, compressor, args)


if __name__ == "__main__":
    main()