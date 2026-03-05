#!/usr/bin/env python3
"""
微信公众号文章批量下载器
将微信公众号文章转换为 Markdown 格式并保存
"""

import os
import re
import time
import random
from datetime import datetime
from pathlib import Path

import requests
from bs4 import BeautifulSoup
import html2text
from fake_useragent import UserAgent
from tqdm import tqdm


class WeChatArticleDownloader:
    def __init__(self, output_dir="articles"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.ua = UserAgent()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        })

    def _resolve_sogou_link(self, url):
        """解析搜狗跳转链接"""
        try:
            if 'weixin.sogou.com/link' in url:
                response = self.session.get(url, timeout=30, allow_redirects=False)
                if 'Location' in response.headers:
                    location = response.headers['Location']
                    if 'mp.weixin.qq.com/s' in location:
                        return location
        except Exception as e:
            print(f"解析搜狗链接失败: {e}")
        return url

    def get_article_info(self, url):
        """获取文章基本信息"""
        try:
            url = self._resolve_sogou_link(url)
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            response.encoding = 'utf-8'
            soup = BeautifulSoup(response.text, 'lxml')
            
            title = self._extract_title(soup)
            author = self._extract_author(soup)
            publish_date = self._extract_publish_date(soup)
            content = self._extract_content(soup)
            
            return {
                'title': title,
                'author': author,
                'publish_date': publish_date,
                'content': content,
                'url': url
            }
        except Exception as e:
            print(f"获取文章信息失败: {e}")
            return None

    def _extract_title(self, soup):
        """提取文章标题"""
        title_tag = soup.find('h1', class_='rich_media_title') or soup.find('title')
        if title_tag:
            return title_tag.get_text(strip=True)
        return "未知标题"

    def _extract_author(self, soup):
        """提取公众号名称/作者"""
        author_tag = soup.find('a', id='js_name') or soup.find('span', class_='rich_media_meta_text')
        if author_tag:
            return author_tag.get_text(strip=True)
        return "未知作者"

    def _extract_publish_date(self, soup):
        """提取发布日期"""
        date_pattern = re.compile(r'\d{4}-\d{2}-\d{2}')
        script_tags = soup.find_all('script')
        for script in script_tags:
            if script.string:
                match = date_pattern.search(script.string)
                if match:
                    return match.group()
        return datetime.now().strftime('%Y-%m-%d')

    def _extract_content(self, soup):
        """提取文章正文内容"""
        content_div = soup.find('div', id='js_content')
        if content_div:
            content_div['style'] = 'visibility: visible !important; opacity: 1 !important;'
            
            # 处理图片：把 data-src 复制到 src
            for img in content_div.find_all('img'):
                if 'data-src' in img.attrs:
                    img['src'] = img['data-src']
                # 也处理 data-croporisrc 属性
                if 'data-croporisrc' in img.attrs and 'src' not in img.attrs:
                    img['src'] = img['data-croporisrc']
            
            return str(content_div)
        return ""

    def html_to_markdown(self, html_content):
        """将 HTML 内容转换为 Markdown"""
        h = html2text.HTML2Text()
        h.ignore_links = False
        h.ignore_images = False
        h.ignore_emphasis = False
        h.body_width = 0
        h.mark_code = True
        return h.handle(html_content)

    def sanitize_filename(self, filename):
        """清理文件名中的非法字符"""
        invalid_chars = r'[<>:"/\\|?*]'
        return re.sub(invalid_chars, '_', filename)

    def save_article(self, article_info, format='md'):
        """保存文章为 Markdown 或 HTML 格式"""
        if not article_info:
            return False
            
        title = article_info['title']
        safe_title = self.sanitize_filename(title)
        date = article_info['publish_date']
        
        if format == 'html':
            filename = f"{date}_{safe_title}.html"
            filepath = self.output_dir / filename
            return self._save_as_html(article_info, filepath)
        else:
            filename = f"{date}_{safe_title}.md"
            filepath = self.output_dir / filename
            return self._save_as_markdown(article_info, filepath)
    
    def _save_as_markdown(self, article_info, filepath):
        """保存文章为 Markdown 格式"""
        md_content = self.html_to_markdown(article_info['content'])
        
        full_content = f"# {article_info['title']}\n\n"
        full_content += f"**作者**: {article_info['author']}\n\n"
        full_content += f"**发布日期**: {article_info['publish_date']}\n\n"
        full_content += f"**原文链接**: {article_info['url']}\n\n"
        full_content += "---\n\n"
        full_content += md_content
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(full_content)
            print(f"文章已保存: {filepath}")
            return True
        except Exception as e:
            print(f"保存文章失败: {e}")
            return False
    
    def _save_as_html(self, article_info, filepath):
        """保存文章为 HTML 格式"""
        html_template = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        * {{
            box-sizing: border-box;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
            max-width: 760px;
            margin: 0 auto;
            padding: 40px 20px;
            line-height: 1.8;
            color: #333;
            background-color: #f8f9fa;
        }}
        .container {{
            background-color: white;
            padding: 40px;
            border-radius: 12px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        }}
        .header {{
            border-bottom: 2px solid #e9ecef;
            padding-bottom: 24px;
            margin-bottom: 32px;
        }}
        .title {{
            font-size: 28px;
            font-weight: 700;
            margin-bottom: 16px;
            line-height: 1.4;
            color: #1a1a1a;
        }}
        .meta {{
            color: #6c757d;
            font-size: 14px;
        }}
        .meta p {{
            margin: 8px 0;
        }}
        .meta a {{
            color: #0d6efd;
            text-decoration: none;
        }}
        .meta a:hover {{
            text-decoration: underline;
        }}
        .content {{
            font-size: 17px;
            line-height: 1.8;
            color: #212529;
        }}
        .content * {{
            visibility: visible !important;
            opacity: 1 !important;
        }}
        .content img {{
            max-width: 100%;
            height: auto;
            display: block;
            margin: 20px auto;
            border-radius: 8px;
        }}
        .content p {{
            margin: 16px 0;
        }}
        .content section {{
            margin: 16px 0;
        }}
        .content span {{
            display: inline;
        }}
        .rich_media_content {{
            visibility: visible !important;
            opacity: 1 !important;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="title">{title}</div>
            <div class="meta">
                <p><strong>作者:</strong> {author}</p>
                <p><strong>发布日期:</strong> {publish_date}</p>
                <p><strong>原文链接:</strong> <a href="{url}" target="_blank">{url}</a></p>
            </div>
        </div>
        <div class="content">
            {content}
        </div>
    </div>
</body>
</html>
"""
        
        try:
            html_content = html_template.format(
                title=article_info['title'],
                author=article_info['author'],
                publish_date=article_info['publish_date'],
                url=article_info['url'],
                content=article_info['content']
            )
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(html_content)
            print(f"文章已保存: {filepath}")
            return True
        except Exception as e:
            print(f"保存文章失败: {e}")
            return False

    def download_single_article(self, url, format='md'):
        """下载单篇文章"""
        print(f"正在下载: {url}")
        article_info = self.get_article_info(url)
        if article_info:
            return self.save_article(article_info, format)
        return False

    def download_articles(self, urls, format='md'):
        """批量下载多篇文章"""
        success_count = 0
        
        for i, url in enumerate(tqdm(urls, desc="下载进度"), 1):
            print(f"\n正在处理第 {i}/{len(urls)} 篇文章...")
            if self.download_single_article(url, format):
                success_count += 1
            
            time.sleep(random.uniform(1, 3))
        
        print(f"\n下载完成! 成功: {success_count}/{len(urls)}")
        return success_count
