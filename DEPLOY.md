# Production Deployment Guide - WeChat RSS

## macOS 生产环境部署

### 方案一：使用启动脚本（推荐）

项目已包含两个可直接执行的脚本：

#### 1. CLI 命令行版本 - `wechat-dl`

```bash
# 下载单篇文章
./wechat-dl -u "https://mp.weixin.qq.com/s/xxx"

# 下载 HTML 格式
./wechat-dl -u "https://mp.weixin.qq.com/s/xxx" -t html

# 批量下载
./wechat-dl -u "url1" -u "url2" -t html

# 从文件读取
./wechat-dl -f urls.txt -t html

# 指定输出目录
./wechat-dl -u "url" -o my_articles -t html
```

#### 2. Web 版本 - `wechat-web`

```bash
# 启动 Web 服务（默认端口 8080）
./wechat-web

# 指定端口
./wechat-web 8081
```

访问 http://localhost:8080 使用 Web 界面

### 方案二：安装到系统 PATH

```bash
# 1. 创建 bin 目录
mkdir -p ~/bin

# 2. 复制脚本
cp wechat-dl ~/bin/
cp wechat-web ~/bin/

# 3. 添加到 PATH（如未添加）
echo 'export PATH="$HOME/bin:$PATH"' >> ~/.zshrc
source ~/.zshrc

# 4. 现在可以在任何目录使用
wechat-dl -u "https://mp.weixin.qq.com/s/xxx" -t html
```

### 方案三：使用 launchd 后台服务（Web 版）

创建自动启动的 Web 服务：

```bash
# 创建 plist 文件
cat > ~/Library/LaunchAgents/com.wechatrss.web.plist << 'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.wechatrss.web</string>
    <key>ProgramArguments</key>
    <array>
        <string>/Users/gry/Documents/GitHub/wechatrss/venv/bin/python</string>
        <string>/Users/gry/Documents/GitHub/wechatrss/app.py</string>
        <string>8080</string>
    </array>
    <key>WorkingDirectory</key>
    <string>/Users/gry/Documents/GitHub/wechatrss</string>
    <key>RunAtLoad</key>
    <true/>
    <key>KeepAlive</key>
    <true/>
    <key>StandardOutPath</key>
    <string>/Users/gry/Documents/GitHub/wechatrss/logs/wechat-web.log</string>
    <key>StandardErrorPath</key>
    <string>/Users/gry/Documents/GitHub/wechatrss/logs/wechat-web-error.log</string>
</dict>
</plist>
EOF

# 创建日志目录
mkdir -p logs

# 加载服务
launchctl load ~/Library/LaunchAgents/com.wechatrss.web.plist

# 查看状态
launchctl list | grep com.wechatrss

# 停止服务
launchctl unload ~/Library/LaunchAgents/com.wechatrss.web.plist
```

### 方案四：Docker 部署

创建 `Dockerfile`：

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制代码
COPY . .

# 创建输出目录
RUN mkdir -p articles

# Web 服务端口
EXPOSE 8080

# 默认启动 Web 服务
CMD ["python", "app.py", "8080"]
```

构建和运行：

```bash
# 构建镜像
docker build -t wechatrss .

# 运行 Web 服务
docker run -d -p 8080:8080 -v $(pwd)/articles:/app/articles wechatrss

# 运行 CLI 版本
docker run --rm -v $(pwd)/articles:/app/articles wechatrss \
    python main.py -u "https://mp.weixin.qq.com/s/xxx" -t html
```

## 依赖检查

```bash
# 检查虚拟环境
ls -la venv/bin/python

# 手动安装依赖（如果需要）
./venv/bin/pip install -r requirements.txt
```

## 目录结构

```
wechatrss/
├── wechat-dl          # CLI 启动脚本（可直接运行）
├── wechat-web         # Web 启动脚本（可直接运行）
├── main.py            # CLI 入口
├── app.py             # Web 入口
├── venv/              # Python 虚拟环境
├── articles/          # 下载的文章保存位置
└── logs/              # 日志文件（如果使用 launchd）
```

## 快速开始

```bash
# 1. 确保依赖已安装
./venv/bin/pip install -r requirements.txt

# 2. 使用 CLI 下载文章
./wechat-dl -u "https://mp.weixin.qq.com/s/iMw0NfBsLjwf4A_XILp1yA" -t html

# 3. 或使用 Web 界面
./wechat-web
# 然后打开 http://localhost:8080
```
