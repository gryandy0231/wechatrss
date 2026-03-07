#!/usr/bin/env python3
"""
微信公众号文章批量下载器 - 主程序入口
"""

import sys
import re
import argparse
from pathlib import Path
from wechat_downloader import WeChatArticleDownloader


def read_urls_from_file(file_path):
    """从文件中读取文章链接，支持普通文本文件和 Markdown 文件"""
    urls = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 提取所有 URL，支持 Markdown 链接格式 [text](url) 和纯 URL
        url_pattern = r'(?:\[.*?\]\()?((?:https?://)[^\s\)]+)(?:\))?'
        matches = re.findall(url_pattern, content)
        
        for url in matches:
            url = url.strip()
            if url:
                urls.append(url)
        
        return urls
    except Exception as e:
        print(f"读取文件失败: {e}")
        return []


def main():
    parser = argparse.ArgumentParser(
        description='微信公众号文章批量下载器',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  1. 下载单篇文章:
     python main.py -u "https://mp.weixin.qq.com/s/xxx"
  
  2. 批量下载多篇文章:
     python main.py -u "url1" -u "url2" -u "url3"
  
  3. 从文件读取链接批量下载 (支持 .txt 和 .md 文件):
     python main.py -f urls.txt
     python main.py -f articles.md
  
  4. 指定输出目录:
     python main.py -u "url" -o my_articles
  
  5. 指定下载格式 (md 或 html):
     python main.py -u "url" -t html
     python main.py -u "url" -t md
        """
    )
    
    parser.add_argument(
        '-u', '--url',
        action='append',
        help='微信公众号文章链接 (可多次指定)'
    )
    
    parser.add_argument(
        '-f', '--file',
        help='包含文章链接的文件路径 (支持 .txt 和 .md 文件)'
    )
    
    parser.add_argument(
        '-o', '--output',
        default='articles',
        help='输出目录 (默认: articles)'
    )
    
    parser.add_argument(
        '-t', '--type',
        choices=['md', 'html'],
        default='md',
        help='下载文件格式 (默认: md)'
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
    
    print(f"准备下载 {len(urls)} 篇文章...")
    print(f"输出目录: {args.output}")
    print(f"文件格式: {args.type}")
    print("-" * 50)
    
    downloader = WeChatArticleDownloader(output_dir=args.output)
    success_count = downloader.download_articles(urls, format=args.type)
    
    print("\n" + "=" * 50)
    print(f"任务结束: 成功 {success_count} 篇, 失败 {len(urls) - success_count} 篇")


if __name__ == '__main__':
    main()
