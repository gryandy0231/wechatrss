#!/usr/bin/env python3
"""
微信公众号文章批量下载器 - Web 应用
"""

import os
import sys
import threading
from flask import Flask, render_template, request, jsonify, send_from_directory
from pathlib import Path
from wechat_downloader import WeChatArticleDownloader
from wechat_search import WeChatOfficialAccountSearch
from config_manager import load_config

# 加载配置文件
config = load_config()

app = Flask(__name__)
app.config["OUTPUT_DIR"] = config.get("output_dir", "articles")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

os.makedirs(app.config["OUTPUT_DIR"], exist_ok=True)

download_status = {
    "is_running": False,
    "total": 0,
    "current": 0,
    "success": 0,
    "failed": 0,
    "messages": [],
}


def reset_download_status():
    download_status["is_running"] = False
    download_status["total"] = 0
    download_status["current"] = 0
    download_status["success"] = 0
    download_status["failed"] = 0
    download_status["messages"] = []


def add_message(message):
    download_status["messages"].append(message)
    if len(download_status["messages"]) > 100:
        download_status["messages"].pop(0)


def download_worker(urls, output_dir, format="md"):
    downloader = WeChatArticleDownloader(output_dir=output_dir)
    reset_download_status()
    download_status["is_running"] = True
    download_status["total"] = len(urls)

    format_name = "Markdown" if format == "md" else "HTML"
    add_message(f"下载格式: {format_name}")

    try:
        for i, url in enumerate(urls, 1):
            download_status["current"] = i
            add_message(f"正在处理第 {i}/{len(urls)} 篇文章...")
            add_message(f"URL: {url}")

            article_info = downloader.get_article_info(url)
            if article_info:
                if downloader.save_article(article_info, format):
                    download_status["success"] += 1
                    add_message(f"✓ 成功: {article_info['title']}")
                else:
                    download_status["failed"] += 1
                    add_message(f"✗ 保存失败: {url}")
            else:
                download_status["failed"] += 1
                add_message(f"✗ 获取失败: {url}")

            import time
            import random

            if i < len(urls):
                time.sleep(random.uniform(1, 3))

        add_message(
            f"\n下载完成! 成功: {download_status['success']}, 失败: {download_status['failed']}"
        )
    except Exception as e:
        add_message(f"下载过程出错: {str(e)}")
    finally:
        download_status["is_running"] = False


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/download", methods=["POST"])
def start_download():
    if download_status["is_running"]:
        return jsonify({"success": False, "message": "已有下载任务正在进行中"}), 400

    data = request.get_json()
    if not data or "urls" not in data:
        return jsonify({"success": False, "message": "请提供文章链接"}), 400

    urls = [url.strip() for url in data["urls"] if url.strip()]
    format = data.get("format", "md")

    if format not in ["md", "html"]:
        format = "md"

    if not urls:
        return jsonify({"success": False, "message": "没有有效的文章链接"}), 400

    thread = threading.Thread(
        target=download_worker, args=(urls, app.config["OUTPUT_DIR"], format)
    )
    thread.start()

    return jsonify(
        {"success": True, "message": f"开始下载 {len(urls)} 篇文章", "total": len(urls)}
    )


@app.route("/api/status")
def get_status():
    return jsonify(download_status)


@app.route("/api/articles")
def list_articles():
    articles_dir = Path(app.config["OUTPUT_DIR"])
    if not articles_dir.exists():
        return jsonify([])

    articles = []
    md_files = articles_dir.glob("*.md")
    html_files = articles_dir.glob("*.html")
    all_files = list(md_files) + list(html_files)
    all_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)

    for file_path in all_files:
        articles.append(
            {
                "name": file_path.name,
                "size": file_path.stat().st_size,
                "modified": file_path.stat().st_mtime,
            }
        )

    return jsonify(articles)


@app.route("/articles/<filename>")
def download_article(filename):
    return send_from_directory(app.config["OUTPUT_DIR"], filename, as_attachment=True)


@app.route("/api/articles/<filename>", methods=["DELETE"])
def delete_article(filename):
    file_path = Path(app.config["OUTPUT_DIR"]) / filename
    if file_path.exists() and file_path.is_file():
        file_path.unlink()
        return jsonify({"success": True, "message": "文件已删除"})
    return jsonify({"success": False, "message": "文件不存在"}), 404


@app.route("/api/search-articles", methods=["POST"])
def search_articles():
    data = request.get_json()
    if not data or "account_name" not in data:
        return jsonify({"success": False, "message": "请提供公众号名称"}), 400

    account_name = data["account_name"].strip()
    if not account_name:
        return jsonify({"success": False, "message": "公众号名称不能为空"}), 400

    try:
        searcher = WeChatOfficialAccountSearch()
        articles = searcher.search_articles_by_account(account_name, max_articles=30)
        return jsonify({"success": True, "articles": articles})
    except Exception as e:
        return jsonify({"success": False, "message": f"搜索失败: {str(e)}"}), 500


if __name__ == "__main__":
    port = 8080
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            print(f"无效的端口号: {sys.argv[1]}，使用默认端口 8080")

    try:
        app.run(debug=True, host="0.0.0.0", port=port)
    except OSError as e:
        if e.errno == 48:
            print(f"端口 {port} 已被占用，请尝试其他端口，例如:")
            print(f"  python app.py 8081")
            print(f"  python app.py 9000")
        else:
            raise
