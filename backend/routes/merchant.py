# -*- coding: utf-8 -*-
# 外卖管理系统 - 商家API路由

from flask import Blueprint, request
from db import db
from utils import hash_password, verify_password, set_token, \
    remove_token, login_required, merchant_required, ratelimit, api_response

merchant_bp = Blueprint('merchant', __name__)


@merchant_bp.route('/api/merchant/login', methods=['POST'])
@ratelimit(max_requests=10, window=60)
def login():
    """商家登录"""
    data = request.get_json()
    phone = data.get('phone', '').strip()
    password = data.get('password', '').strip()

    if not phone or not password:
        return api_response(1001, '手机号和密码不能为空')

    merchant = db.query_one(
        '''SELECT merchant_id, store_name, contact_name, contact_phone,
                  store_address, business_hours, audit_status, password_hash
           FROM Merchant WHERE contact_phone = %s''', (phone,))

    if not merchant:
        return api_response(3001, '商家不存在')

    if merchant['audit_status'] == 0:
        return api_response(3002, '店铺审核中，请耐心等待')
    if merchant['audit_status'] == 2:
        return api_response(3003, '店铺审核未通过')

    # 验证密码
    if not verify_password(password, merchant['password_hash']):
        return api_response(1008, '密码错误')

    token = set_token(merchant['merchant_id'], 'merchant')
    return api_response(0, '登录成功', {
        'merchant_id': merchant['merchant_id'],
        'token': token,
        'store_name': merchant['store_name'],
        'contact_name': merchant['contact_name'],
        'store_address': merchant['store_address'],
        'business_hours': merchant['business_hours'],
        'audit_status': merchant['audit_status']
    })


@merchant_bp.route('/api/merchant/logout', methods=['POST'])
@login_required
def logout():
    """退出登录"""
    token = request.headers.get('Authorization', '')[7:]
    remove_token(token)
    return api_response(0, '已退出登录')


@merchant_bp.route('/api/merchant/list', methods=['GET'])
def get_merchant_list():
    """获取已审核通过的商家列表（C端首页）"""
    keyword = request.args.get('keyword', '').strip()

    if keyword:
        merchants = db.query_all(
            '''SELECT merchant_id, store_name, store_address,
                      business_hours, contact_phone
               FROM Merchant
               WHERE audit_status = 1
                 AND store_name LIKE %s
               ORDER BY merchant_id''',
            (f'%{keyword}%',))
    else:
        merchants = db.query_all(
            '''SELECT merchant_id, store_name, store_address,
                      business_hours, contact_phone
               FROM Merchant
               WHERE audit_status = 1
               ORDER BY merchant_id''')

    return api_response(0, 'success', merchants)


@merchant_bp.route('/api/merchant/dashboard', methods=['GET'])
@merchant_required
def dashboard():
    """商家后台仪表盘"""
    merchant_id = request.user_id

    # 商家信息
    merchant = db.query_one(
        '''SELECT * FROM Merchant WHERE merchant_id = %s''', (merchant_id,))

    # 菜品数量
    dish_count = db.query_one(
        'SELECT COUNT(*) as total FROM Dish WHERE merchant_id = %s',
        (merchant_id,))

    # 各状态订单数量
    order_stats = db.query_all(
        '''SELECT order_status, COUNT(*) as count
           FROM `Order`
           WHERE merchant_id = %s
           GROUP BY order_status''', (merchant_id,))

    # 今日订单数
    today_orders = db.query_one(
        '''SELECT COUNT(*) as total
           FROM `Order`
           WHERE merchant_id = %s
             AND DATE(created_at) = CURDATE()''', (merchant_id,))

    return api_response(0, 'success', {
        'merchant': merchant,
        'dish_count': dish_count['total'] if dish_count else 0,
        'order_stats': order_stats,
        'today_orders': today_orders['total'] if today_orders else 0,
    })
