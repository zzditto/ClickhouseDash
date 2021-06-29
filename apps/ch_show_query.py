"""
@Author: LWZ
@Datetime: 2021/6/25 17:02
@File: ch_show_query.py
@Description: 中间部分，数据查询和展示部分
"""
import json
import dash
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

# 获取所有的数据表
lst_tables_source = client_ch.execute("show tables;")
lst_tables = [str(i).replace(r"('", "").replace(r"',)", "") for i in lst_tables_source]

# 主视图
layout = html.Div([
    # alert
    dbc.Alert(id="alert_query", children="", color="", duration=3000, is_open=False),

    # sql模块
    html.H4([dbc.Badge("SQL", className="ml-1", pill=True, color="primary")]),
    dbc.Textarea(className="mb-3", placeholder="请输入sql", id='textarea_sql', style={'width': '100%', 'height': 100}, bs_size="md"),
    html.Hr(),

    # 选择模块
    html.H4([dbc.Badge("参数", className="ml-1", pill=True, color="primary")]),

    # 基本信息选择
    dbc.Row([
        dbc.Col([
            dcc.Dropdown(
                id="dd_tables",
                options=[{"label": i, "value": i} for i in lst_tables],
                placeholder="数据表",
            )
        ], width=3),
        dbc.Col([
            dcc.Dropdown(
                id="dd_columns",
                placeholder="字段选择",
                multi=True
            )
        ]),
    ]),
    dbc.Card([
        dbc.CardHeader("条件选择"),
        dbc.CardBody([
            html.Div([

                # 条件选择 第一行
                dbc.Row([
                    dbc.Col([
                        dcc.Dropdown(
                            id="condition_dd_columns_1",
                            placeholder="字段",
                        )
                    ]),
                    dbc.Col([
                        dcc.Dropdown(
                            id="condition_condition_1",
                            options=[
                                {'label': '>', 'value': '>'},
                                {'label': '=', 'value': '='},
                                {'label': '<', 'value': '<'},
                                {'label': '>=', 'value': '>='},
                                {'label': '<=', 'value': '<='},
                            ],
                            placeholder="条件",
                        )
                    ]),
                    dbc.Col([
                        dbc.Input(type="text", bs_size="lg", id="condition_input_1"),
                    ]),
                    dbc.Col([
                        dcc.Dropdown(
                            id="dd_and_or_1",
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
                # 第二行
                dbc.Row([
                    dbc.Col([
                        dcc.Dropdown(
                            id="condition_dd_columns_2",
                            placeholder="字段",
                        )
                    ]),
                    dbc.Col([
                        dcc.Dropdown(
                            id="condition_condition_2",
                            options=[
                                {'label': '>', 'value': '>'},
                                {'label': '=', 'value': '='},
                                {'label': '<', 'value': '<'},
                                {'label': '>=', 'value': '>='},
                                {'label': '<=', 'value': '<='},
                            ],
                            placeholder="条件",
                        )
                    ]),
                    dbc.Col([
                        dbc.Input(type="text", bs_size="lg", id="condition_input_2"),
                    ]),
                    dbc.Col([
                        dcc.Dropdown(
                            id="dd_and_or_2",
                            options=[
                                {'label': 'and', 'value': 'and'},
                                {'label': 'or', 'value': 'or'},
                            ],
                            placeholder="与或",
                        )
                    ], width=2),
                ], align="center"),
            ], style={"marginTop": "5px"}, hidden=True, id="div_row_2"),

            html.Div([
                # 第三行
                dbc.Row([
                    dbc.Col([
                        dcc.Dropdown(
                            id="condition_dd_columns_3",
                            placeholder="字段",
                        )
                    ]),
                    dbc.Col([
                        dcc.Dropdown(
                            id="condition_condition_3",
                            options=[
                                {'label': '>', 'value': '>'},
                                {'label': '=', 'value': '='},
                                {'label': '<', 'value': '<'},
                                {'label': '>=', 'value': '>='},
                                {'label': '<=', 'value': '<='},
                            ],
                            placeholder="条件",
                        )
                    ]),
                    dbc.Col([
                        dbc.Input(type="text", bs_size="lg", id="condition_input_3"),
                    ]),
                    dbc.Col([
                        dcc.Dropdown(
                            id="dd_and_or_3",
                            options=[
                                {'label': 'and', 'value': 'and'},
                                {'label': 'or', 'value': 'or'},
                            ],
                            placeholder="与或",
                        )
                    ], width=2),
                ], align="center"),
            ], style={"marginTop": "5px"}, id="div_row_3", hidden=True),

        ])
    ], style={"marginTop": "10px"}),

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
            dbc.Button("清除输入", outline=True, color="primary", className="mr-1", id="clear"),
            dbc.Button("查询结果", outline=True, color="primary", className="mr-1", id="query", type="submit"),
            html.Span([
                dbc.Button("结果导出", outline=True, color="primary", className="mr-1", id="button_download"),
                dcc.Download(id="download_result")
            ])

        ], width=10)
    ], align="center", style={"textAlign": "right"}),
    html.Br(),

    # 数据展示区域
    html.Div([
        dash_table.DataTable(
            id="table_query_result",
            # page_size=10,
            # sort_action='native',
            # filter_action='native'
            fixed_rows={'headers': True},
            filter_action='native',
            style_table={
                'height': 500,
            },
            style_data={
                'width': '150px', 'minWidth': '150px', 'maxWidth': '150px',
                'overflow': 'hidden',
                'textOverflow': 'ellipsis',
            }
        )
    ])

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
    State("alert_query", "is_open"),
    # 参数选择模块，输入的参数
    # 1. flag_sql_choice, 选择sql还是参数
    State("flag_sql_choice", "value"),
    State("dd_tables", "value"),  # 数据表
    State("dd_columns", "value"),  # 字段列表
    State("condition_dd_columns_1", "value"),  # 条件选择第一行， 字段
    State("condition_condition_1", "value"),  # 条件选择第一行， 条件
    State("condition_input_1", "value"),  # 条件选择第一行， input
    State("dd_and_or_1", "value"),  # 条件选择第一行， 与或
    State("condition_dd_columns_2", "value"),  # 条件选择第二行， 字段
    State("condition_condition_2", "value"),  # 条件选择第二行， 条件
    State("condition_input_2", "value"),  # 条件选择第二行， input
    State("dd_and_or_2", "value"),  # 条件选择第一行， 与或
    State("condition_dd_columns_3", "value"),  # 条件选择第三行， 字段
    State("condition_condition_3", "value"),  # 条件选择第三行， 条件
    State("condition_input_3", "value"),  # 条件选择第三行， input
)
def func_query_ch(n_clicks, textarea_sql, is_open, flag_sql_choice, dd_tables, dd_columns, condition_dd_columns_1, condition_condition_1, condition_input_1, dd_and_or_1, condition_dd_columns_2,
                  condition_condition_2, condition_input_2, dd_and_or_2, condition_dd_columns_3, condition_condition_3, condition_input_3):
    """
    根据sql或者选择的条件，查询ch，并返回数据
    :param dd_and_or_2:
    :param dd_and_or_1:
    :param condition_input_3:
    :param condition_condition_3:
    :param condition_dd_columns_3:
    :param condition_input_2:
    :param condition_condition_2:
    :param condition_dd_columns_2:
    :param condition_input_1:
    :param condition_condition_1:
    :param condition_dd_columns_1:
    :param dd_columns:
    :param dd_tables:
    :param flag_sql_choice:
    :param is_open:
    :param n_clicks:
    :param textarea_sql:
    :return:
    """
    logger.info(f"查询按钮点击次数：{n_clicks}")

    return_columns = None
    return_data = None

    if flag_sql_choice == "sql":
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
            logger.info("SQL为空")
            if n_clicks:
                return return_columns, return_data, "sql为空", "danger", not is_open
            return return_columns, return_data, "sql为空", "danger", is_open
    else:
        if dd_tables:
            if dd_columns:
                if dd_columns == r"*":
                    sql_result = f"select * from {dd_tables};"
                else:
                    if condition_dd_columns_1 and condition_condition_1 and condition_input_1:
                        if dd_and_or_1 and condition_dd_columns_2 and condition_condition_2 and condition_input_2:
                            if dd_and_or_2 and condition_dd_columns_3 and condition_condition_3 and condition_input_3:
                                sql_result = f"select {','.join(dd_columns)} from {dd_tables} where {condition_dd_columns_1} {condition_condition_1} '{condition_input_1}' {dd_and_or_1} {condition_dd_columns_2} {condition_condition_2} '{condition_input_2}' {dd_and_or_2} {condition_dd_columns_3} {condition_condition_3} '{condition_input_3}'"
                            else:
                                sql_result = f"select {','.join(dd_columns)} from {dd_tables} where {condition_dd_columns_1} {condition_condition_1} '{condition_input_1}' {dd_and_or_1} {condition_dd_columns_2} {condition_condition_2} '{condition_input_2}'"

                        else:
                            sql_result = f"select {','.join(dd_columns)} from {dd_tables} where {condition_dd_columns_1} {condition_condition_1} '{condition_input_1}'"

                    else:
                        sql_result = f"select {','.join(dd_columns)} from {dd_tables};"

                logger.info(f"参数选择sql：{sql_result}")

                try:

                    if "limit" not in sql_result:
                        sql_result = str(sql_result).replace(";", "") + " limit " + str(flag_num)
                    lst_ch_result = client_ch.execute(sql_result)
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
                logger.info("未选择字段")
                if n_clicks:
                    return return_columns, return_data, "未选择字段", "danger", not is_open
                return return_columns, return_data, "未选择字段", "danger", is_open

        else:
            logger.info("未选择数据表")
            if n_clicks:
                return return_columns, return_data, "未选择数据表", "danger", not is_open
            return return_columns, return_data, "未选择数据表", "danger", is_open


@app.callback(
    Output("div_row_2", "hidden"),
    Output("div_row_3", "hidden"),
    Input("dd_and_or_1", "value"),
    Input("dd_and_or_2", "value"),
)
def func_condition_hidden(dd_and_or_1, dd_and_or_2):
    if dd_and_or_1:
        if dd_and_or_2:
            return False, False
        else:
            return False, True
    else:
        return True, True


@app.callback(
    Output("dd_columns", "options"),
    Output("condition_dd_columns_1", "options"),
    Output("condition_dd_columns_2", "options"),
    Output("condition_dd_columns_3", "options"),
    Input("dd_tables", "value")
)
def func_get_columns(value):
    """
    根据表名获取对应表的字段
    :param value:
    :return:
    """
    database_use = config.get("CLICKHOUSE", "database")

    if value:
        logger.info(f"获取{value}表对应字段")
        result_columns = client_ch.execute(f"select distinct name from system.columns where database='{database_use}' and table='{value}'")
        df = pd.DataFrame(result_columns)
        lst_columns = df.loc[:, 0].values.tolist()

        lst_tmp = [{"label": i, "value": i} for i in lst_columns]
        lst_tmp_1 = [{"label": "*", "value": "*"}] + lst_tmp

        return lst_tmp_1, [{"label": i, "value": i} for i in lst_columns], [{"label": i, "value": i} for i in lst_columns], [{"label": i, "value": i} for i in lst_columns]
    else:
        return [{"label": "", "value": ""}], [{"label": "", "value": ""}], [{"label": "", "value": ""}], [{"label": "", "value": ""}]


@app.callback(
    Output("textarea_sql", "value"),
    Output("dd_tables", "value"),
    Output("dd_columns", "value"),
    Output("condition_dd_columns_1", "value"),
    Output("condition_condition_1", "value"),
    Output("condition_input_1", "value"),
    Output("dd_and_or_1", "value"),
    Output("condition_dd_columns_2", "value"),
    Output("condition_condition_2", "value"),
    Output("condition_input_2", "value"),
    Output("dd_and_or_2", "value"),
    Output("condition_dd_columns_3", "value"),
    Output("condition_condition_3", "value"),
    Output("condition_input_3", "value"),
    Output("dd_and_or_3", "value"),
    Input("clear", "n_clicks")
)
def func_clear_all(n_clicks):
    """
    清除输入
    :param n_clicks:
    :return:
    """
    logger.info(f"清除输入：{n_clicks}")

    return None, None, None, None, None, None, None, None, None, None, None, None, None, None, None


@app.callback(
    Output("download_result", "data"),
    Input("button_download", "n_clicks"),
    Input("table_query_result", "data"),
    prevent_initial_call=True,
)
def func_download_result(n_clicks, data):
    ctx = dash.callback_context
    if not ctx.triggered:
        button_id = 'No clicks yet'
    else:
        button_id = ctx.triggered[0]['prop_id'].split('.')[0]
        if button_id == "button_download":
            logger.info(f"结果导出：{n_clicks}")
            time_now = datetime.now().strftime("%Y%m%d%H%M%S")
            df = pd.DataFrame(data)
            return dcc.send_data_frame(df.to_csv, time_now + ".csv", index=False)
