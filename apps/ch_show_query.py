"""
@Author: LWZ
@Datetime: 2021/6/25 17:02
@File: ch_show_query.py
@Description: 中间部分，数据查询和展示部分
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
from clickhouse_driver import Client
from app import app
from pathlib import PurePath
import configparser
from utils.constant import Constant
from utils.util_basic import UtilBasic
from utils.util_clickhouse import UtilClickHouse

layout = html.Div([
    # sql模块
    html.H4([dbc.Badge("SQL", className="ml-1", pill=True, color="primary")]),
    dcc.Textarea(
        id='textarea_sql',
        style={'width': '100%', 'height': 100},
    ),
    html.Hr(),

    # 选择模块
    html.H4([dbc.Badge("参数", className="ml-1", pill=True, color="primary")]),
    dbc.Row([
        dbc.Col([
            dcc.Dropdown(
                id="params_database"
            ),
        ]),
        dbc.Col([
            dcc.Dropdown(
                id="params_table"
            ),
        ]),
    ]),
    html.Hr(),

    # 按钮区域
    dbc.Row([
        dbc.Col([
            dcc.Dropdown(
                id="flag_sql_choice",
                options=[
                    {'label': 'SQL', 'value': 'sql'},
                    {'label': '参数', 'value': 'choice'},
                ],
                value="sql"
            ),
        ], width=2),
        dbc.Col([
            dbc.Button("清除SQL和参数", outline=True, color="primary", className="mr-1"),
            dbc.Button("  查询  ", outline=True, color="primary", className="mr-1", id="query", type="submit"),
            dbc.Button("结果导出", outline=True, color="primary", className="mr-1"),
        ])
    ], align="center"),
    html.Br(),

    # 数据展示区域
    dash_table.DataTable(
        id="table_query_result",
        page_size=10,
        sort_action='native',
        filter_action='native'
    )
])

# 数据处理
# 基本参数
# file_name
file_name = os.path.basename(__file__).split(".")[0]

# 获取工具类对象
obj_util_basic = UtilBasic()
obj_util_ch = UtilClickHouse()

# 获取logging，config，project_path
path_project = obj_util_basic.func_project_path()
logger = obj_util_basic.func_logging(file_name)
config = obj_util_basic.func_conf()

# 获取ch参数
host = config.get("CLICKHOUSE", "host")
port = config.getint("CLICKHOUSE", "port")
user = config.get("CLICKHOUSE", "user")
password = config.get("CLICKHOUSE", "password")
database = config.get("CLICKHOUSE", "database")
send_receive_timeout = config.getint("CLICKHOUSE", "send_receive_timeout")

# 获取clickhouse 连接
client_ch = obj_util_ch.func_client(host=host, port=port, user=user, password=password, database=database)


# sql 区域，获取输入的sql，查询clickhouse数据，返回df
@app.callback(
    Output("table_query_result", "columns"),
    Output("table_query_result", "data"),
    Input("query", "n_clicks"),
    State("textarea_sql", "value")
)
def func_query_ch(n_clicks, textarea_sql):
    """
    根据sql或者选择的条件，查询ch，并返回数据
    :param n_clicks:
    :param textarea_sql:
    :return:
    """
    logger.info(f"查询按钮点击次数：{n_clicks}")
    logger.info(textarea_sql)
    if textarea_sql is not None:
        logger.info("使用SQL类型查询")
        lst_ch_result = client_ch.execute(textarea_sql)
        logger.info(f"查询结果 (部分)：{lst_ch_result[0:3]}")
        df_ch_result = pd.DataFrame(lst_ch_result)
        return_columns = [{"name": str(i), "id": str(i)} for i in df_ch_result.columns.tolist()]
        return_data = df_ch_result.to_dict("records")
    else:
        logger.info("使用参数类型查询")
        return_columns = None
        return_data = None

    return return_columns, return_data
