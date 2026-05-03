"""
@Author: LWZ
@Datetime: 2021/6/25 17:01
@File: ch_show_info_ch.py
@Description: clickhouse 左边区域，数据库信息 & 数据库连接信息
"""
from dash import html
from dash.dependencies import Input, Output, State
import dash_bootstrap_components as dbc

from app import app
from utils.constant import CLICKHOUSE_DASH, CONF
from utils.util_basic import get_project_path, get_conf, get_logger
from utils.util_clickhouse import UtilClickHouse

logger = get_logger(__name__)

# 从配置文件读取默认连接参数
config = get_conf(CLICKHOUSE_DASH)
default_host = config.get("CLICKHOUSE", "host")
default_port = config.get("CLICKHOUSE", "port")
default_user = config.get("CLICKHOUSE", "user")
default_password = config.get("CLICKHOUSE", "password")
default_database = config.get("CLICKHOUSE", "database")

# 数据库连接信息 表单
row_host = dbc.Row([
    dbc.Col(dbc.Label("Host"), width=4),
    dbc.Col(dbc.Input(type='text', value=default_host, id="host_connect"), width=8)
], className="mb-3")

row_port = dbc.Row([
    dbc.Col(dbc.Label("Port"), width=4),
    dbc.Col(dbc.Input(type='text', value=default_port, id="port_connect"), width=8)
], className="mb-3")

row_user = dbc.Row([
    dbc.Col(dbc.Label("Name"), width=4),
    dbc.Col(dbc.Input(type='text', value=default_user, id="name_connect"), width=8)
], className="mb-3")

row_password = dbc.Row([
    dbc.Col(dbc.Label("Password"), width=4),
    dbc.Col(dbc.Input(type='password', value=default_password, id="password_connect"), width=8)
], className="mb-3")

row_database = dbc.Row([
    dbc.Col(dbc.Label("DataBase"), width=4),
    dbc.Col(dbc.Input(type='text', value=default_database, id="database_connect"), width=8)
], className="mb-3")

button_clear_submit = dbc.Row([
    dbc.Col(dbc.Button("确认", color="primary", id="submit_connect", style={"width": "100%"}), style={"textAlign": "right"})
])

# 主视图
layout = html.Div([
    html.H6(html.B("数据库连接信息")),
    html.Hr(),
    dbc.Form(children=[row_host, row_port, row_user, row_password, row_database, button_clear_submit]),
    dbc.Alert(id="alert_connect", children="", color="", duration=3000, is_open=True),

    html.H6(html.B("DataBases")),
    dbc.ListGroup(children="", id="list_group_dbs"),

    html.H6(html.B("Tables"), style={"marginTop": "20px"}),
    dbc.ListGroup(children="", id="list_group_tables"),
])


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
    State("alert_connect", "is_open"),
)
def func_form_connect(submit_connect, host_connect, port_connect, name_connect, password_connect, database_connect, is_open):
    """
    根据表单提交的信息，判断连接信息是否正确，并alert对应信息，
    且如果正确，则将信息写入ini配置文件中
    """
    logger.info(f"连接请求: {host_connect}:{port_connect}, user={name_connect}, db={database_connect}")

    lst_return_dbs = []
    lst_return_tables = []

    try:
        client = UtilClickHouse.func_client(
            host=host_connect, port=int(port_connect),
            user=name_connect, password=password_connect,
            database=database_connect
        )
        lst_dbs, _ = client.execute("show databases")
        lst_tables, _ = client.execute("show tables")
        logger.info("连接成功")

        # 将连接成功的配置写入到ini配置文件中
        config['CLICKHOUSE'] = {
            "host": host_connect,
            "port": str(port_connect),
            "user": name_connect,
            "password": password_connect,
            "database": database_connect,
            "send_receive_timeout": "5"
        }
        file_config = get_project_path().joinpath(CONF, CLICKHOUSE_DASH + ".ini")
        with open(file_config, mode="w", encoding="utf-8") as config_file:
            config.write(config_file)

        for db in lst_dbs:
            lst_return_dbs.append(dbc.ListGroupItem(db[0] if isinstance(db, (list, tuple)) else db))

        for table in lst_tables:
            lst_return_tables.append(dbc.ListGroupItem(table[0] if isinstance(table, (list, tuple)) else table))

        return "连接成功..", "success", not is_open, lst_return_dbs, lst_return_tables

    except Exception as e:
        logger.error(f"连接失败: {e}")
        return "连接失败..", "danger", not is_open, lst_return_dbs, lst_return_tables
