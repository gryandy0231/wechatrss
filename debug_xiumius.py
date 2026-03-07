#!/usr/bin/env python3
"""
调试 xiumius.cn 网站的内容提取
"""

import requests
import json
import re
from bs4 import BeautifulSoup

# 测试 URL
url = "https://d.xiumius.cn/board/v5/5qqrv/685644628?share_depth=2"

# 使用普通 requests 获取页面
print("=== 使用普通 requests 获取页面 ===")
response = requests.get(url, timeout=30)
response.raise_for_status()
response.encoding = 'utf-8'
html_content = response.text
print("页面获取成功！")

print("=== 调试 xiumius.cn 内容提取 ===")
print(f"URL: {url}")
print("\n1. 提取 injectedData")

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
        print(f"  ✅ 成功提取: {key}")
    except Exception as e:
        print(f"  ❌ 提取失败: {key}, 错误: {e}")

print("\n2. 提取 showInfo")
show_info = injected_data.get('showInfo', {})
print(f"  标题: {show_info.get('title', '未知')}")
print(f"  作者: {show_info.get('owner', {}).get('nickname', '未知')}")
print(f"  发布日期: {show_info.get('created_at', '未知')}")

print("\n3. 提取 show_data_url")
show_data_url = show_info.get('show_data_url')
print(f"  show_data_url: {show_data_url}")

if show_data_url:
    print("\n4. 构建完整 URL")
    if show_data_url.startswith('//'):
        full_url = 'https:' + show_data_url
    elif not show_data_url.startswith('http'):
        full_url = 'https://sd.xiumius.cn' + show_data_url
    else:
        full_url = show_data_url
    print(f"  完整 URL: {full_url}")
    
    print("\n5. 请求 show_data_url")
    try:
        response = requests.get(full_url, timeout=30)
        response.raise_for_status()
        show_data = response.json()
        print("  ✅ 成功获取 JSON 数据")
        
        # 打印 JSON 数据的键
        print("\n6. JSON 数据结构")
        print(f"  JSON 键: {list(show_data.keys())}")
        
        # 检查是否有其他可能存储内容的字段
        if 'content' in show_data:
            print(f"  找到 content 字段，长度: {len(show_data['content'])}")
            print(f"  content 预览: {show_data['content'][:200]}...")
        
        if 'data' in show_data:
            print(f"  找到 data 字段")
            if isinstance(show_data['data'], dict):
                print(f"  data 键: {list(show_data['data'].keys())}")
        
        # 检查 cubes 字段
        if 'cubes' in show_data:
            print(f"  找到 cubes 字段，长度: {len(show_data['cubes'])}")
            for i, cube in enumerate(show_data['cubes']):
                print(f"  Cube {i+1} 键: {list(cube.keys())}")
                if 'content' in cube:
                    content = cube['content']
                    print(f"  Cube {i+1} content 类型: {type(content)}")
                    if isinstance(content, str):
                        print(f"  Cube {i+1} content 长度: {len(content)}")
                        print(f"  Cube {i+1} content 预览: {content[:200]}...")
                    elif isinstance(content, dict):
                        print(f"  Cube {i+1} content 键: {list(content.keys())}")
                
                # 检查 pages 字段
                if 'pages' in cube:
                    pages = cube['pages']
                    print(f"  Cube {i+1} pages 长度: {len(pages)}")
                    for j, page in enumerate(pages):
                        print(f"  Cube {i+1} Page {j+1} 键: {list(page.keys())}")
                        if 'content' in page:
                            content = page['content']
                            print(f"  Cube {i+1} Page {j+1} content 类型: {type(content)}")
                            if isinstance(content, str):
                                print(f"  Cube {i+1} Page {j+1} content 长度: {len(content)}")
                                print(f"  Cube {i+1} Page {j+1} content 预览: {content[:200]}...")
                            elif isinstance(content, dict):
                                print(f"  Cube {i+1} Page {j+1} content 键: {list(content.keys())}")
                        
                        # 检查 layers 字段
                        if 'layers' in page:
                            layers = page['layers']
                            print(f"  Cube {i+1} Page {j+1} layers 长度: {len(layers)}")
                            for k, layer in enumerate(layers):
                                print(f"  Cube {i+1} Page {j+1} Layer {k+1} 键: {list(layer.keys())}")
                                if 'content' in layer:
                                    content = layer['content']
                                    print(f"  Cube {i+1} Page {j+1} Layer {k+1} content 类型: {type(content)}")
                                    if isinstance(content, str):
                                        print(f"  Cube {i+1} Page {j+1} Layer {k+1} content 长度: {len(content)}")
                                        print(f"  Cube {i+1} Page {j+1} Layer {k+1} content 预览: {content[:200]}...")
                                    elif isinstance(content, dict):
                                        print(f"  Cube {i+1} Page {j+1} Layer {k+1} content 键: {list(content.keys())}")
                                
                                # 检查 comps 字段
                                if 'comps' in layer:
                                    comps = layer['comps']
                                    print(f"  Cube {i+1} Page {j+1} Layer {k+1} comps 类型: {type(comps)}")
                                    if isinstance(comps, dict):
                                        print(f"  Cube {i+1} Page {j+1} Layer {k+1} comps 键: {list(comps.keys())}")
                                        # 检查 items 字段
                                        if 'items' in comps:
                                            items = comps['items']
                                            print(f"  Cube {i+1} Page {j+1} Layer {k+1} items 类型: {type(items)}")
                                            if isinstance(items, list):
                                                print(f"  Cube {i+1} Page {j+1} Layer {k+1} items 长度: {len(items)}")
                                                for l, item in enumerate(items):
                                                    print(f"  Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} 类型: {type(item)}")
                                                    if isinstance(item, dict):
                                                        print(f"  Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} 键: {list(item.keys())}")
                                                        # 检查 _comp 字段
                                                        if '_comp' in item:
                                                            comp_data = item['_comp']
                                                            print(f"  Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} _comp 类型: {type(comp_data)}")
                                                            if isinstance(comp_data, dict):
                                                                print(f"  Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} _comp 键: {list(comp_data.keys())}")
                                                                # 检查 content 字段
                                                                if 'content' in comp_data:
                                                                    content = comp_data['content']
                                                                    print(f"  Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} content 类型: {type(content)}")
                                                                    if isinstance(content, str):
                                                                        print(f"  Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} content 长度: {len(content)}")
                                                                        print(f"  Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} content 预览: {content[:200]}...")
                                                                    elif isinstance(content, dict):
                                                                        print(f"  Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} content 键: {list(content.keys())}")
                                                        # 检查其他可能存储内容的字段
                                                        for key in item.keys():
                                                            if key != '_comp':
                                                                value = item[key]
                                                                print(f"  Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} {key} 类型: {type(value)}")
                                                                if isinstance(value, dict):
                                                                    print(f"  Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} {key} 键: {list(value.keys())}")
                                                                    # 检查文本内容
                                                                    if 'text' in value:
                                                                        text_content = value['text']
                                                                        print(f"  Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} {key} text 类型: {type(text_content)}")
                                                                        if isinstance(text_content, str):
                                                                            print(f"  Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} {key} text 长度: {len(text_content)}")
                                                                            print(f"  Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} {key} text 内容: {text_content[:200]}...")
                                                                    # 检查图片源
                                                                    if 'src' in value:
                                                                        src_content = value['src']
                                                                        print(f"  Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} {key} src 类型: {type(src_content)}")
                                                                        if isinstance(src_content, str):
                                                                            print(f"  Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} {key} src 内容: {src_content}")
                                                                    # 检查 content 字段
                                                                    if 'content' in value:
                                                                        content = value['content']
                                                                        print(f"  Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} {key} content 类型: {type(content)}")
                                                                        if isinstance(content, str):
                                                                            print(f"  Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} {key} content 长度: {len(content)}")
                                                                            print(f"  Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} {key} content 预览: {content[:200]}...")
                                                                        elif isinstance(content, dict):
                                                                            print(f"  Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} {key} content 键: {list(content.keys())}")
                                                                elif isinstance(value, str):
                                                                    print(f"  Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} {key} 值: {value[:200]}...")
                                            else:
                                                print(f"  Cube {i+1} Page {j+1} Layer {k+1} items 值: {str(items)[:200]}...")
                                    elif isinstance(comps, list):
                                        print(f"  Cube {i+1} Page {j+1} Layer {k+1} comps 长度: {len(comps)}")
                                        for l, comp in enumerate(comps):
                                            print(f"  Cube {i+1} Page {j+1} Layer {k+1} Comp {l+1} 类型: {type(comp)}")
                                            if isinstance(comp, dict):
                                                print(f"  Cube {i+1} Page {j+1} Layer {k+1} Comp {l+1} 键: {list(comp.keys())}")
                                                if 'content' in comp:
                                                    content = comp['content']
                                                    print(f"  Cube {i+1} Page {j+1} Layer {k+1} Comp {l+1} content 类型: {type(content)}")
                                                    if isinstance(content, str):
                                                        print(f"  Cube {i+1} Page {j+1} Layer {k+1} Comp {l+1} content 长度: {len(content)}")
                                                        print(f"  Cube {i+1} Page {j+1} Layer {k+1} Comp {l+1} content 预览: {content[:200]}...")
                                                    elif isinstance(content, dict):
                                                        print(f"  Cube {i+1} Page {j+1} Layer {k+1} Comp {l+1} content 键: {list(content.keys())}")
                                            else:
                                                print(f"  Cube {i+1} Page {j+1} Layer {k+1} Comp {l+1} 值: {str(comp)[:200]}...")
                                    else:
                                        print(f"  Cube {i+1} Page {j+1} Layer {k+1} comps 值: {str(comps)[:200]}...")
            
        # 提取页面内容
        print("\n7. 提取页面内容")
        pages = show_data.get('pages', [])
        print(f"  页面数量: {len(pages)}")
        
        for i, page in enumerate(pages):
            print(f"  页面 {i+1} 键: {list(page.keys())}")
            page_content = page.get('content', '')
            print(f"  页面 {i+1} 内容长度: {len(page_content)}")
            if page_content:
                # 提取前 200 个字符查看
                print(f"  内容预览: {page_content[:200]}...")
                
                # 检查是否有图片
                soup = BeautifulSoup(page_content, 'lxml')
                images = soup.find_all('img')
                print(f"  图片数量: {len(images)}")
                for img in images[:3]:  # 只显示前 3 张图片
                    print(f"    图片 src: {img.get('src', '无')}")
                    print(f"    图片 data-src: {img.get('data-src', '无')}")
                    print(f"    图片 data-original: {img.get('data-original', '无')}")
    except Exception as e:
        print(f"  ❌ 请求失败: {e}")

print("\n7. 通用内容提取")
soup = BeautifulSoup(html_content, 'lxml')

# 尝试常见的内容容器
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
    '.article',
    '.rich_media_content',
    '.tn-content'
]

for selector in common_selectors:
    content_div = soup.select_one(selector)
    if content_div:
        print(f"  ✅ 找到内容容器: {selector}")
        content = str(content_div)
        print(f"  内容长度: {len(content)}")
        # 提取前 500 个字符查看
        print(f"  内容预览: {content[:500]}...")
        
        # 检查是否有图片
        images = content_div.find_all('img')
        print(f"  图片数量: {len(images)}")
        for img in images[:3]:  # 只显示前 3 张图片
            print(f"    图片 src: {img.get('src', '无')}")
            print(f"    图片 data-src: {img.get('data-src', '无')}")
            print(f"    图片 data-original: {img.get('data-original', '无')}")
        break
else:
    print("  ❌ 未找到内容容器")

# 保存渲染后的 HTML 到文件，以便分析
print("\n8. 保存渲染后的 HTML")
try:
    with open('rendered.html', 'w', encoding='utf-8') as f:
        f.write(html_content)
    print("  ✅ 渲染后的 HTML 已保存到 rendered.html")
except Exception as e:
    print(f"  ❌ 保存 HTML 失败: {e}")

# 9. 直接请求 show_data_url 并查看完整 JSON 数据
print("\n9. 直接请求 show_data_url")
show_info = injected_data.get('showInfo', {})
show_data_url = show_info.get('show_data_url')
if show_data_url:
    try:
        # 构建完整 URL
        if show_data_url.startswith('//'):
            full_url = 'https:' + show_data_url
        elif not show_data_url.startswith('http'):
            full_url = 'https://sd.xiumius.cn' + show_data_url
        else:
            full_url = show_data_url
        print(f"  show_data_url: {full_url}")
        
        # 发送请求
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Safari/605.1.15',
            'Accept': 'application/json, text/javascript, */*; q=0.01',
            'X-Requested-With': 'XMLHttpRequest'
        }
        response = requests.get(full_url, headers=headers, timeout=30)
        response.raise_for_status()
        show_data = response.json()
        print("  ✅ 成功获取 JSON 数据")
        
        # 保存 JSON 数据到文件
        with open('show_data.json', 'w', encoding='utf-8') as f:
            json.dump(show_data, f, ensure_ascii=False, indent=2)
        print("  ✅ JSON 数据已保存到 show_data.json")
        
        # 打印 JSON 数据的基本结构
        print("  JSON 数据结构:")
        print(f"    总键数: {len(show_data.keys())}")
        print(f"    键: {list(show_data.keys())}")
        
        # 检查 cubes 字段
        if 'cubes' in show_data:
            print(f"    cubes 长度: {len(show_data['cubes'])}")
            for i, cube in enumerate(show_data['cubes']):
                print(f"    Cube {i+1} 键: {list(cube.keys())}")
                if 'pages' in cube:
                    print(f"    Cube {i+1} pages 长度: {len(cube['pages'])}")
                    for j, page in enumerate(cube['pages']):
                        print(f"    Cube {i+1} Page {j+1} 键: {list(page.keys())}")
                        if 'layers' in page:
                            print(f"    Cube {i+1} Page {j+1} layers 长度: {len(page['layers'])}")
                            for k, layer in enumerate(page['layers']):
                                print(f"    Cube {i+1} Page {j+1} Layer {k+1} 键: {list(layer.keys())}")
                                if 'comps' in layer:
                                    comps = layer['comps']
                                    print(f"    Cube {i+1} Page {j+1} Layer {k+1} comps 类型: {type(comps)}")
                                    if isinstance(comps, dict):
                                        print(f"    Cube {i+1} Page {j+1} Layer {k+1} comps 键: {list(comps.keys())}")
                                        if 'items' in comps:
                                            print(f"    Cube {i+1} Page {j+1} Layer {k+1} items 长度: {len(comps['items'])}")
                                            for l, item in enumerate(comps['items']):
                                                print(f"    Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} 键: {list(item.keys())}")
                                                # 检查是否有文本或图片内容
                                                for key, value in item.items():
                                                    if key != '_comp' and isinstance(value, dict):
                                                        if 'text' in value:
                                                            print(f"    Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} {key} text: {value['text'][:100]}...")
                                                        if 'src' in value:
                                                            print(f"    Cube {i+1} Page {j+1} Layer {k+1} Item {l+1} {key} src: {value['src']}")
    except Exception as e:
        print(f"  ❌ 请求失败: {e}")
