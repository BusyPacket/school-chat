# ------------------------
# 警告：不要随意执行这个文件
# ------------------------

from model.db_mgr import DBManager
import hashlib

db = DBManager()

# 创建 userinfo 数据表
db.create_table('userinfo', ['id INTEGER PRIMARY KEY', 'username TEXT', 'password TEXT', 'state INTEGER', '[group] TEXT'])
# 这里 group 是关键字，所以要用中括号框起来

# 创建 root 用户,目前不需要加密了！
# root_password = 'school_chat'
# sha256_hash = hashlib.sha256(root_password.encode()).hexdigest()
# db.insert_data('userinfo', ('root', sha256_hash, 1, 1))

# 创建 issue_list 数据表
db.create_table('issue_list', ['id INTEGER PRIMARY KEY', 'username TEXT', 'time INTEGER', 'issue TEXT'])

db.close_connection()