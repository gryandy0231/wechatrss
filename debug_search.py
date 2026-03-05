#!/usr/bin/env python3
"""
调试脚本 - 测试公众号搜索功能
"""

from wechat_search import WeChatOfficialAccountSearch

print("正在测试搜索功能...")
searcher = WeChatOfficialAccountSearch()

account_name = '人民日报'
print(f"搜索公众号: {account_name}")

articles = searcher.search_articles_by_account(account_name, max_articles=10)

print(f"\n找到 {len(articles)} 篇文章:")
for i, article in enumerate(articles, 1):
    print(f"\n{i}. 标题: {article['title']}")
    print(f"   公众号: {article['account']}")
    print(f"   链接: {article['url'][:80]}...")

