#!/usr/bin/env python3
"""
检查网站 HTML 结构
"""

import requests
from bs4 import BeautifulSoup

url = 'https://d.xiumius.cn/board/v5/5qqrv/685644628?share_depth=2'
headers = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
}

print(f"正在获取: {url}")
r = requests.get(url, headers=headers)
print(f"状态码: {r.status_code}")

soup = BeautifulSoup(r.text, 'lxml')

print("\n=== 标题 ===")
title = soup.find('title')
print(f"Title: {title.text if title else 'None'}")

print("\n=== 所有 div 类名 ===")
divs = soup.find_all('div', class_=True)
for i, div in enumerate(divs[:15]):
    classes = div.get('class')
    print(f"  {i+1}. {classes}")

print("\n=== 脚本标签 ===")
scripts = soup.find_all('script')
print(f"找到 {len(scripts)} 个脚本标签")
if scripts:
    print("第一个脚本内容预览:")
    script_text = scripts[0].text[:300]
    print(script_text + '...')

print("\n=== 尝试查找内容 ===")
# 尝试不同的选择器
selectors = ['article', '.content', '.article-content', 'main', '.main']
for selector in selectors:
    element = soup.select_one(selector)
    if element:
        print(f"找到 {selector}: {element.text[:100]}...")
    else:
        print(f"未找到 {selector}")

print("\n=== 检查 body 内容 ===")
body = soup.find('body')
if body:
    print(f"Body 内容长度: {len(body.text)}")
    print(f"Body 预览: {body.text[:200]}...")
