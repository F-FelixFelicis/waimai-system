# -*- coding: utf-8 -*-
# 外卖管理系统 - 购物车API路由

from flask import Blueprint, request
from db import db
from utils import customer_required, api_response

cart_bp = Blueprint('cart', __name__)


@cart_bp.route('/api/cart/list', methods=['GET'])
@customer_required
def get_cart():
    """获取购物车列表"""
    items = db.query_all(
        '''SELECT c.cart_id, c.customer_id, c.dish_id, c.merchant_id,
                  c.quantity, c.added_at, c.updated_at,
                  d.dish_name, d.price, d.image_url, d.category,
                  m.store_name AS merchant_name,
                  ROUND(d.price * c.quantity, 2) AS subtotal
           FROM Cart c
           JOIN Dish d ON c.dish_id = d.dish_id
           JOIN Merchant m ON c.merchant_id = m.merchant_id
           WHERE c.customer_id = %s AND d.sale_status = 1
           ORDER BY c.added_at DESC''',
        (request.user_id,))

    total_count = sum(i['quantity'] for i in items)
    total_amount = sum(float(i['subtotal']) for i in items)

    return api_response(0, 'success', {
        'items': items,
        'total_count': total_count,
        'total_amount': round(total_amount, 2)
    })


@cart_bp.route('/api/cart/add', methods=['POST'])
@customer_required
def add_to_cart():
    """加入购物车"""
    data = request.get_json()
    dish_id = data.get('dish_id')
    quantity = data.get('quantity', 1)

    if not dish_id:
        return api_response(5001, '缺少菜品ID')
    if quantity <= 0:
        return api_response(5002, '数量必须大于0')

    # 获取菜品信息（确保菜品在售）
    dish = db.query_one(
        'SELECT dish_id, merchant_id, sale_status FROM Dish WHERE dish_id = %s',
        (dish_id,))
    if not dish:
        return api_response(5003, '菜品不存在')
    if dish['sale_status'] != 1:
        return api_response(5004, '该菜品已下架')

    # 检查购物车中是否已存在同一菜品
    exist = db.query_one(
        'SELECT cart_id, quantity FROM Cart WHERE customer_id = %s AND dish_id = %s',
        (request.user_id, dish_id))

    if exist:
        # 累加数量
        new_qty = exist['quantity'] + quantity
        db.execute(
            'UPDATE Cart SET quantity = %s WHERE cart_id = %s',
            (new_qty, exist['cart_id']))
        return api_response(0, '已更新购物车数量', {
            'cart_id': exist['cart_id'],
            'quantity': new_qty,
            'action': 'update'
        })
    else:
        # 新增记录
        cart_id = db.execute(
            '''INSERT INTO Cart (customer_id, dish_id, merchant_id, quantity)
               VALUES (%s, %s, %s, %s)''',
            (request.user_id, dish_id, dish['merchant_id'], quantity))
        return api_response(0, '已加入购物车', {
            'cart_id': cart_id,
            'quantity': quantity,
            'action': 'insert'
        })


@cart_bp.route('/api/cart/<int:cart_id>', methods=['PUT'])
@customer_required
def update_cart_item(cart_id):
    """更新购物车数量"""
    data = request.get_json()
    quantity = data.get('quantity', 0)

    # 验证归属
    item = db.query_one(
        'SELECT cart_id FROM Cart WHERE cart_id = %s AND customer_id = %s',
        (cart_id, request.user_id))
    if not item:
        return api_response(5005, '购物车记录不存在')

    if quantity <= 0:
        # 数量<=0则删除
        db.execute('DELETE FROM Cart WHERE cart_id = %s', (cart_id,))
        return api_response(0, '已移除菜品', {'action': 'delete'})

    db.execute(
        'UPDATE Cart SET quantity = %s WHERE cart_id = %s',
        (quantity, cart_id))
    return api_response(0, '已更新数量', {'quantity': quantity, 'action': 'update'})


@cart_bp.route('/api/cart/<int:cart_id>', methods=['DELETE'])
@customer_required
def remove_from_cart(cart_id):
    """从购物车中移除"""
    item = db.query_one(
        'SELECT cart_id FROM Cart WHERE cart_id = %s AND customer_id = %s',
        (cart_id, request.user_id))
    if not item:
        return api_response(5005, '购物车记录不存在')

    db.execute('DELETE FROM Cart WHERE cart_id = %s', (cart_id,))
    return api_response(0, '已移除')


@cart_bp.route('/api/cart/clear', methods=['DELETE'])
@customer_required
def clear_cart():
    """清空购物车"""
    db.execute(
        'DELETE FROM Cart WHERE customer_id = %s', (request.user_id,))
    return api_response(0, '购物车已清空')
