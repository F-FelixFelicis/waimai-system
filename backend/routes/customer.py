# -*- coding: utf-8 -*-
# 外卖管理系统 - 顾客API路由

from flask import Blueprint, request
from db import db
from utils import hash_password, verify_password, set_token, \
    remove_token, customer_required, login_required, ratelimit, api_response

customer_bp = Blueprint('customer', __name__)


@customer_bp.route('/api/customer/register', methods=['POST'])
@ratelimit(max_requests=5, window=60)
def register():
    """用户注册"""
    data = request.get_json()
    phone = data.get('phone', '').strip()
    password = data.get('password', '').strip()
    nickname = data.get('nickname', '').strip()
    address = data.get('address', '').strip()

    # 参数校验
    if not phone or not password:
        return api_response(1001, '手机号和密码不能为空')
    if len(phone) != 11 or not phone.isdigit():
        return api_response(1002, '手机号格式不正确，需为11位数字')
    if len(password) < 6:
        return api_response(1003, '密码长度不能少于6位')

    # 检查手机号是否已注册
    exist = db.query_one(
        'SELECT customer_id FROM Customer WHERE phone = %s', (phone,))
    if exist:
        return api_response(1004, '该手机号已注册')

    # 插入用户
    password_hash = hash_password(password)
    user_id = db.execute(
        '''INSERT INTO Customer (phone, password_hash, nickname, address)
           VALUES (%s, %s, %s, %s)''',
        (phone, password_hash, nickname or None, address or None))

    if user_id:
        token = set_token(user_id, 'customer')
        return api_response(0, '注册成功', {
            'customer_id': user_id,
            'token': token,
            'nickname': nickname or '新用户'
        })
    return api_response(1005, '注册失败，请重试')


@customer_bp.route('/api/customer/login', methods=['POST'])
@ratelimit(max_requests=10, window=60)
def login():
    """用户登录"""
    data = request.get_json()
    phone = data.get('phone', '').strip()
    password = data.get('password', '').strip()

    if not phone or not password:
        return api_response(1001, '手机号和密码不能为空')

    user = db.query_one(
        '''SELECT customer_id, phone, nickname, address, account_status, password_hash
           FROM Customer WHERE phone = %s''', (phone,))

    if not user:
        return api_response(1006, '手机号未注册')

    if user['account_status'] == 0:
        return api_response(1007, '账号已被禁用，请联系客服')

    # 验证密码
    if not verify_password(password, user['password_hash']):
        return api_response(1008, '密码错误')

    token = set_token(user['customer_id'], 'customer')
    return api_response(0, '登录成功', {
        'customer_id': user['customer_id'],
        'token': token,
        'phone': user['phone'],
        'nickname': user['nickname'],
        'address': user['address']
    })


@customer_bp.route('/api/customer/logout', methods=['POST'])
@login_required
def logout():
    """退出登录"""
    token = request.headers.get('Authorization', '')[7:]
    remove_token(token)
    return api_response(0, '已退出登录')


@customer_bp.route('/api/customer/profile', methods=['GET'])
@customer_required
def get_profile():
    """获取个人信息"""
    user = db.query_one(
        '''SELECT customer_id, phone, nickname, address,
                  account_status, created_at
           FROM Customer WHERE customer_id = %s''',
        (request.user_id,))

    if not user:
        return api_response(2001, '用户不存在')

    # 获取订单统计
    stats = db.query_one(
        '''SELECT * FROM v_customer_order_summary
           WHERE customer_id = %s''', (request.user_id,))

    user['stats'] = stats
    return api_response(0, 'success', user)


@customer_bp.route('/api/customer/profile', methods=['PUT'])
@customer_required
def update_profile():
    """更新个人信息"""
    data = request.get_json()
    nickname = data.get('nickname')
    address = data.get('address')

    updates = []
    params = []
    if nickname is not None:
        updates.append('nickname = %s')
        params.append(nickname)
    if address is not None:
        updates.append('address = %s')
        params.append(address)

    if not updates:
        return api_response(1009, '没有要更新的内容')

    params.append(request.user_id)
    db.execute(
        f'UPDATE Customer SET {", ".join(updates)} WHERE customer_id = %s',
        params)
    return api_response(0, '更新成功')


@customer_bp.route('/api/customer/change-password', methods=['PUT'])
@customer_required
@ratelimit(max_requests=5, window=60)
def change_password():
    """修改密码"""
    data = request.get_json()
    old_password = data.get('old_password', '').strip()
    new_password = data.get('new_password', '').strip()

    if not old_password or not new_password:
        return api_response(1001, '密码不能为空')
    if len(new_password) < 6:
        return api_response(1003, '新密码长度不能少于6位')

    # 验证旧密码
    user = db.query_one(
        'SELECT password_hash FROM Customer WHERE customer_id = %s',
        (request.user_id,))
    if not user or not verify_password(old_password, user['password_hash']):
        return api_response(1010, '旧密码错误')

    new_hash = hash_password(new_password)
    db.execute(
        'UPDATE Customer SET password_hash = %s WHERE customer_id = %s',
        (new_hash, request.user_id))
    return api_response(0, '密码修改成功')
