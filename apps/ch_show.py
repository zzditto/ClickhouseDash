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
from pathlib import PurePath
import configparser
from utils.constant import Constant
from utils.util_basic import UtilBasic
from utils.util_clickhouse import UtilClickHouse
from apps.ch_show_info_ch import layout as left_info_ch_layout
from apps.ch_show_query import layout as center_query_layout

# 基本布局
layout = html.Div([
    dbc.Row([
        dbc.Col([
            html.H6(html.B("数据库连接信息")),
            left_info_ch_layout
        ], width=2),
        dbc.Col([
            html.P('中间'),
            center_query_layout
        ], width=8),
        dbc.Col([
            html.P("右边")
        ], width=2)
    ], style={"margin-top": "10px"}),
])
