#!/usr/bin/env python3
"""
分析渲染后的 HTML 结构
"""

from requests_html import HTMLSession
from bs4 import BeautifulSoup

url = 'https://d.xiumius.cn/board/v5/5qqrv/685644628?share_depth=2'

print(f"正在获取: {url}")

# 使用 requests-html
session = HTMLSession()
response = session.get(url)

print(f"状态码: {response.status_code}")

# 渲染 JavaScript
print("正在渲染 JavaScript...")
try:
    response.html.render(timeout=30)
    print("渲染成功")
except Exception as e:
    print(f"渲染失败: {e}")

# 获取渲染后的 HTML
html_content = response.html.html
print(f"渲染后 HTML 长度: {len(html_content)}")

# 保存 HTML 到文件
with open('rendered.html', 'w', encoding='utf-8') as f:
    f.write(html_content)
print("渲染后的 HTML 已保存到 rendered.html")

# 分析结构
soup = BeautifulSoup(html_content, 'lxml')

print("\n=== 分析结构 ===")

# 查找所有可能的内容容器
containers = [
    ('article', soup.find('article')),
    ('main', soup.find('main')),
    ('tn-board-body', soup.find('div', class_='tn-board-body')),
    ('tn-article-body', soup.find('div', class_='tn-article-body')),
    ('tn-show-page', soup.find('div', class_='tn-show-page')),
    ('content', soup.find('div', class_=lambda x: x and 'content' in x.lower())),
    ('article', soup.find('div', class_=lambda x: x and 'article' in x.lower())),
]

for name, element in containers:
    if element:
        print(f"\n找到 {name}:")
        print(f"  内容长度: {len(element.text)}")
        print(f"  内容预览: {element.text[:200]}...")
    else:
        print(f"未找到 {name}")

print("\n=== 检查所有段落 ===")
paragraphs = soup.find_all(['p', 'div'])
print(f"找到 {len(paragraphs)} 个段落/div")

# 查找包含文本的段落
text_paragraphs = []
for p in paragraphs:
    text = p.text.strip()
    if len(text) > 50:
        text_paragraphs.append(text)

print(f"找到 {len(text_paragraphs)} 个包含长文本的段落")
if text_paragraphs:
    print("第一个长文本段落:")
    print(text_paragraphs[0][:300] + '...')
