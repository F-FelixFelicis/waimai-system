/**
 * 外卖管理系统 - 公共JS工具
 */

const API_BASE = 'http://localhost:5000';

// ==================== HTTP 请求封装 ====================

const api = {
    /**
     * 发送API请求
     */
    async request(url, options = {}) {
        const token = localStorage.getItem('token');
        const headers = {
            'Content-Type': 'application/json',
            ...(token ? { 'Authorization': `Bearer ${token}` } : {}),
            ...options.headers,
        };

        try {
            const response = await fetch(`${API_BASE}${url}`, {
                ...options,
                headers,
            });
            const data = await response.json();

            if (data.code === 401) {
                const role = localStorage.getItem('role');
                localStorage.removeItem('token');
                localStorage.removeItem('user');
                localStorage.removeItem('role');
                window.location.href = role === 'merchant'
                    ? '/merchant/login.html'
                    : '/customer/login.html';
                return null;
            }
            return data;
        } catch (error) {
            console.error('API Error:', error);
            return { code: -1, message: '网络错误，请检查服务器连接' };
        }
    },

    get(url, params = {}) {
        const query = new URLSearchParams(params).toString();
        const fullUrl = query ? `${url}?${query}` : url;
        return this.request(fullUrl, { method: 'GET' });
    },

    post(url, data) {
        return this.request(url, {
            method: 'POST',
            body: JSON.stringify(data),
        });
    },

    put(url, data) {
        return this.request(url, {
            method: 'PUT',
            body: JSON.stringify(data),
        });
    },

    delete(url) {
        return this.request(url, { method: 'DELETE' });
    },
};

// ==================== Auth ====================

const auth = {
    isLoggedIn() {
        return !!localStorage.getItem('token');
    },

    getUser() {
        const user = localStorage.getItem('user');
        return user ? JSON.parse(user) : null;
    },

    getRole() {
        return localStorage.getItem('role');
    },

    save(token, user, role) {
        localStorage.setItem('token', token);
        localStorage.setItem('user', JSON.stringify(user));
        localStorage.setItem('role', role);
    },

    logout() {
        const token = localStorage.getItem('token');
        if (token) {
            api.post('/api/merchant/logout').catch(() => {});
            api.post('/api/customer/logout').catch(() => {});
        }
        localStorage.removeItem('token');
        localStorage.removeItem('user');
        localStorage.removeItem('role');
    },

    requireAuth(role) {
        if (!this.isLoggedIn()) {
            if (role === 'merchant') {
                window.location.href = '/merchant/login.html';
            } else {
                window.location.href = '/customer/login.html';
            }
            return false;
        }
        if (role && this.getRole() !== role) {
            window.location.href = '/';
            return false;
        }
        return true;
    },
};

// ==================== Toast ====================

const toast = {
    show(message, type = 'info') {
        // 使用Bootstrap toast或自定义
        const container = document.getElementById('toast-container');
        if (!container) {
            const div = document.createElement('div');
            div.id = 'toast-container';
            div.style.cssText = 'position:fixed;top:1rem;right:1rem;z-index:9999;';
            document.body.appendChild(div);
        }

        const toastDiv = document.createElement('div');
        toastDiv.className = `alert alert-${type === 'error' ? 'danger' : type === 'success' ? 'success' : 'info'}`;
        toastDiv.style.cssText = 'min-width:280px;animation:slideIn 0.3s ease;box-shadow:0 4px 12px rgba(0,0,0,0.15);';
        toastDiv.textContent = message;

        const container2 = document.getElementById('toast-container') ||
            document.querySelector('[id="toast-container"]');
        container2.appendChild(toastDiv);

        setTimeout(() => {
            toastDiv.style.animation = 'slideOut 0.3s ease';
            setTimeout(() => toastDiv.remove(), 300);
        }, 3000);
    },
};

// ==================== 按钮 Loading ====================

/**
 * 给按钮设置 loading 状态，返回恢复函数
 * 用法: const done = btnLoading(btn, '提交中...'); await doSomething(); done();
 */
function btnLoading(btn, text) {
    if (!btn) return () => {};
    const originalHTML = btn.innerHTML;
    const originalDisabled = btn.disabled;
    btn.disabled = true;
    btn.innerHTML = `<span class="spinner-border spinner-border-sm me-1"></span>${text || '处理中...'}`;
    let done = false;
    return () => {
        if (done) return;
        done = true;
        btn.disabled = originalDisabled;
        btn.innerHTML = originalHTML;
    };
}

// ==================== 工具函数 ====================

function formatPrice(price) {
    return '¥' + parseFloat(price).toFixed(2);
}

function formatDateTime(dt) {
    if (!dt) return '-';
    const d = new Date(dt);
    const pad = n => String(n).padStart(2, '0');
    return `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
}

function getStatusBadge(status) {
    const map = {
        'pending': 'badge-pending',
        'accepted': 'badge-accepted',
        'delivering': 'badge-delivering',
        'completed': 'badge-completed',
        'cancelled': 'badge-cancelled',
    };
    const names = {
        'pending': '待接单',
        'accepted': '已接单',
        'delivering': '配送中',
        'completed': '已完成',
        'cancelled': '已取消',
    };
    const cls = map[status] || 'bg-secondary';
    const name = names[status] || status;
    return `<span class="badge ${cls}">${name}</span>`;
}

// ==================== 页面加载动画 ====================

// 注入slideIn/slideOut keyframes
const styleSheet = document.createElement('style');
styleSheet.textContent = `
@keyframes slideIn { from { transform: translateX(100%); opacity: 0; } to { transform: translateX(0); opacity: 1; } }
@keyframes slideOut { from { transform: translateX(0); opacity: 1; } to { transform: translateX(100%); opacity: 0; } }
`;
document.head.appendChild(styleSheet);
