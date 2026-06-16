# -*- coding: utf-8 -*-
# 外卖管理系统 - 数据库连接模块

import pymysql
from pymysql.cursors import DictCursor
from contextlib import contextmanager
from config import Config


class Database:
    """MySQL 数据库连接管理"""

    def __init__(self):
        self.config = {
            'host': Config.MYSQL_HOST,
            'port': Config.MYSQL_PORT,
            'user': Config.MYSQL_USER,
            'password': Config.MYSQL_PASSWORD,
            'database': Config.MYSQL_DATABASE,
            'charset': Config.MYSQL_CHARSET,
            'cursorclass': DictCursor,
            'autocommit': True,
        }

    def get_raw_connection(self):
        """获取原始数据库连接（调用者负责关闭连接）"""
        return pymysql.connect(**self.config)

    @contextmanager
    def get_connection(self):
        """获取数据库连接的上下文管理器"""
        conn = None
        try:
            conn = pymysql.connect(**self.config)
            yield conn
        except Exception as e:
            if conn:
                conn.rollback()
            raise e
        finally:
            if conn:
                conn.close()

    @contextmanager
    def get_cursor(self, conn=None):
        """获取游标，支持事务控制"""
        own_conn = False
        if conn is None:
            conn = pymysql.connect(**self.config)
            own_conn = True
        cursor = None
        try:
            cursor = conn.cursor()
            yield cursor
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            if cursor:
                cursor.close()
            if own_conn:
                conn.close()

    def execute(self, sql, params=None):
        """执行单条SQL（INSERT/UPDATE/DELETE）"""
        with self.get_cursor() as cursor:
            cursor.execute(sql, params or ())
            return cursor.lastrowid

    def query_one(self, sql, params=None):
        """查询单条记录"""
        with self.get_cursor() as cursor:
            cursor.execute(sql, params or ())
            return cursor.fetchone()

    def query_all(self, sql, params=None):
        """查询多条记录"""
        with self.get_cursor() as cursor:
            cursor.execute(sql, params or ())
            return cursor.fetchall()

    def call_proc(self, proc_name, args=None):
        """调用存储过程，在同一连接中读取OUT参数。

        MySQL存储过程的OUT参数通过会话变量 @_procname_N 返回，
        这些变量只在当前连接中可见。因此必须在同一连接中完成
        存储过程调用和OUT参数读取。

        返回: dict，键为 '@_procname_N'，值为对应的OUT参数值
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            try:
                cursor.callproc(proc_name, args or ())
                conn.commit()

                # 在同一连接中读取所有OUT/INOUT会话变量
                out_params = {}
                if args:
                    for i in range(len(args)):
                        var_name = f'@_{proc_name}_{i}'
                        cursor.execute(f'SELECT {var_name} AS val')
                        row = cursor.fetchone()
                        if row and row['val'] is not None:
                            out_params[var_name] = row['val']
                return out_params
            except Exception:
                conn.rollback()
                raise
            finally:
                cursor.close()

    def execute_transaction(self, sqls):
        """在同一事务中执行多条SQL，返回第一条INSERT生成的自增ID"""
        with self.get_connection() as conn:
            conn.autocommit = False
            cursor = conn.cursor()
            first_row_id = None
            try:
                for sql, params in sqls:
                    cursor.execute(sql, params or ())
                    if first_row_id is None:
                        first_row_id = cursor.lastrowid
                conn.commit()
                return first_row_id or cursor.lastrowid
            except Exception:
                conn.rollback()
                raise
            finally:
                cursor.close()
                conn.autocommit = True


# 全局数据库实例
db = Database()
