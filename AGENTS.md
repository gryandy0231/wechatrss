# AGENTS.md - Coding Guidelines for wechatrss

> Instructions for AI agents working in this repository.

## Project Overview

A Python Flask web application for batch downloading WeChat Official Account articles. Supports both CLI and web interface with real-time progress tracking.

## Technology Stack

- **Backend**: Python 3.7+, Flask 2.3+, Flask-CORS
- **Dependencies**: requests, beautifulsoup4, html2text, lxml, fake-useragent, tqdm
- **Frontend**: Vue 3 (CDN), Tailwind CSS (CDN)

## Build/Run Commands

```bash
# Setup
pip install -r requirements.txt

# Run web application
python app.py [port]           # Default port: 8080

# Run CLI version
python main.py <urls_file>

# No test suite configured (test_*.py files are gitignored)
```

## Code Style Guidelines

### Python Style

- **Imports**: Standard library → Third-party → Local modules
- **Formatting**: 4 spaces indentation, line length ~100 chars
- **Naming**: 
  - Classes: `PascalCase` (e.g., `WeChatArticleDownloader`)
  - Functions/Methods: `snake_case` (e.g., `get_article_info`)
  - Variables: `snake_case` (e.g., `output_dir`)
  - Constants: `UPPER_CASE` (e.g., `MAX_RETRIES`)
- **Docstrings**: Use triple quotes for module and class docstrings (in Chinese)
- **Comments**: Comments are written in Chinese to match existing codebase

### Example Code Pattern

```python
#!/usr/bin/env python3
"""
模块描述
"""

import os
import sys
from pathlib import Path

import requests
from bs4 import BeautifulSoup

from wechat_downloader import WeChatArticleDownloader


class ExampleClass:
    """类描述"""
    
    def __init__(self, output_dir="articles"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
    
    def process_data(self, data):
        """方法描述"""
        try:
            result = self._helper(data)
            return result
        except Exception as e:
            print(f"错误: {e}")
            return None
    
    def _helper(self, data):
        """私有方法"""
        pass
```

## Project Structure

```
├── app.py                    # Flask web entry
├── main.py                   # CLI entry
├── wechat_downloader.py      # Core download logic
├── wechat_search.py          # WeChat search via Sogou
├── requirements.txt          # Python deps
├── static/                   # CSS/JS assets
├── templates/                # HTML templates
└── articles/                 # Output directory
```

## Key Conventions

1. **Error Handling**: Use try/except with specific error messages in Chinese
2. **Rate Limiting**: Always add random delays (1-3s) between requests
3. **File I/O**: Use `pathlib.Path` for file operations
4. **HTTP Requests**: Use `requests.Session()` with randomized User-Agent
5. **Threading**: Background tasks run in daemon threads (see `download_worker`)

## Flask API Patterns

```python
@app.route('/api/endpoint', methods=['POST'])
def endpoint():
    data = request.get_json()
    if not data or 'required_field' not in data:
        return jsonify({'success': False, 'message': '错误信息'}), 400
    
    try:
        result = process_data(data)
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'message': f'错误: {str(e)}'}), 500
```

## Git Ignore Patterns

- `articles/`, `venv/`, `__pycache__/`
- `test_*.py` (test files are excluded from repo)
- `urls.txt` (user-specific config)

## Notes

- No formal test suite exists - test manually via CLI or web UI
- No linting/formatting tools (flake8, black) are currently configured
- Keep documentation in Chinese to match existing codebase
- Output directory is auto-created if missing
