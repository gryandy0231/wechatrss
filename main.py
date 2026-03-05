#!/usr/bin/env python3
"""
微信公众号文章批量下载器 - 主程序入口
"""

import sys
import argparse
from pathlib import Path
from wechat_downloader import WeChatArticleDownloader
from config_manager import load_config


def read_urls_from_file(file_path):
    """从文件中读取文章链接"""
    urls = []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#"):
                    urls.append(line)
        return urls
    except Exception as e:
        print(f"读取文件失败: {e}")
        return []


def main():
    parser = argparse.ArgumentParser(
        description="微信公众号文章批量下载器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  1. 下载单篇文章:
     python main.py -u "https://mp.weixin.qq.com/s/xxx"
  
  2. 批量下载多篇文章:
     python main.py -u "url1" -u "url2" -u "url3"
  
  3. 从文件读取链接批量下载:
     python main.py -f urls.txt
  
  4. 指定输出目录:
     python main.py -u "url" -o my_articles
        """,
    )

    parser.add_argument(
        "-u", "--url", action="append", help="微信公众号文章链接 (可多次指定)"
    )

    parser.add_argument("-f", "--file", help="包含文章链接的文件路径 (每行一个链接)")

    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="输出目录 (默认从配置文件读取，或 articles)",
    )

    parser.add_argument(
        "-t",
        "--type",
        choices=["md", "html"],
        default=None,
        help="下载文件格式 (默认从配置文件读取，或 md)",
    )

    args = parser.parse_args()

    urls = []

    if args.url:
        urls.extend(args.url)

    if args.file:
        file_urls = read_urls_from_file(args.file)
        urls.extend(file_urls)

    if not urls:
        print("错误: 未提供任何文章链接!")
        print("使用 --help 查看使用方法")
        sys.exit(1)

    # 加载配置文件
    config = load_config()

    # 命令行参数优先于配置文件
    output_dir = args.output if args.output else config.get("output_dir", "articles")
    file_format = args.type if args.type else config.get("default_format", "md")

    print(f"准备下载 {len(urls)} 篇文章...")
    print(f"输出目录: {output_dir}")
    print(f"文件格式: {file_format}")
    print("-" * 50)

    downloader = WeChatArticleDownloader(output_dir=output_dir)
    success_count = downloader.download_articles(urls, format=file_format)

    print("\n" + "=" * 50)
    print(f"任务结束: 成功 {success_count} 篇, 失败 {len(urls) - success_count} 篇")


if __name__ == "__main__":
    main()
