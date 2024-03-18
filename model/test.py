from db_mgr import DBManager

db = DBManager()
#db.insert_data('userinfo', ('root', 'pass', 1, 'everyone, admin'))


#print(db.query_user_data('userinfo', 'username', 'root')['password'])

#result = db.query_user_table(0, 5)
#print(result)
#db.create_table('issue_list', ['id INTEGER PRIMARY KEY', 'username TEXT', 'time INTEGER', 'issue TEXT'])

db.close_connection()
