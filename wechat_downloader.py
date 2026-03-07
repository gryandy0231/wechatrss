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

    def get_article_info(self, url):
        """获取文章基本信息"""
        try:
            # 1. 首先尝试普通 requests
            response = self.session.get(url, timeout=30)
            response.raise_for_status()
            response.encoding = 'utf-8'
            
            # 2. 检查是否是 xiumius 网站
            if 'xiumius.cn' in url:
                return self._get_xiumius_article_info(response.text, url)
            
            # 3. 尝试使用 requests-html 获取动态内容
            from requests_html import HTMLSession
            html_session = HTMLSession()
            response = html_session.get(url, timeout=30)
            response.raise_for_status()
            
            # 执行 JavaScript
            response.html.render(timeout=20)
            
            # 获取渲染后的 HTML
            html_content = response.html.html
            soup = BeautifulSoup(html_content, 'lxml')
            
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
            # 如果所有方法都失败，使用普通 requests 作为最后的尝试
            try:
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
            except Exception as e2:
                print(f"获取文章信息失败: {e2}")
                return None
    
    def _get_xiumius_article_info(self, html_content, url):
        """获取 xiumius 网站的文章信息"""
        import json
        import re
        
        # 提取 injectedData
        injected_data_pattern = r'injectedData\.([a-zA-Z0-9_]+)\s*=\s*JSON\.parse\(decodeURIComponent\(([^)]+)\)\)'
        matches = re.findall(injected_data_pattern, html_content)
        
        injected_data = {}
        for key, value in matches:
            try:
                # 移除引号
                value = value.strip('"')
                # 解码
                import urllib.parse
                json_str = urllib.parse.unquote(value)
                injected_data[key] = json.loads(json_str)
            except Exception:
                pass
        
        # 提取文章信息
        show_info = injected_data.get('showInfo', {})
        
        title = show_info.get('title', '未知标题')
        author = show_info.get('owner', {}).get('nickname', '未知作者')
        publish_date = show_info.get('created_at', '')
        
        # 处理日期
        if publish_date:
            # 转换 ISO 日期格式
            try:
                from datetime import datetime
                date_obj = datetime.fromisoformat(publish_date.replace('Z', '+00:00'))
                publish_date = date_obj.strftime('%Y-%m-%d')
            except:
                publish_date = datetime.now().strftime('%Y-%m-%d')
        else:
            publish_date = datetime.now().strftime('%Y-%m-%d')
        
        # 尝试获取内容
        content = ""
        
        # 1. 尝试从 show_data_url 获取 JSON 数据
        show_data_url = show_info.get('show_data_url')
        if show_data_url:
            try:
                # 构建完整 URL
                if show_data_url.startswith('//'):
                    show_data_url = 'https:' + show_data_url
                elif not show_data_url.startswith('http'):
                    show_data_url = 'https://sd.xiumius.cn' + show_data_url
                
                # 添加必要的请求头
                headers = {
                    'User-Agent': self.ua.random,
                    'Accept': 'application/json, text/javascript, */*; q=0.01',
                    'X-Requested-With': 'XMLHttpRequest'
                }
                
                response = self.session.get(show_data_url, headers=headers, timeout=30)
                response.raise_for_status()
                show_data = response.json()
                
                # 尝试从不同位置提取内容
                # 检查 cubes 字段
                if 'cubes' in show_data:
                    for cube in show_data['cubes']:
                        # 检查 pages 字段
                        if 'pages' in cube:
                            for page in cube['pages']:
                                # 检查 layers 字段
                                if 'layers' in page:
                                    for layer in page['layers']:
                                        # 检查 _$raHTML 字段，这可能包含渲染后的 HTML
                                        if '_$raHTML' in layer['_comp']:
                                            ra_html = layer['_comp']['_$raHTML']
                                            if ra_html:
                                                content += ra_html
                                        
                                        # 检查 comps 字段
                                        if 'comps' in layer:
                                            comps = layer['comps']
                                            if isinstance(comps, dict) and 'items' in comps:
                                                for item in comps['items']:
                                                    # 检查文本和图片内容
                                                    for key, value in item.items():
                                                        if key != '_comp' and isinstance(value, dict):
                                                            # 提取文本内容
                                                            if 'text' in value and value['text']:
                                                                text = value['text']
                                                                content += f'<p>{text}</p>'
                                                            # 提取图片内容
                                                            if 'src' in value and value['src']:
                                                                src = value['src']
                                                                # 构建完整图片 URL
                                                                if src.startswith('//'):
                                                                    src = 'https:' + src
                                                                content += f'<img src="{src}" alt="图片">'
                
                # 检查 pages 字段
                pages = show_data.get('pages', [])
                for page in pages:
                    page_content = page.get('content', '')
                    if page_content:
                        content += page_content
                
                # 处理内容中的协议相对 URL (//example.com/image.jpg -> https://example.com/image.jpg)
                if content:
                    content = re.sub(r'src="//', 'src="https://', content)
                    content = re.sub(r'href="//', 'href="https://', content)
                    content = re.sub(r'url\(//', 'url(https://', content)
                    
            except Exception as e:
                print(f"获取 xiumius 内容失败: {e}")
        
        # 2. 如果没有内容，使用通用方法
        if not content:
            soup = BeautifulSoup(html_content, 'lxml')
            content = self._extract_content(soup)
        
        # 3. 如果仍然没有内容，尝试从多个来源提取封面图片
        if not content:
            # 从 show_info 中提取封面图片
            if 'cover' in show_info:
                cover_url = show_info['cover']
                if cover_url:
                    if cover_url.startswith('//'):
                        cover_url = 'https:' + cover_url
                    content = f'<img src="{cover_url}" alt="封面图片">'
            
            # 如果还是没有，从 meta 标签提取
            if not content:
                soup = BeautifulSoup(html_content, 'lxml')
                meta_image = soup.find('meta', {'itemprop': 'image'})
                if meta_image and 'content' in meta_image.attrs:
                    img_url = meta_image['content']
                    content = f'<img src="{img_url}" alt="封面图片">'
        
        return {
            'title': title,
            'author': author,
            'publish_date': publish_date,
            'content': content,
            'url': url
        }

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
        # 1. 首先尝试微信公众号的特定结构
        content_div = soup.find('div', id='js_content')
        
        # 2. 如果不是微信公众号，尝试通用内容提取
        if not content_div:
            # 尝试常见的内容容器类名和标签
            common_selectors = [
                'article',
                '.article-content',
                '.content',
                '.post-content',
                '.article-body',
                'div[class*="content"]',
                'div[class*="article"]',
                'main',
                '.main-content',
                '.article'
            ]
            
            for selector in common_selectors:
                content_div = soup.select_one(selector)
                if content_div:
                    break
        
        # 3. 如果找到内容容器
        if content_div:
            content_div['style'] = 'visibility: visible !important; opacity: 1 !important;'
            
            # 处理图片：把 data-src 复制到 src
            for img in content_div.find_all('img'):
                # 处理微信公众号的图片
                if 'data-src' in img.attrs:
                    img['src'] = img['data-src']
                # 处理其他网站的图片属性
                elif 'data-original' in img.attrs:
                    img['src'] = img['data-original']
                elif 'data-image' in img.attrs:
                    img['src'] = img['data-image']
                elif 'data-srcset' in img.attrs:
                    # 从 srcset 中提取第一个图片链接
                    srcset = img['data-srcset']
                    if srcset:
                        first_src = srcset.split(',')[0].strip().split(' ')[0]
                        img['src'] = first_src
                # 也处理 data-croporisrc 属性
                elif 'data-croporisrc' in img.attrs and 'src' not in img.attrs:
                    img['src'] = img['data-croporisrc']
            
            return str(content_div)
        
        # 4. 如果还是找不到，尝试提取所有段落
        paragraphs = soup.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'ul', 'ol', 'li'])
        if paragraphs:
            content = '<div class="content">'
            for p in paragraphs:
                content += str(p)
            content += '</div>'
            return content
        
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
