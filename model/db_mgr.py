# SQLite 相关代码

from model.utils import *
import sqlite3

DATABASE = './data/user.db'

class DBManager:
    def __init__(self):
        self.conn = sqlite3.connect(DATABASE)
        self.cursor = self.conn.cursor()
    
    def table_exists(self, table_name):
        self.cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table_name}'")
        return self.cursor.fetchone() is not None

    def create_table(self, table_name, columns):
        if self.table_exists(table_name):
            logger.warning(f"{table_name}数据表已存在，请先手动删除再执行创建！")
        else:
            columns_str = ', '.join(columns)
            query = f'CREATE TABLE {table_name} ({", ".join(columns)})'
            self.cursor.execute(query)
            self.conn.commit()
            logger.info(f"{table_name}数据表创建成功")
    
    def insert_data(self, table_name, data):
        placeholders = ', '.join(['?'] * (len(data)))
        query = f'INSERT INTO {table_name} VALUES (NULL, {placeholders})'
        self.cursor.execute(query, data)
        self.conn.commit()
    
    def delete_data(self, table_name, id):
        query = f'DELETE FROM {table_name} WHERE id = ?'
        self.cursor.execute(query, (id,))
        if self.cursor.rowcount > 0:
            self.conn.commit()
            return "删除成功"
        else:
            return "该id不存在"

    def update_user_data(self, table_name, field_name, field_value, update_field, update_value):
        query = f"UPDATE {table_name} SET {update_field} = ? WHERE {field_name} = ?"
        self.cursor.execute(query, (update_value, field_value))
        self.conn.commit()

    def query_table(self, table_name, condition=None):
        if condition:
            query = f'SELECT * FROM {table_name} WHERE {condition}'
        else:
            query = f'SELECT * FROM {table_name}'
        self.cursor.execute(query)
        return self.cursor.fetchall()
    
    def query_user_table(self, start, length): # 分页查询
        query = f"SELECT * FROM userinfo LIMIT {start}, {length}"
        self.cursor.execute(query)
        list_tup_userinfos = self.cursor.fetchall()  # 使用 fetchall() 来获取所有结果行
        list_dic_userinfos = []
        for i in list_tup_userinfos:
            dic_userinfo = {}
            dic_userinfo['用户id'] = i[0]
            dic_userinfo['用户名'] = i[1]
            dic_userinfo['状态'] = i[3]
            dic_userinfo['最后登录时间'] = i[4]
            dic_userinfo['属组'] = i[5].split(',')
            list_dic_userinfos.append(dic_userinfo)
        return list_dic_userinfos

    def query_issue_table(self, start, length):
        query = f"SELECT * FROM issue_list LIMIT {start}, {length}"
        self.cursor.execute(query)
        list_tup_issues = self.cursor.fetchall()
        list_dic_issues = []
        for i in list_tup_issues:
            dic_issue = {}
            dic_issue['问题id'] = i[0]
            dic_issue['用户名'] = i[1]
            dic_issue['提交时间'] = i[2]
            dic_issue['反馈内容'] = i[3]
            list_dic_issues.append(dic_issue)
        return list_dic_issues

    def query_user_data(self, table_name, field_name, value):
        query = f"SELECT * FROM {table_name} WHERE {field_name} = ?"
        self.cursor.execute(query, (value,))
        tup_userinfo = self.cursor.fetchone()
        if tup_userinfo:
            dic_userinfo = {}
            dic_userinfo['id'] = tup_userinfo[0]
            dic_userinfo['username'] = tup_userinfo[1]
            dic_userinfo['password'] = tup_userinfo[2]
            dic_userinfo['state'] = tup_userinfo[3]
            dic_userinfo['latest_login_time'] = tup_userinfo[4]
            dic_userinfo['groups'] = tup_userinfo[5].split(',')
            dic_userinfo['uid'] = tup_userinfo[6]
            return dic_userinfo
        else:
            return None

    def close_connection(self):
        self.conn.close()
