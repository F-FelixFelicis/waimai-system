# -*- coding: utf-8 -*-
# 外卖管理系统 - 订单API路由

from flask import Blueprint, request
from db import db
from utils import login_required, customer_required, \
    merchant_required, api_response

order_bp = Blueprint('order', __name__)


@order_bp.route('/api/order/create', methods=['POST'])
@customer_required
def create_order():
    """用户下单（使用存储过程 sp_create_order）"""
    data = request.get_json()
    merchant_id = data.get('merchant_id')
    address = data.get('address', '').strip()

    if not merchant_id:
        return api_response(6001, '缺少商家ID')

    # 获取默认地址
    if not address:
        user = db.query_one(
            'SELECT address FROM Customer WHERE customer_id = %s',
            (request.user_id,))
        if user and user['address']:
            address = user['address']
        else:
            return api_response(6002, '请填写收货地址')

    # 调用存储过程下单（在同一连接中完成调用和OUT参数读取）
    try:
        out_vars = db.call_proc('sp_create_order', (
            request.user_id,
            merchant_id,
            address,
            0,  # p_order_id OUT
            0,  # p_status_code OUT
        ))

        order_id = out_vars.get('@_sp_create_order_3', 0)
        status_code = out_vars.get('@_sp_create_order_4', -1)

        if status_code == 0:
            return api_response(0, '下单成功', {
                'order_id': int(order_id) if order_id else 0,
                'status_code': int(status_code)
            })
        elif status_code == 1:
            return api_response(6003, '购物车为空，请先添加菜品')
        else:
            return api_response(6004, '下单失败，请重试')
    except Exception as e:
        return api_response(6004, f'下单异常：{str(e)}')


@order_bp.route('/api/order/create-simple', methods=['POST'])
@customer_required
def create_order_simple():
    """用户下单（应用层实现，不依赖存储过程）"""
    data = request.get_json()
    merchant_id = data.get('merchant_id')
    address = data.get('address', '').strip()

    if not merchant_id:
        return api_response(6001, '缺少商家ID')

    if not address:
        user = db.query_one(
            'SELECT address FROM Customer WHERE customer_id = %s',
            (request.user_id,))
        if user and user['address']:
            address = user['address']
        else:
            return api_response(6002, '请填写收货地址')

    # 事务：计算购物车总额 → 生成订单 → 清空购物车
    conn = None
    try:
        # 1. 计算购物车（同时取菜品名称用于订单快照）
        cart_items = db.query_all(
            '''SELECT c.cart_id, c.quantity, d.dish_id, d.dish_name, d.price, d.sale_status
               FROM Cart c
               JOIN Dish d ON c.dish_id = d.dish_id
               WHERE c.customer_id = %s AND c.merchant_id = %s''',
            (request.user_id, merchant_id))

        if not cart_items:
            return api_response(6003, '购物车为空，请先添加菜品')

        # 检查所有菜品是否还在售
        offline = [i for i in cart_items if i['sale_status'] != 1]
        if offline:
            return api_response(6005, '部分菜品已下架，请重新选择')

        # 2. 计算总金额
        total_amount = sum(float(i['price']) * i['quantity'] for i in cart_items)

        # 3. 在同一连接中手动管理事务（显式传递 order_id，避免 LAST_INSERT_ID() 不可靠）
        conn = db.get_raw_connection()
        conn.autocommit = False
        cursor = conn.cursor()

        # 3a. 创建订单
        cursor.execute(
            '''INSERT INTO `Order` (customer_id, merchant_id, total_amount, delivery_address)
               VALUES (%s, %s, %s, %s)''',
            (request.user_id, merchant_id, total_amount, address))
        order_id = cursor.lastrowid

        # 3b. 插入订单明细（使用显式捕获的 order_id）
        for item in cart_items:
            cursor.execute(
                '''INSERT INTO OrderItem (order_id, dish_id, dish_name, price, quantity)
                   VALUES (%s, %s, %s, %s, %s)''',
                (order_id, item['dish_id'], item['dish_name'], item['price'], item['quantity']))

        # 3c. 清空该商家购物车
        cursor.execute(
            'DELETE FROM Cart WHERE customer_id = %s AND merchant_id = %s',
            (request.user_id, merchant_id))

        conn.commit()

        # 记录日志（使用新连接，自动提交）
        db.execute(
            '''INSERT INTO merchant_order_log (order_id, merchant_id, action_type, old_status, new_status)
               VALUES (%s, %s, 'CREATE', NULL, 'pending')''',
            (order_id, merchant_id))

        return api_response(0, '下单成功', {
            'order_id': order_id,
            'total_amount': round(total_amount, 2),
            'item_count': len(cart_items)
        })
    except Exception as e:
        if conn:
            try:
                conn.rollback()
            except Exception:
                pass
        return api_response(6004, f'下单失败：{str(e)}')
    finally:
        if conn:
            try:
                conn.autocommit = True
                conn.close()
            except Exception:
                pass


@order_bp.route('/api/order/customer', methods=['GET'])
@customer_required
def customer_orders():
    """用户查看自己的订单"""
    status = request.args.get('status', '').strip()
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    offset = (page - 1) * page_size

    conditions = ['o.customer_id = %s']
    params = [request.user_id]

    if status:
        conditions.append('o.order_status = %s')
        params.append(status)

    where = 'WHERE ' + ' AND '.join(conditions)

    orders = db.query_all(
        f'''SELECT o.*, m.store_name AS merchant_name,
                   m.contact_phone AS merchant_phone
            FROM `Order` o
            JOIN Merchant m ON o.merchant_id = m.merchant_id
            {where}
            ORDER BY o.created_at DESC
            LIMIT %s OFFSET %s''',
        params + [page_size, offset])

    # 总数
    total = db.query_one(
        f'SELECT COUNT(*) as cnt FROM `Order` o {where}', params)

    return api_response(0, 'success', {
        'orders': orders,
        'total': total['cnt'] if total else 0,
        'page': page,
        'page_size': page_size
    })


@order_bp.route('/api/order/<int:order_id>', methods=['GET'])
@login_required
def get_order_detail(order_id):
    """获取订单详情"""
    order = db.query_one(
        '''SELECT o.*, m.store_name AS merchant_name,
                  m.contact_phone AS merchant_phone,
                  c.nickname AS customer_name, c.phone AS customer_phone
           FROM `Order` o
           JOIN Merchant m ON o.merchant_id = m.merchant_id
           JOIN Customer c ON o.customer_id = c.customer_id
           WHERE o.order_id = %s''',
        (order_id,))

    if not order:
        return api_response(6006, '订单不存在')

    # 权限检查
    role = request.user_role
    if role == 'customer' and order['customer_id'] != request.user_id:
        return api_response(6007, '无权查看此订单')
    if role == 'merchant' and order['merchant_id'] != request.user_id:
        return api_response(6007, '无权查看此订单')

    # 获取订单日志
    logs = db.query_all(
        '''SELECT * FROM merchant_order_log
           WHERE order_id = %s
           ORDER BY log_time ASC''',
        (order_id,))

    # 获取订单明细（菜品列表）
    items = db.query_all(
        '''SELECT item_id, dish_id, dish_name, price, quantity,
                  ROUND(price * quantity, 2) AS subtotal
           FROM OrderItem
           WHERE order_id = %s
           ORDER BY item_id''',
        (order_id,))

    order['logs'] = logs
    order['items'] = items
    return api_response(0, 'success', order)


@order_bp.route('/api/merchant/orders', methods=['GET'])
@merchant_required
def merchant_orders():
    """商家查看自己的订单"""
    status = request.args.get('status', '').strip()
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    offset = (page - 1) * page_size

    conditions = ['o.merchant_id = %s']
    params = [request.user_id]

    if status:
        conditions.append('o.order_status = %s')
        params.append(status)

    where = 'WHERE ' + ' AND '.join(conditions)

    orders = db.query_all(
        f'''SELECT o.*, c.nickname AS customer_name, c.phone AS customer_phone
            FROM `Order` o
            JOIN Customer c ON o.customer_id = c.customer_id
            {where}
            ORDER BY
              CASE o.order_status
                WHEN 'pending' THEN 1
                WHEN 'accepted' THEN 2
                WHEN 'delivering' THEN 3
                ELSE 4
              END,
              o.created_at ASC
            LIMIT %s OFFSET %s''',
        params + [page_size, offset])

    total = db.query_one(
        f'SELECT COUNT(*) as cnt FROM `Order` o {where}', params)

    return api_response(0, 'success', {
        'orders': orders,
        'total': total['cnt'] if total else 0,
        'page': page,
        'page_size': page_size
    })


@order_bp.route('/api/merchant/order/<int:order_id>/status', methods=['PUT'])
@merchant_required
def update_order_status(order_id):
    """商家更新订单状态"""
    data = request.get_json()
    new_status = data.get('status', '').strip()

    valid_statuses = ['accepted', 'delivering', 'completed', 'cancelled']
    if new_status not in valid_statuses:
        return api_response(6008,
                            f'无效的状态值，可取：{", ".join(valid_statuses)}')

    # 使用存储过程（在同一连接中完成调用和OUT参数读取）
    try:
        out_vars = db.call_proc('sp_update_order_status', (
            order_id,
            request.user_id,
            new_status,
            0,  # p_result_code OUT
        ))

        result_code = out_vars.get('@_sp_update_order_status_3', -1)

        if result_code == 0:
            status_map = {
                'accepted': '已接单',
                'delivering': '配送中',
                'completed': '已完成',
                'cancelled': '已取消'
            }
            return api_response(0, f'订单{status_map.get(new_status, new_status)}')
        elif result_code == 1:
            return api_response(6009, '非本商家订单，无权操作')
        elif result_code == 2:
            return api_response(6010, '订单已完结，不可修改')
        else:
            return api_response(6011, '操作失败')
    except Exception:
        # 存储过程不可用时，使用应用层实现
        return _update_status_app(order_id, request.user_id, new_status)


def _update_status_app(order_id, merchant_id, new_status):
    """应用层订单状态更新（备用方案）"""
    try:
        order = db.query_one(
            'SELECT order_id, merchant_id, order_status FROM `Order` WHERE order_id = %s',
            (order_id,))
        if not order:
            return api_response(6006, '订单不存在')
        if order['merchant_id'] != merchant_id:
            return api_response(6009, '非本商家订单，无权操作')
        if order['order_status'] in ('completed', 'cancelled'):
            return api_response(6010, '订单已完结，不可修改')

        old_status = order['order_status']

        # 只更新订单状态，日志由 tri_order_status_log 触发器自动记录
        sqls = [
            ('''UPDATE `Order` SET order_status = %s,
                 completed_at = IF(%s = 'completed', NOW(), completed_at)
                 WHERE order_id = %s''',
             (new_status, new_status, order_id)),
        ]

        db.execute_transaction(sqls)

        status_map = {
            'accepted': '已接单', 'delivering': '配送中',
            'completed': '已完成', 'cancelled': '已取消'
        }
        return api_response(0, f'订单{status_map.get(new_status, new_status)}')
    except Exception as e:
        return api_response(6011, f'操作失败：{str(e)}')


@order_bp.route('/api/merchant/pending-orders', methods=['GET'])
@merchant_required
def pending_orders():
    """商家查看待处理订单（使用视图）"""
    orders = db.query_all(
        '''SELECT * FROM v_merchant_pending_orders
           WHERE merchant_id = %s
           ORDER BY created_at ASC''',
        (request.user_id,))

    return api_response(0, 'success', orders)
