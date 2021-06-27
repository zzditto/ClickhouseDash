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
config_2 = obj_util_basic.func_conf(obj_const.CLICKHOUSE_DASH_2)

# 获取ch参数
host = config.get("CLICKHOUSE", "host")
port = config.getint("CLICKHOUSE", "port")
user = config.get("CLICKHOUSE", "user")
password = config.get("CLICKHOUSE", "password")
database = config.get("CLICKHOUSE", "database")
send_receive_timeout = config.getint("CLICKHOUSE", "send_receive_timeout")

# 获取限制条数
flag_num = config_2.getint("OTHER", "flag_num")

# 获取clickhouse 连接
client_ch = obj_util_ch.func_client(host=host, port=port, user=user, password=password, database=database)

# 主视图
layout = html.Div([
    # alert
    dbc.Alert(id="alert_query", children="", color="", duration=3000, is_open=True),
    dbc.Alert(id="alert_query_2", children="", color="", duration=3000, is_open=True),

    # sql模块
    html.H4([dbc.Badge("SQL", className="ml-1", pill=True, color="primary")]),
    # dcc.Textarea(
    #     id='textarea_sql',
    #     style={'width': '100%', 'height': 100},
    # ),
    dbc.Textarea(className="mb-3", placeholder="请输入sql", id='textarea_sql', style={'width': '100%', 'height': 100}, bs_size="md"),
    html.Hr(),

    # 选择模块
    html.H4([dbc.Badge("参数", className="ml-1", pill=True, color="primary")]),
    dbc.Row([
        dbc.Col([
            dcc.Dropdown(
                options=[
                    {'label': 'New York City', 'value': 'NYC'},
                    {'label': 'Montreal', 'value': 'MTL'},
                    {'label': 'San Francisco', 'value': 'SF'}
                ],
                placeholder="数据表",
            )
        ], width=3),
        dbc.Col([
            dcc.Dropdown(
                options=[
                    {'label': 'New York City', 'value': 'NYC'},
                    {'label': 'Montreal', 'value': 'MTL'},
                    {'label': 'San Francisco', 'value': 'SF'}
                ],
                placeholder="字段选择",
                multi=True
            )
        ]),
    ]),
    dbc.Card([
        dbc.CardHeader("条件选择"),
        dbc.CardBody([
            html.Div([
                dbc.Row([
                    dbc.Col([
                        dcc.Dropdown(
                            options=[
                                {'label': 'New York City', 'value': 'NYC'},
                                {'label': 'Montreal', 'value': 'MTL'},
                                {'label': 'San Francisco', 'value': 'SF'}
                            ],
                            placeholder="字段",
                        )
                    ]),
                    dbc.Col([
                        dcc.Dropdown(
                            options=[
                                {'label': 'New York City', 'value': 'NYC'},
                                {'label': 'Montreal', 'value': 'MTL'},
                                {'label': 'San Francisco', 'value': 'SF'}
                            ],
                            placeholder="条件",
                        )
                    ]),
                    dbc.Col([
                        dbc.Input(type="text", bs_size="lg", ),
                    ]),
                    dbc.Col([
                        dcc.Dropdown(
                            id="dd_and_or",
                            options=[
                                {'label': 'and', 'value': "and"},
                                {'label': 'or', 'value': "or"},
                            ],
                            placeholder="与或",
                        )
                    ], width=2),
                ], align="center"),
            ]),

            html.Div([
                dbc.Row([
                    dbc.Col([
                        dcc.Dropdown(
                            options=[
                                {'label': 'New York City', 'value': 'NYC'},
                                {'label': 'Montreal', 'value': 'MTL'},
                                {'label': 'San Francisco', 'value': 'SF'}
                            ],
                            placeholder="字段",
                        )
                    ]),
                    dbc.Col([
                        dcc.Dropdown(
                            options=[
                                {'label': 'New York City', 'value': 'NYC'},
                                {'label': 'Montreal', 'value': 'MTL'},
                                {'label': 'San Francisco', 'value': 'SF'}
                            ],
                            placeholder="条件",
                        )
                    ]),
                    dbc.Col([
                        dbc.Input(type="text", bs_size="lg", ),
                    ]),
                    dbc.Col([
                        dcc.Dropdown(
                            options=[
                                {'label': 'and', 'value': 'and'},
                                {'label': 'or', 'value': 'or'},
                            ],
                            placeholder="与或",
                        )
                    ], width=2),
                ], align="center"),
            ], style={"margin-top": "5px"}),
            html.Div([
                dbc.Row([
                    dbc.Col([
                        dcc.Dropdown(
                            options=[
                                {'label': 'New York City', 'value': 'NYC'},
                                {'label': 'Montreal', 'value': 'MTL'},
                                {'label': 'San Francisco', 'value': 'SF'}
                            ],
                            placeholder="字段",
                        )
                    ]),
                    dbc.Col([
                        dcc.Dropdown(
                            options=[
                                {'label': 'New York City', 'value': 'NYC'},
                                {'label': 'Montreal', 'value': 'MTL'},
                                {'label': 'San Francisco', 'value': 'SF'}
                            ],
                            placeholder="条件",
                        )
                    ]),
                    dbc.Col([
                        dbc.Input(type="text", bs_size="lg", ),
                    ]),
                    dbc.Col([
                        dcc.Dropdown(
                            options=[
                                {'label': 'and', 'value': 'and'},
                                {'label': 'or', 'value': 'or'},
                            ],
                            placeholder="与或",
                        )
                    ], width=2),
                ], align="center"),
            ], style={"margin-top": "5px"}, id="condition_3", hidden=True),

        ])
    ], style={"margin-top": "10px"}),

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
            dbc.Button("清除输入", outline=True, color="primary", className="mr-1"),
            dbc.Button("查询结果", outline=True, color="primary", className="mr-1", id="query", type="submit"),
            dbc.Button("结果导出", outline=True, color="primary", className="mr-1"),
        ], width=10)
    ], align="center", style={"text-align": "right"}),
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


# sql 区域，获取输入的sql，查询clickhouse数据，返回df
@app.callback(
    Output("table_query_result", "columns"),
    Output("table_query_result", "data"),
    Output("alert_query", "children"),
    Output("alert_query", "color"),
    Output("alert_query", "is_open"),
    Input("query", "n_clicks"),
    State("textarea_sql", "value"),
    State("alert_query", "is_open")
)
def func_query_ch(n_clicks, textarea_sql, is_open):
    """
    根据sql或者选择的条件，查询ch，并返回数据
    :param is_open:
    :param n_clicks:
    :param textarea_sql:
    :return:
    """
    logger.info(f"查询按钮点击次数：{n_clicks}")

    return_columns = []
    return_data = []
    if textarea_sql is not None:
        logger.info("使用SQL类型查询")
        try:
            if "limit" not in textarea_sql:
                textarea_sql = str(textarea_sql).replace(";", "") + " limit " + str(flag_num)
            logger.info(f"SQL: {textarea_sql}")
            lst_ch_result = client_ch.execute(textarea_sql)
            if len(lst_ch_result) > flag_num:
                df_ch_result = pd.DataFrame(lst_ch_result[0:flag_num])
            else:
                df_ch_result = pd.DataFrame(lst_ch_result)
            return_columns = [{"name": str(i), "id": str(i)} for i in df_ch_result.columns.tolist()]
            return_data = df_ch_result.to_dict("records")
            if n_clicks:
                return return_columns, return_data, "查询成功", "success", not is_open
            return return_columns, return_data, "查询成功", "success", is_open,
        except Exception as e:
            logger.error("sql语句错误")
            logger.error(e)
            if n_clicks:
                return return_columns, return_data, "查询失败", "danger", not is_open
            return return_columns, return_data, "查询失败", "danger", is_open
    else:
        logger.info("使用参数类型查询")
        return_columns = None
        return_data = None

        return return_columns, return_data, "", "", is_open,


@app.callback(
    Output("alert_query_2", "children"),
    Output("alert_query_2", "color"),
    Output("alert_query_2", "is_open"),
    Output("condition_3", "hidden"),
    Input("dd_and_or", "value"),
    State("alert_query_2", "is_open"),
)
def test(value, is_open):
    print(value)
    if value:
        return value, "danger", not is_open, False
    return value, "danger", is_open, True
