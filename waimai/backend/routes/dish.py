# -*- coding: utf-8 -*-
# 外卖管理系统 - 菜品API路由

from flask import Blueprint, request
from db import db
from utils import login_required, merchant_required, api_response

dish_bp = Blueprint('dish', __name__)


@dish_bp.route('/api/dish/list', methods=['GET'])
def get_dish_list():
    """获取菜品列表（C端进店看菜单，使用视图）"""
    merchant_id = request.args.get('merchant_id')
    category = request.args.get('category', '').strip()

    if not merchant_id:
        return api_response(4001, '缺少商家ID')

    if category:
        dishes = db.query_all(
            '''SELECT dish_id, dish_name, price, category,
                      description, image_url
               FROM v_active_merchant_dishes
               WHERE merchant_id = %s AND category = %s
               ORDER BY category, price''',
            (merchant_id, category))
    else:
        dishes = db.query_all(
            '''SELECT dish_id, dish_name, price, category,
                      description, image_url
               FROM v_active_merchant_dishes
               WHERE merchant_id = %s
               ORDER BY category, price''',
            (merchant_id,))

    # 同时返回商家信息
    merchant = db.query_one(
        'SELECT merchant_id, store_name, business_hours FROM Merchant WHERE merchant_id = %s',
        (merchant_id,))

    return api_response(0, 'success', {
        'merchant': merchant,
        'dishes': dishes
    })


@dish_bp.route('/api/dish/categories', methods=['GET'])
def get_categories():
    """获取某商家的菜品分类"""
    merchant_id = request.args.get('merchant_id')
    if not merchant_id:
        return api_response(4001, '缺少商家ID')

    categories = db.query_all(
        '''SELECT DISTINCT category
           FROM v_active_merchant_dishes
           WHERE merchant_id = %s
             AND category IS NOT NULL
           ORDER BY category''',
        (merchant_id,))

    return api_response(0, 'success',
                        [c['category'] for c in categories if c['category']])


# ======= 商家端菜品管理 =======

@dish_bp.route('/api/merchant/dish/list', methods=['GET'])
@merchant_required
def merchant_dish_list():
    """商家查看自己的菜品列表"""
    sale_status = request.args.get('sale_status', type=int)
    category = request.args.get('category', '').strip()

    conditions = ['merchant_id = %s']
    params = [request.user_id]

    if sale_status is not None:
        conditions.append('sale_status = %s')
        params.append(sale_status)
    if category:
        conditions.append('category = %s')
        params.append(category)

    where = 'WHERE ' + ' AND '.join(conditions)
    dishes = db.query_all(
        f'SELECT * FROM Dish {where} ORDER BY category, dish_id', params)

    return api_response(0, 'success', dishes)


@dish_bp.route('/api/merchant/dish/add', methods=['POST'])
@merchant_required
def add_dish():
    """商家添加菜品"""
    data = request.get_json()
    dish_name = data.get('dish_name', '').strip()
    price = data.get('price')
    category = data.get('category', '').strip() or None
    description = data.get('description', '').strip() or None
    image_url = data.get('image_url', '').strip() or None

    if not dish_name:
        return api_response(4002, '菜品名称不能为空')
    if price is None or float(price) < 0:
        return api_response(4003, '价格不能为负数')

    dish_id = db.execute(
        '''INSERT INTO Dish (merchant_id, dish_name, price, category, description, image_url)
           VALUES (%s, %s, %s, %s, %s, %s)''',
        (request.user_id, dish_name, price, category, description, image_url))

    return api_response(0, '添加成功', {'dish_id': dish_id})


@dish_bp.route('/api/merchant/dish/<int:dish_id>', methods=['PUT'])
@merchant_required
def update_dish(dish_id):
    """商家修改菜品"""
    # 验证菜品归属
    dish = db.query_one(
        'SELECT * FROM Dish WHERE dish_id = %s AND merchant_id = %s',
        (dish_id, request.user_id))
    if not dish:
        return api_response(4004, '菜品不存在或无权操作')

    data = request.get_json()
    updates = []
    params = []

    for field in ['dish_name', 'price', 'category', 'description', 'image_url', 'sale_status']:
        if field in data and data[field] is not None:
            updates.append(f'{field} = %s')
            params.append(data[field])

    if not updates:
        return api_response(1009, '没有要更新的内容')

    params.append(dish_id)
    db.execute(
        f'UPDATE Dish SET {", ".join(updates)} WHERE dish_id = %s', params)
    return api_response(0, '更新成功')


@dish_bp.route('/api/merchant/dish/<int:dish_id>', methods=['DELETE'])
@merchant_required
def delete_dish(dish_id):
    """商家删除菜品"""
    dish = db.query_one(
        'SELECT dish_id FROM Dish WHERE dish_id = %s AND merchant_id = %s',
        (dish_id, request.user_id))
    if not dish:
        return api_response(4004, '菜品不存在或无权操作')

    db.execute('DELETE FROM Dish WHERE dish_id = %s', (dish_id,))
    return api_response(0, '删除成功')


@dish_bp.route('/api/merchant/dish/<int:dish_id>/toggle', methods=['PUT'])
@merchant_required
def toggle_dish(dish_id):
    """上架/下架菜品"""
    dish = db.query_one(
        'SELECT sale_status FROM Dish WHERE dish_id = %s AND merchant_id = %s',
        (dish_id, request.user_id))
    if not dish:
        return api_response(4004, '菜品不存在或无权操作')

    new_status = 0 if dish['sale_status'] == 1 else 1
    db.execute(
        'UPDATE Dish SET sale_status = %s WHERE dish_id = %s',
        (new_status, dish_id))
    return api_response(0,
                        '下架成功' if new_status == 0 else '上架成功',
                        {'sale_status': new_status})
