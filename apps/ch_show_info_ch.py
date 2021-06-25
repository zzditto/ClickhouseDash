"""
@Author: LWZ
@Datetime: 2021/6/25 17:01
@File: ch_show_info_ch.py
@Description: clickhouse 左边区域，数据库信息 & 数据库连接信息
"""
import json
import os
from datetime import datetime, timedelta

import dash_core_components as dcc
import dash_html_components as html
import dash_table
import pandas as pd
import plotly.express as px
from dash.dependencies import Input, Output, State
from pandas import DataFrame
import dash_bootstrap_components as dbc
import re
from clickhouse_driver import Client, errors
from app import app
from pathlib import PurePath
import configparser
from utils.constant import Constant
from utils.util_basic import UtilBasic
from utils.util_clickhouse import UtilClickHouse

# 基本参数
# file_name
file_name = os.path.basename(__file__).split(".")[0]

# 获取工具类对象
obj_const = Constant()
obj_util_basic = UtilBasic()
obj_util_ch = UtilClickHouse()

# 获取logging，config，project_path
path_project = obj_util_basic.func_project_path()
logger = obj_util_basic.func_logging(file_name)
config = obj_util_basic.func_conf(obj_const.CLICKHOUSE_DASH)
# 获取ch参数
host = config.get("CLICKHOUSE", "host")
port = config.getint("CLICKHOUSE", "port")
user = config.get("CLICKHOUSE", "user")
password = config.get("CLICKHOUSE", "password")
database = config.get("CLICKHOUSE", "database")
send_receive_timeout = config.getint("CLICKHOUSE", "send_receive_timeout")

# 获取clickhouse 连接
client_ch = obj_util_ch.func_client(host=host, port=port, user=user, password=password, database=database)

# 数据库连接信息 表单
host = dbc.FormGroup([
    dbc.Label("Host", width=4),
    dbc.Col(dbc.Input(type='text', value=host, id="host_connect"), width=8)
], row=True)

port = dbc.FormGroup([
    dbc.Label("Port", width=4),
    dbc.Col(dbc.Input(type='text', value=port, id="port_connect"), width=8)
], row=True)

user = dbc.FormGroup([
    dbc.Label("Name", width=4),
    dbc.Col(dbc.Input(type='text', value=user, id="name_connect"), width=8)
], row=True)
password = dbc.FormGroup([
    dbc.Label("Password", width=4),
    dbc.Col(dbc.Input(type='password', value=password, id="password_connect"), width=8)
], row=True)
database = dbc.FormGroup([
    dbc.Label("DataBase", width=4),
    dbc.Col(dbc.Input(type='text', value=database, id="database_connect"), width=8)
], row=True)

button_clear_submit = dbc.FormGroup([
    dbc.Col(dbc.Button("确认", color="primary", id="submit_connect", style={"width": "100%"}), style={"text-align": "right"})
], row=True)

# 主视图
layout = html.Div([
    html.H6(html.B("数据库连接信息")),
    html.Hr(),
    dbc.Form(children=[host, port, user, password, database, button_clear_submit]),
    dbc.Alert(id="alert_connect", children="", color="", duration=3000, is_open=True, ),

    html.H6(html.B("DataBases")),
    dbc.ListGroup(children="", id="list_group_dbs"),

    html.H6(html.B("Tables"), style={"margin-top": "20px"}),
    dbc.ListGroup(children="", id="list_group_tables"),

])


# 数据处理
# 左边部分，显示数据库信息和表信息
# 数据库连接信息，有默认值，也可以修改连接数据，每次修改提交之后，应该判断是否正确，如果错误，则alert，如果正确，则将正确的结果写入ini配置文件中
# 数据库和表信息应该在提交了连接信息之后更新，
@app.callback(
    Output("alert_connect", "children"),
    Output("alert_connect", "color"),
    Output("alert_connect", "is_open"),
    Output("list_group_dbs", "children"),
    Output("list_group_tables", "children"),
    Input("submit_connect", "n_clicks"),
    State("host_connect", "value"),
    State("port_connect", "value"),
    State("name_connect", "value"),
    State("password_connect", "value"),
    State("database_connect", "value"),
    State("alert_connect", "is_open")

)
def func_form_connect(submit_connect, host_connect, port_connect, name_connect, password_connect, database_connect, is_open):
    """
    根据表单提交的信息，判断连接信息是否正确，并alert对应信息，且如果正确，则将信息写入ini配置文件中
    :param is_open:
    :param host_connect:
    :param port_connect:
    :param name_connect:
    :param password_connect:
    :param database_connect:
    :param submit_connect:
    :return:
    """
    logger.info(f"{host_connect}, {port_connect}, {name_connect}, {password_connect}, {database_connect}, {submit_connect}")

    lst_return_dbs = []
    lst_return_tables = []

    # 连接ch判断，是否能够连接
    try:
        client = obj_util_ch.func_client(host=host_connect, port=port_connect, user=name_connect, password=password_connect, database=database_connect)
        result = client.execute("show databases;")
        logger.info(result)
        logger.info("连接成功")

        # 将连接成功的配置写入到ini配置文件中
        config['CLICKHOUSE'] = {
            "host": host_connect,
            "port": port_connect,
            "user": name_connect,
            "password": password_connect,
            "database": database_connect,
            "send_receive_timeout": 5
        }
        file_config = path_project.joinpath(obj_const.CONF, obj_const.CLICKHOUSE_DASH + ".ini")
        with open(file_config, mode="w", encoding="utf-8") as config_file:
            config.write(config_file)

        # 数据库和表信息
        lst_dbs = client.execute("show databases;")
        lst_tables = client.execute("show tables;")

        for db in lst_dbs:
            lst_return_dbs.append(dbc.ListGroupItem(db))

        for table in lst_tables:
            lst_return_tables.append(dbc.ListGroupItem(table))

        # 返回alert数据
        if submit_connect:
            return "连接成功..", "success", not is_open, lst_return_dbs, lst_return_tables
        return "连接成功..", "success", is_open, lst_return_dbs, lst_return_tables
    except Exception as e:
        # 主要是捕获此异常errors.ServerException，表示连接失败
        logger.error("连接失败")
        logger.error(e)
        if submit_connect:
            return "连接失败..", "danger", not is_open, lst_return_dbs, lst_return_tables
        return "连接失败..", "danger", is_open, lst_return_dbs, lst_return_tables
