let statusInterval = null;

function startDownload() {
    const urlsInput = document.getElementById('urlsInput');
    const urls = urlsInput.value.split('\n').filter(url => url.trim());
    
    if (urls.length === 0) {
        alert('请输入至少一个文章链接');
        return;
    }
    
    const downloadBtn = document.getElementById('downloadBtn');
    const downloadBtnText = document.getElementById('downloadBtnText');
    
    downloadBtn.disabled = true;
    downloadBtnText.textContent = '下载中...';
    
    fetch('/api/download', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ urls: urls })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            startStatusPolling();
        } else {
            alert(data.message || '启动下载失败');
            downloadBtn.disabled = false;
            downloadBtnText.textContent = '开始下载';
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('启动下载失败，请检查网络连接');
        downloadBtn.disabled = false;
        downloadBtnText.textContent = '开始下载';
    });
}

function startStatusPolling() {
    if (statusInterval) {
        clearInterval(statusInterval);
    }
    
    statusInterval = setInterval(fetchStatus, 1000);
}

function fetchStatus() {
    fetch('/api/status')
        .then(response => response.json())
        .then(data => {
            updateUI(data);
            
            if (!data.is_running && statusInterval) {
                clearInterval(statusInterval);
                statusInterval = null;
                
                const downloadBtn = document.getElementById('downloadBtn');
                const downloadBtnText = document.getElementById('downloadBtnText');
                downloadBtn.disabled = false;
                downloadBtnText.textContent = '开始下载';
                
                refreshArticleList();
            }
        })
        .catch(error => {
            console.error('Error fetching status:', error);
        });
}

function updateUI(status) {
    const progressBar = document.getElementById('progressBar');
    const totalCount = document.getElementById('totalCount');
    const successCount = document.getElementById('successCount');
    const failedCount = document.getElementById('failedCount');
    const logOutput = document.getElementById('logOutput');
    
    if (status.total > 0) {
        const progress = Math.round((status.current / status.total) * 100);
        progressBar.style.width = progress + '%';
        progressBar.textContent = progress + '%';
    }
    
    totalCount.textContent = status.total;
    successCount.textContent = status.success;
    failedCount.textContent = status.failed;
    
    logOutput.innerHTML = '';
    status.messages.forEach(msg => {
        const p = document.createElement('p');
        p.textContent = msg;
        if (msg.includes('✓')) {
            p.className = 'text-success';
        } else if (msg.includes('✗')) {
            p.className = 'text-danger';
        }
        logOutput.appendChild(p);
    });
    
    logOutput.scrollTop = logOutput.scrollHeight;
}

function refreshArticleList() {
    fetch('/api/articles')
        .then(response => response.json())
        .then(articles => {
            const articleList = document.getElementById('articleList');
            
            if (articles.length === 0) {
                articleList.innerHTML = '<tr><td colspan="3" class="text-center text-muted">暂无文章</td></tr>';
                return;
            }
            
            articleList.innerHTML = articles.map(article => `
                <tr>
                    <td>${escapeHtml(article.name)}</td>
                    <td>${formatFileSize(article.size)}</td>
                    <td>
                        <a href="/articles/${encodeURIComponent(article.name)}" class="btn btn-sm btn-success" download>
                            下载
                        </a>
                        <button class="btn btn-sm btn-danger" onclick="deleteArticle('${escapeHtml(article.name)}')">
                            删除
                        </button>
                    </td>
                </tr>
            `).join('');
        })
        .catch(error => {
            console.error('Error fetching articles:', error);
        });
}

function deleteArticle(filename) {
    if (!confirm(`确定要删除 ${filename} 吗？`)) {
        return;
    }
    
    fetch(`/api/articles/${encodeURIComponent(filename)}`, {
        method: 'DELETE'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            refreshArticleList();
        } else {
            alert(data.message || '删除失败');
        }
    })
    .catch(error => {
        console.error('Error deleting article:', error);
        alert('删除失败');
    });
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

document.addEventListener('DOMContentLoaded', function() {
    refreshArticleList();
    fetchStatus();
});
