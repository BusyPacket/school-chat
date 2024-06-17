from model.db_mgr import DBManager
import hashlib
import os

if __name__ == "__main__":
    DATA_PATH = "./data/"
    if not os.path.exists(DATA_PATH):
        os.mkdir(DATA_PATH)

    db = DBManager()

    # 创建 userinfo 数据表，这里 group 是关键字，所以要用中括号框起来
    db.create_table(
        "userinfo",
        [
            "id INTEGER PRIMARY KEY",
            "username TEXT",
            "password TEXT",
            "state INTEGER",
            "latest_login_time INTEGER",
            "groups TEXT",
            "uid TEXT",
        ],
    )

    # 创建 root 用户
    userinfo = db.query_user_data("userinfo", "username", "root")
    if userinfo is None:
        root_password = "schoolchat"
        sha256_hash = hashlib.sha256(root_password.encode()).hexdigest()
        db.insert_data("userinfo", ("root", sha256_hash, 1, "", "everyone,admins", "0"))
        print(f"成功创建root用户，密码：{root_password}")

    # 创建 issue_list 数据表
    db.create_table(
        "issue_list",
        ["id INTEGER PRIMARY KEY", "username TEXT", "time INTEGER", "issue TEXT"],
    )

    # 创建 note_list 数据表
    db.create_table(
        "note_list",
        [
            "user_uuid TEXT",
            "note_id TEXT",
            "note_name TEXT",
            "last_save_time INTEGER",
            "data TEXT",
        ],
    )

    db.close_connection()
