"""
@Author: LWZ
@Datetime: 2021/6/23 17:15
@File: ch_show.py
@Description: 
"""

import json
import os
from datetime import datetime, timedelta

import dash_core_components as dcc
import dash_html_components as html
import pandas as pd
import plotly.express as px
from dash.dependencies import Input, Output
from pandas import DataFrame
import dash_bootstrap_components as dbc

import re
from clickhouse_driver import Client


# 获取数据，进行展示
def init_data():
    # clickhouse 参数
    host = 'localhost'  # 服务器地址
    port = 9000  # 端口
    user = 'zz'  # 用户名
    password = '123456'  # 密码
    database = 'ch_test'  # 数据库
    send_receive_timeout = 5  # 超时时间
    client = Client(host=host, port=port, user=user, password=password, database=database, send_receive_timeout=send_receive_timeout)

    # 读取bilibili unicom表数据
    sql_bilibili_unicom = "select mid,content_id,pv,post_date from omnivoice_bilibili_unicom_tmp limit 10;"
    result_bilibili_unicom = client.execute(sql_bilibili_unicom)

    # 将结果转换为 df
    df = pd.DataFrame(result_bilibili_unicom)
    print(df.head())

    # 获取columns
    result_columns = client.execute("select distinct name from system.columns where database='ch_test' and table='mysql_196'")
    df1 = pd.DataFrame(result_columns)
    lst_columns = df1.loc[:, 0].values.tolist()
    print(df1.head())

    lst_columns_2 = [{"label": i, "value": i} for i in lst_columns]

    print(lst_columns_2)



init_data()
# df_bilibili_unicom = init_data()
# fig = px.line(data_frame=df_bilibili_unicom, x=2, y=1)
#
# # layout
# layout = html.Div([
#     html.Div("bilibili 数据"),
#     dcc.Graph(
#         id='gra',
#         figure=fig
#     )
# ])
