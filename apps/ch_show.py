"""
@Author: LWZ
@Datetime: 2021/6/23 17:49
@File: ch_show.py
@Description: 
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

# 基本布局
layout = html.Div([
    dbc.Row([
        dbc.Col([
            html.P("数据库信息"),
            dbc.ListGroup(
                [
                    dbc.ListGroupItemHeading("DataBases"),
                    dbc.ListGroupItem("Item 1"),
                    dbc.ListGroupItem("Item 2"),
                    dbc.ListGroupItem("Item 3"),
                ]
            ),
            html.P(),
            dbc.ListGroup(
                [
                    dbc.ListGroupItemHeading("Tables"),
                    dbc.ListGroupItem("Item 1"),
                    dbc.ListGroupItem("Item 2"),
                    dbc.ListGroupItem("Item 3"),
                ]
            ),

        ], width=2),
        dbc.Col([
            html.P('中间'),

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

        ], width=8),
        dbc.Col([
            html.P("右边")
        ], width=2)
    ]),
])


# 数据处理
# ch 连接
def func_get_client():
    host = 'localhost'  # 服务器地址
    port = 9000  # 端口
    user = 'default'  # 用户名
    password = ''  # 密码
    database = 'ch_test'  # 数据库
    send_receive_timeout = 5  # 超时时间
    return Client(host=host, port=port, user=user, password=password, database=database, send_receive_timeout=send_receive_timeout)


# 获取公共的client
client_ch = func_get_client()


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
    print(n_clicks)
    print(textarea_sql)
    if textarea_sql is not None:
        lst_ch_result = client_ch.execute(textarea_sql)
        df_ch_result = pd.DataFrame(lst_ch_result)

        return_columns = [{"name": str(i), "id": str(i)} for i in df_ch_result.columns.tolist()]
        return_data = df_ch_result.to_dict("records")
    else:
        return_columns = None
        return_data = None

    return return_columns, return_data
