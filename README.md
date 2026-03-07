# 微信公众号文章批量下载器

一个功能完善的微信公众号文章批量下载工具，支持命令行和 Web 界面两种使用方式，可将文章保存为 Markdown 或 HTML 格式。

## 功能特性

- ✅ 支持单篇或批量下载公众号文章
- ✅ 自动将 HTML 转换为 Markdown 格式
- ✅ 支持 HTML 格式保存，保留原文样式
- ✅ 完美处理图文内容，图片正常显示
- ✅ 保留文章标题、作者、发布日期等元数据
- ✅ 支持从文件批量读取文章链接（支持 .txt 和 .md 文件）
- ✅ 支持 Markdown 链接格式解析
- ✅ 支持任意网站链接，不限于微信公众号
- ✅ 支持自定义输出目录和文件格式
- ✅ 随机延迟，避免请求过于频繁
- ✅ 提供友好的 Web 用户界面（Vue + Tailwind CSS）
- ✅ 实时显示下载进度和状态
- ✅ 支持文章管理（下载、删除）

## 快速开始

### 环境要求

- Python 3.7+
- pip 包管理器

### 安装步骤

1. **克隆或下载项目**

```bash
cd wechatrss
```

2. **创建虚拟环境（推荐）**

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# 或
venv\Scripts\activate  # Windows
```

3. **安装依赖**

```bash
pip install -r requirements.txt
```

## 使用方法

### 方式一：Web 界面（推荐）

1. **启动 Web 服务器**

```bash
python app.py
```

默认端口为 8080，如需使用其他端口：

```bash
python app.py 8081
python app.py 9000
```

2. **访问界面**

在浏览器中打开：`http://localhost:8080`

3. **使用功能**

- 在文本框中输入文章链接（每行一个）
- 选择下载格式（Markdown 或 HTML）
- 点击「开始下载」
- 实时查看下载进度
- 在文章列表中管理已下载的文件

### 方式二：命令行

#### 1. 下载单篇文章

```bash
python main.py -u "https://mp.weixin.qq.com/s/xxx"
```

#### 2. 批量下载多篇文章

```bash
python main.py -u "url1" -u "url2" -u "url3"
```

#### 3. 从文件读取链接批量下载

支持 `.txt` 和 `.md` 文件格式：

**文本文件格式（urls.txt）：**
```
https://mp.weixin.qq.com/s/xxx1
https://mp.weixin.qq.com/s/xxx2
https://mp.weixin.qq.com/s/xxx3
```

**Markdown 文件格式（articles.md）：**
```markdown
# 我的收藏文章

## 技术类
- [微信文章1](https://mp.weixin.qq.com/s/xxx1)
- [微信文章2](https://mp.weixin.qq.com/s/xxx2)

## 其他网站
- [社区活动](https://d.xiumius.cn/board/v5/5qqrv/685644628?share_depth=2)
- [百度](https://www.baidu.com)

## 混合格式
https://mp.weixin.qq.com/s/xxx3
https://d.xiumius.cn/board/v5/5qqrv/685644628?share_depth=2
```

运行命令：
```bash
python main.py -f urls.txt
python main.py -f articles.md
```

#### 4. 指定输出目录和文件格式

```bash
# 指定输出目录
python main.py -u "url" -o my_articles

# 指定文件格式（md 或 html）
python main.py -u "url" -t html

# 同时指定目录和格式
python main.py -f articles.md -o ./downloads -t html
```

#### 5. 混合使用参数

```bash
# 同时使用 URL 和文件
python main.py -u "url1" -f urls.txt -o my_articles -t html
```

## 输出格式

### Markdown 格式

文件命名：`日期_标题.md`

文章内容包含：
- 文章标题（H1）
- 作者/公众号名称
- 发布日期
- 原文链接
- 文章正文（Markdown 格式）

### HTML 格式

文件命名：`日期_标题.html`

文章内容包含：
- 精美的白色卡片样式
- 完整的元数据（标题、作者、日期、原文链接）
- 原文样式和布局
- 所有图片正常显示
- 响应式设计，适配各种屏幕

## 项目结构

```
wechatrss/
├── app.py                # Web 应用主文件（Flask）
├── main.py               # 命令行主程序入口
├── wechat_downloader.py  # 核心下载模块
├── requirements.txt      # 依赖库列表
├── urls.txt.example      # 链接文件示例
├── .gitignore           # Git 忽略配置
├── README.md            # 项目说明文档
├── templates/           # HTML 模板目录
│   └── index.html       # Web 主页面
└── static/              # 静态文件目录
    ├── css/
    │   └── style.css    # 样式文件
    └── js/
        └── main.js      # 前端脚本
```

## 核心模块说明

### wechat_downloader.py

核心下载模块，包含 `WeChatArticleDownloader` 类：

- `get_article_info(url)` - 获取文章基本信息
- `save_article(article_info, format)` - 保存文章（支持 'md' 或 'html'）
- `download_single_article(url, format)` - 下载单篇文章
- `download_articles(urls, format)` - 批量下载多篇文章

### app.py

Flask Web 应用，提供 RESTful API：

- `GET /` - 主页面
- `POST /api/download` - 开始下载任务
- `GET /api/status` - 获取下载状态
- `GET /api/articles` - 获取已下载文章列表
- `GET /articles/<filename>` - 下载文章文件
- `DELETE /api/articles/<filename>` - 删除文章文件

### main.py

命令行程序入口，使用 argparse 处理参数。

**支持的参数：**
- `-u, --url` - 微信公众号文章链接（可多次指定）
- `-f, --file` - 包含文章链接的文件路径（支持 .txt 和 .md 文件）
- `-o, --output` - 输出目录（默认: articles）
- `-t, --type` - 下载文件格式：md 或 html（默认: md）

**功能特性：**
- 自动识别 Markdown 文件中的链接格式（`[文本](链接)`）
- 支持纯文本链接和 Markdown 链接混合
- 自动过滤非微信公众号链接

## 依赖库

- **requests** - HTTP 请求
- **beautifulsoup4** - HTML 解析
- **html2text** - HTML 转 Markdown
- **lxml** - 高性能 XML/HTML 解析
- **fake-useragent** - 随机 User-Agent
- **tqdm** - 命令行进度条
- **Flask** - Web 框架
- **Flask-CORS** - 跨域支持

## 注意事项

1. **链接有效性**：请确保文章链接是有效的微信公众号文章链接
2. **请求频率**：工具会在请求之间添加 1-3 秒的随机延迟，避免请求过快
3. **部分文章**：部分受保护或需要登录的文章可能无法正常下载
4. **合法使用**：请遵守相关法律法规，仅用于个人学习和研究用途
5. **图片加载**：HTML 格式中的图片链接自微信服务器，需保持网络连接才能查看

## 常见问题

### Q: 下载的 HTML 文章图片不显示？
A: 已修复！现在会自动将 `data-src` 属性转换为 `src` 属性，确保图片正常显示。

### Q: 端口被占用怎么办？
A: 可以指定其他端口：`python app.py 8081`

### Q: 如何同时下载 Markdown 和 HTML 两种格式？
A: 目前需要分别下载两次，先选择 Markdown 下载，再选择 HTML 下载。

## 开发说明

### 本地开发

1. 安装依赖：`pip install -r requirements.txt`
2. 启动 Web 服务器：`python app.py`
3. 访问 http://localhost:8080

### 代码规范

- 遵循 PEP 8 代码风格
- 使用 type hints（可选）
- 保持函数简洁，单一职责

## 更新日志

### v1.1.0 (2026-03-03)

- ✨ 新增支持 Markdown 文件格式读取链接
- ✨ 新增支持 Markdown 链接格式解析 `[文本](链接)`
- ✨ 新增 `-t/--type` 参数，支持选择下载格式（md/html）
- ✨ 新增 `-o/--output` 参数，支持自定义输出目录
- ✨ 增强 URL 解析功能，支持任意网站链接（不限于微信公众号）
- 📝 更新文档，添加详细使用示例

### v1.0.0 (2026-03-03)

- ✨ 初始版本发布
- ✅ 支持 Markdown 和 HTML 两种格式
- ✅ Web 界面（Vue + Tailwind CSS）
- ✅ 命令行界面
- ✅ 完美处理图文内容
- ✅ 实时下载进度显示

## 许可证

MIT License

## 免责声明

本工具仅供个人学习和研究使用，请勿用于商业用途。使用本工具下载的文章版权归原作者所有，请遵守相关法律法规。

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系方式

如有问题或建议，欢迎通过 Issue 反馈。
