from flask import redirect, url_for
from flask_login import logout_user, current_user
from functools import wraps


# 账号封禁检查装饰器
def state_check_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.state == 0:
            logout_user()
            return redirect(url_for("login"))
        return f(*args, **kwargs)

    return decorated_function


# 权限检查装饰器
def check_access(access_group):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # 假设 `current_user` 和 `groups` 是已经定义好的
            if access_group in current_user.groups:
                return func(*args, **kwargs)
            else:
                raise PermissionError("当前用户没有访问权限")

        return wrapper

    return decorator
