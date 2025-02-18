from flask import Blueprint, render_template
from flask_login import login_required

from model.log import logger
from markdown import markdown
from model.decorator import state_check_required

app_update_page = Blueprint("app_update_page", __name__)


def make_update_html():
    file = open("update_log.md", "r", encoding="utf-8").read()

    # 使用 H1 标题（#）作为分隔符，将文件内容分割成多个部分
    sections = file.split("\n## ")[1:]  # 我们从索引1开始，因为第一个元素将是空字符串
    sections.reverse()  # 反转版本展示顺序
    reversed_markdown = "\n## ".join(
        sections
    )  # 在每个部分前添加 H2 标题并将它们合并成一个字符串
    reversed_markdown = f"## {reversed_markdown}"  # 第一行特殊处理, 手动添加
    title = "# 更新日志\n"
    reversed_markdown = title + reversed_markdown
    html = markdown(reversed_markdown)  # 将md格式转成html
    css = '<link href="../static/css/update.css" type="text/css" rel="stylesheet" />\n'
    html += css
    with open("templates/update.html", "w+", encoding="utf-8") as file:
        file.write(html)
    logger.info("更新日志 templates/update.html 已自动生成")


make_update_html()


@app_update_page.route("/update_page", methods=["GET"])
@login_required
@state_check_required
def update_page():
    return render_template("update.html")
