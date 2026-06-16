# -*- coding: utf-8 -*-
# 外卖管理系统 - 工具函数

import bcrypt
import secrets
import time
from functools import wraps
from flask import request, jsonify
from config import Config


def hash_password(password):
    """使用 bcrypt 对密码进行哈希"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def verify_password(password, hashed):
    """验证密码是否匹配已存储的 bcrypt 哈希"""
    try:
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    except ValueError:
        return False


def generate_token():
    """生成随机token"""
    return secrets.token_hex(32)


# 简单的内存token存储（生产环境应使用Redis）
# token → {'user_id': ..., 'role': ..., 'expires_at': ...}
_tokens = {}

TOKEN_TTL = 86400  # 24小时


def _clean_expired():
    """清理过期token"""
    now = time.time()
    expired = [t for t, v in _tokens.items() if v.get('expires_at', 0) < now]
    for t in expired:
        _tokens.pop(t, None)


def set_token(user_id, role):
    """存储token，有效期24小时"""
    _clean_expired()
    token = generate_token()
    _tokens[token] = {
        'user_id': user_id,
        'role': role,
        'expires_at': time.time() + TOKEN_TTL
    }
    return token


def get_token_info(token):
    """获取token信息，过期返回None"""
    info = _tokens.get(token)
    if info and info.get('expires_at', 0) < time.time():
        _tokens.pop(token, None)
        return None
    return info


def remove_token(token):
    """删除token"""
    _tokens.pop(token, None)


def login_required(f):
    """登录验证装饰器"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization', '')
        if token.startswith('Bearer '):
            token = token[7:]
        token_info = get_token_info(token)
        if not token_info:
            return jsonify({'code': 401, 'message': '请先登录'}), 401
        request.user_id = token_info['user_id']
        request.user_role = token_info['role']
        return f(*args, **kwargs)
    return decorated


def customer_required(f):
    """用户权限装饰器"""
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if request.user_role != 'customer':
            return jsonify({'code': 403, 'message': '需要用户权限'}), 403
        return f(*args, **kwargs)
    return decorated


def merchant_required(f):
    """商家权限装饰器"""
    @wraps(f)
    @login_required
    def decorated(*args, **kwargs):
        if request.user_role != 'merchant':
            return jsonify({'code': 403, 'message': '需要商家权限'}), 403
        return f(*args, **kwargs)
    return decorated


# ==================== 简单限流 ====================

_rate_limit_store = {}  # key → [(timestamp, ...)]


def rate_limit(key, max_requests=10, window=60):
    """简单的滑动窗口限流，返回 (是否允许, 剩余次数)"""
    now = time.time()
    records = _rate_limit_store.get(key, [])
    # 移除窗口外的记录
    records = [t for t in records if t > now - window]
    if len(records) >= max_requests:
        return False, 0
    records.append(now)
    _rate_limit_store[key] = records
    return True, max_requests - len(records)


def ratelimit(max_requests=10, window=60):
    """限流装饰器，基于客户IP"""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            ip = request.remote_addr or '127.0.0.1'
            key = f'{f.__name__}:{ip}'
            allowed, remaining = rate_limit(key, max_requests, window)
            if not allowed:
                return jsonify({
                    'code': 429,
                    'message': f'请求过于频繁，请{window}秒后重试'
                }), 429
            return f(*args, **kwargs)
        return decorated
    return decorator


def api_response(code=0, message='success', data=None):
    """统一API响应格式"""
    return jsonify({
        'code': code,
        'message': message,
        'data': data
    })
