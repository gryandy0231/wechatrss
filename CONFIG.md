# Configuration

WeChat RSS 现在支持通过配置文件自定义下载设置。

## 配置文件位置

程序会按以下优先级查找配置文件：

1. **当前目录**: `./config.json` （推荐，项目级配置）
2. **用户目录**: `~/.wechatrss/config.json` （用户级全局配置）
3. **默认配置**: 内置默认配置

## 配置文件格式

```json
{
  "output_dir": "/Users/gry/Documents/WeChatArticles",
  "default_format": "html",
  "rate_limit": {
    "min_delay": 1,
    "max_delay": 3
  }
}
```

### 配置项说明

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `output_dir` | string | "articles" | 下载文章保存目录，支持绝对路径或相对路径 |
| `default_format` | string | "md" | 默认下载格式，可选 "md" 或 "html" |
| `rate_limit.min_delay` | number | 1 | 下载间隔最小秒数 |
| `rate_limit.max_delay` | number | 3 | 下载间隔最大秒数 |

## 使用示例

### 示例 1: 修改下载目录

编辑 `config.json`:

```json
{
  "output_dir": "/Users/gry/Documents/WeChatArticles"
}
```

然后运行：

```bash
./wechat-dl -u "https://mp.weixin.qq.com/s/xxx"
# 文章将保存到 /Users/gry/Documents/WeChatArticles/
```

### 示例 2: 使用用户级配置

创建 `~/.wechatrss/config.json`:

```bash
mkdir -p ~/.wechatrss
cat > ~/.wechatrss/config.json << 'EOF'
{
  "output_dir": "/Users/gry/Downloads/WeChatArticles",
  "default_format": "html"
}
EOF
```

## 优先级规则

配置优先级（从高到低）：

1. **命令行参数** (`-o`, `-t`)
2. **当前目录的 config.json**
3. **用户目录的 ~/.wechatrss/config.json**
4. **内置默认配置**

这意味着：
- 命令行参数始终优先于配置文件
- 当前目录配置优先于用户级配置
- 可以灵活地在不同项目使用不同配置

## 快速开始

```bash
# 1. 复制示例配置
cp config.json.example config.json

# 2. 编辑配置
# 修改 output_dir 为你想要的目录

# 3. 运行程序
./wechat-dl -u "https://mp.weixin.qq.com/s/xxx"
```
