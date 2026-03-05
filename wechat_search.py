#!/usr/bin/env python3
"""
微信公众号搜索和文章抓取模块
"""

import re
import time
import random
import urllib.parse
from typing import List, Dict, Optional

import requests
from bs4 import BeautifulSoup
from fake_useragent import UserAgent


class WeChatOfficialAccountSearch:
    def __init__(self):
        self.ua = UserAgent()
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': self.ua.random,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Referer': 'https://weixin.sogou.com/',
        })

    def _resolve_sogou_link(self, sogou_url: str) -> Optional[str]:
        """
        解析搜狗跳转链接，获取真实的微信文章链接
        
        Args:
            sogou_url: 搜狗跳转链接
            
        Returns:
            真实的微信文章链接，如果失败返回 None
        """
        try:
            # 使用 allow_redirects=False 来获取重定向头
            response = self.session.get(sogou_url, timeout=30, allow_redirects=False)
            
            # 检查是否有 Location 重定向头
            if 'Location' in response.headers:
                location = response.headers['Location']
                if 'mp.weixin.qq.com/s' in location:
                    return location
            
            # 如果没有重定向头，尝试从响应内容中查找
            if response.status_code in (200, 301, 302):
                # 尝试在页面中查找微信链接
                soup = BeautifulSoup(response.text, 'lxml')
                for script in soup.find_all('script'):
                    if script.string:
                        # 查找 url 或 location 相关的字符串
                        if 'mp.weixin.qq.com/s' in script.string:
                            # 简单的正则提取
                            import re
                            match = re.search(r'https?://mp\.weixin\.qq\.com/s[^\s"\'<>]+', script.string)
                            if match:
                                return match.group(0)
            
            return None
        except Exception as e:
            print(f"解析搜狗链接失败: {e}")
            return None

    def search_articles_by_account(self, account_name: str, max_articles: int = 30) -> List[Dict]:
        """
        搜索公众号文章
        
        Args:
            account_name: 公众号名称
            max_articles: 最多获取的文章数量
            
        Returns:
            文章信息列表，包含标题和链接
        """
        articles = []
        
        search_url = f"https://weixin.sogou.com/weixin?type=2&query={urllib.parse.quote(account_name)}"
        
        try:
            response = self.session.get(search_url, timeout=30)
            response.raise_for_status()
            response.encoding = 'utf-8'
            
            soup = BeautifulSoup(response.text, 'lxml')
            
            # 查找 news-list ul 下的所有 li
            news_list_ul = soup.find('ul', class_='news-list')
            if news_list_ul:
                items = news_list_ul.find_all('li')
            else:
                items = []
            
            for item in items[:max_articles]:
                try:
                    link_tag = item.find('a', uigs=lambda x: x and x.startswith('article_title_'))
                    if link_tag:
                        title = link_tag.get_text(strip=True)
                        article_url = link_tag.get('href', '')
                        
                        # 处理搜狗的跳转链接
                        if article_url and article_url.startswith('/link?'):
                            article_url = 'https://weixin.sogou.com' + article_url
                        
                        # 获取公众号名称
                        account_tag = item.find('span', class_='all-time-y2')
                        account_name_text = account_tag.get_text(strip=True) if account_tag else ''
                        
                        articles.append({
                            'title': title,
                            'url': article_url,
                            'account': account_name_text
                        })
                except Exception as e:
                    print(f"解析文章信息失败: {e}")
                    continue
            
            return articles
            
        except Exception as e:
            print(f"搜索文章失败: {e}")
            return articles

    def search_official_account(self, account_name: str) -> List[Dict]:
        """
        搜索公众号
        
        Args:
            account_name: 公众号名称
            
        Returns:
            公众号信息列表
        """
        search_url = f"https://weixin.sogou.com/weixin?type=1&query={urllib.parse.quote(account_name)}"
        
        try:
            response = self.session.get(search_url, timeout=30)
            response.raise_for_status()
            response.encoding = 'utf-8'
            
            soup = BeautifulSoup(response.text, 'lxml')
            accounts = []
            
            account_items = soup.find_all('li', class_='news-list2')
            
            for item in account_items:
                try:
                    name_tag = item.find('a', uigs='account_name_0')
                    if not name_tag:
                        continue
                    
                    name = name_tag.get_text(strip=True)
                    
                    link_tag = item.find('a', uigs='account_name_0')
                    account_url = link_tag.get('href', '') if link_tag else ''
                    
                    desc_tag = item.find('dl', class_='info')
                    description = desc_tag.get_text(strip=True) if desc_tag else ''
                    
                    qrcode_tag = item.find('div', class_='ew-pop')
                    qrcode_img = qrcode_tag.find('img') if qrcode_tag else None
                    qrcode_url = qrcode_img.get('src', '') if qrcode_img else ''
                    
                    accounts.append({
                        'name': name,
                        'url': account_url,
                        'description': description,
                        'qrcode_url': qrcode_url
                    })
                except Exception as e:
                    print(f"解析公众号信息失败: {e}")
                    continue
            
            return accounts
            
        except Exception as e:
            print(f"搜索公众号失败: {e}")
            return []

    def get_articles_by_search(self, account_name: str, max_articles: int = 20) -> List[str]:
        """
        通过搜索获取公众号文章（备用方法）
        
        Args:
            account_name: 公众号名称
            max_articles: 最多获取的文章数量
            
        Returns:
            文章链接列表
        """
        article_urls = []
        
        search_url = f"https://weixin.sogou.com/weixin?type=2&query={urllib.parse.quote(account_name)}"
        
        try:
            response = self.session.get(search_url, timeout=30)
            response.raise_for_status()
            response.encoding = 'utf-8'
            
            soup = BeautifulSoup(response.text, 'lxml')
            
            items = soup.find_all('li', class_='news-list')
            
            for item in items[:max_articles]:
                try:
                    link_tag = item.find('a', uigs='article_title_0')
                    if link_tag and 'href' in link_tag.attrs:
                        article_url = link_tag['href']
                        if 'mp.weixin.qq.com/s' in article_url:
                            article_urls.append(article_url)
                except Exception as e:
                    continue
            
            return article_urls
            
        except Exception as e:
            print(f"通过搜索获取文章失败: {e}")
            return article_urls
