"""
@Author: LWZ
@Datetime: 2021/6/25 17:02
@File: ch_show_query.py
@Description: 中间部分，数据查询和展示部分
"""
import re
import uuid

import dash
from dash import html, dcc, dash_table
from dash.dependencies import Input, Output, State
import pandas as pd
import dash_bootstrap_components as dbc

from app import app
from utils.constant import CLICKHOUSE_DASH
from utils.util_basic import get_conf, get_logger
from utils.util_clickhouse import UtilClickHouse

logger = get_logger(__name__)

config = get_conf(CLICKHOUSE_DASH)
flag_num = config.getint("OTHER", "max_rows")

# SQL语句白名单：只允许只读操作
ALLOWED_SQL_PREFIXES = re.compile(
    r"^\s*(SELECT|SHOW|DESCRIBE|EXPLAIN|WITH)\b",
    re.IGNORECASE
)

# 合法标识符：字母、数字、下划线、点号
VALID_IDENTIFIER = re.compile(r"^[a-zA-Z_][a-zA-Z0-9_.]*$")

# 条件行的运算符选项
CONDITION_OPTIONS = [
    {'label': '>', 'value': '>'},
    {'label': '=', 'value': '='},
    {'label': '<', 'value': '<'},
    {'label': '>=', 'value': '>='},
    {'label': '<=', 'value': '<='},
]

AND_OR_OPTIONS = [
    {'label': 'and', 'value': 'and'},
    {'label': 'or', 'value': 'or'},
]


def _build_condition_row(row_index, hidden=False):
    """构建一行条件选择UI"""
    return html.Div([
        dbc.Row([
            dbc.Col([dcc.Dropdown(id=f"condition_dd_columns_{row_index}", placeholder="字段")]),
            dbc.Col([dcc.Dropdown(id=f"condition_condition_{row_index}", options=CONDITION_OPTIONS, placeholder="条件")]),
            dbc.Col([dbc.Input(type="text", size="lg", id=f"condition_input_{row_index}")]),
            dbc.Col([dcc.Dropdown(id=f"dd_and_or_{row_index}", options=AND_OR_OPTIONS, placeholder="与或")], width=2),
        ], align="center"),
    ], style={"marginTop": "5px"} if row_index > 1 else {}, hidden=hidden, id=f"div_row_{row_index}")


def _get_client():
    """懒初始化：每次回调时从配置创建新的ClickHouse连接"""
    cfg = get_conf(CLICKHOUSE_DASH)
    return UtilClickHouse.func_client(
        host=cfg.get("CLICKHOUSE", "host"),
        port=cfg.getint("CLICKHOUSE", "port"),
        user=cfg.get("CLICKHOUSE", "user"),
        password=cfg.get("CLICKHOUSE", "password"),
        database=cfg.get("CLICKHOUSE", "database"),
    )


def _validate_sql(sql_text):
    """校验SQL语句是否为安全的只读操作，返回 (is_valid, error_msg)"""
    if not sql_text or not sql_text.strip():
        return False, "sql为空"
    if not ALLOWED_SQL_PREFIXES.match(sql_text):
        return False, "仅允许 SELECT/SHOW/DESCRIBE/EXPLAIN 语句"
    return True, None


def _execute_query(sql, params=None):
    """执行查询并返回 (columns, data, error_msg)。error_msg为None表示成功。"""
    client = _get_client()
    try:
        if params:
            lst_result, col_names = client.execute(sql, parameters=params)
        else:
            lst_result, col_names = client.execute(sql)

        if not lst_result:
            return [], [], None

        df = pd.DataFrame(lst_result, columns=col_names)
        for col in df.columns:
            if df[col].dtype == object and len(df) > 0 and isinstance(df[col].iloc[0], uuid.UUID):
                df[col] = df[col].astype(str)
        columns = [{"name": str(i), "id": str(i)} for i in df.columns.tolist()]
        data = df.to_dict("records")
        return columns, data, None
    except Exception as e:
        logger.error(f"查询失败: {e}")
        return [], [], str(e)
    finally:
        client.close()


# 主视图
layout = html.Div([
    # alert
    dbc.Alert(id="alert_query", children="", color="", duration=3000, is_open=False),

    # sql模块
    html.H4([dbc.Badge("SQL", className="ms-1", pill=True, color="primary")]),
    dbc.Textarea(
        className="mb-3", placeholder="请输入sql",
        id='textarea_sql', style={'width': '100%', 'height': 100}, size="md"
    ),
    html.Hr(),

    # 选择模块
    html.H4([dbc.Badge("参数", className="ms-1", pill=True, color="primary")]),

    # 基本信息选择
    dbc.Row([
        dbc.Col([
            dcc.Dropdown(id="dd_tables", placeholder="数据表")
        ], width=3),
        dbc.Col([
            dcc.Dropdown(id="dd_columns", placeholder="字段选择", multi=True)
        ]),
    ]),

    dbc.Card([
        dbc.CardHeader("条件选择"),
        dbc.CardBody([
            _build_condition_row(1),
            _build_condition_row(2, hidden=True),
            _build_condition_row(3, hidden=True),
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
            dbc.Button("清除输入", outline=True, color="primary", className="me-1", id="clear"),
            dbc.Button("查询结果", outline=True, color="primary", className="me-1", id="query", type="submit"),
            html.Span([
                dbc.Button("结果导出", outline=True, color="primary", className="me-1", id="button_download"),
                dcc.Download(id="download_result")
            ])
        ], width=10)
    ], align="center", style={"textAlign": "right"}),
    html.Br(),

    # 数据展示区域
    html.Div([
        html.Div(id="query_result_info", style={"marginBottom": "5px", "color": "#666"}),
        dash_table.DataTable(
            id="table_query_result",
            page_action='native',
            page_size=20,
            page_current=0,
            sort_action='native',
            fixed_rows={'headers': True},
            filter_action='native',
            style_table={'height': 500},
            style_data={
                'width': '150px', 'minWidth': '150px', 'maxWidth': '150px',
                'overflow': 'hidden',
                'textOverflow': 'ellipsis',
            },
            style_header={
                'backgroundColor': '#f8f9fa',
                'fontWeight': 'bold',
            },
        )
    ])
])


@app.callback(
    Output("table_query_result", "columns"),
    Output("table_query_result", "data"),
    Output("alert_query", "children"),
    Output("alert_query", "color"),
    Output("alert_query", "is_open"),
    Output("query_result_info", "children"),
    Input("query", "n_clicks"),
    State("textarea_sql", "value"),
    State("alert_query", "is_open"),
    State("flag_sql_choice", "value"),
    State("dd_tables", "value"),
    State("dd_columns", "value"),
    State("condition_dd_columns_1", "value"),
    State("condition_condition_1", "value"),
    State("condition_input_1", "value"),
    State("dd_and_or_1", "value"),
    State("condition_dd_columns_2", "value"),
    State("condition_condition_2", "value"),
    State("condition_input_2", "value"),
    State("dd_and_or_2", "value"),
    State("condition_dd_columns_3", "value"),
    State("condition_condition_3", "value"),
    State("condition_input_3", "value"),
)
def func_query_ch(n_clicks, textarea_sql, is_open, flag_sql_choice, dd_tables, dd_columns,
                  c_col_1, c_op_1, c_val_1, and_or_1,
                  c_col_2, c_op_2, c_val_2, and_or_2,
                  c_col_3, c_op_3, c_val_3):
    """根据sql或者选择的条件，查询clickhouse并返回数据"""

    error_prefix = [], [],

    if flag_sql_choice == "sql":
        # SQL模式
        is_valid, err_msg = _validate_sql(textarea_sql)
        if not is_valid:
            return *error_prefix, err_msg, "danger", not is_open, ""

        sql = textarea_sql.strip().rstrip(";")
        if "limit" not in sql.lower():
            sql += f" LIMIT {flag_num}"

        logger.info(f"SQL查询: {sql}")
        columns, data, error = _execute_query(sql)

        if error:
            return *error_prefix, f"查询失败: {error}", "danger", not is_open, ""
        row_count = len(data)
        info = f"共 {row_count} 条记录"
        return columns, data, "查询成功", "success", not is_open, info

    else:
        # 参数模式
        conditions = [
            (c_col_1, c_op_1, c_val_1, and_or_1),
            (c_col_2, c_op_2, c_val_2, and_or_2),
            (c_col_3, c_op_3, c_val_3, None),
        ]

        if not dd_tables:
            return *error_prefix, "未选择数据表", "danger", not is_open, ""
        if not dd_columns:
            return *error_prefix, "未选择字段", "danger", not is_open, ""

        # 校验标识符合法性
        if not VALID_IDENTIFIER.match(dd_tables):
            return *error_prefix, "数据表名称不合法", "danger", not is_open, ""

        # 构建SQL
        if "*" in dd_columns:
            sql = f"SELECT * FROM {dd_tables}"
        else:
            for col_name in dd_columns:
                if not VALID_IDENTIFIER.match(col_name):
                    return *error_prefix, f"字段名不合法: {col_name}", "danger", not is_open, ""
            columns_str = ", ".join(dd_columns)
            sql = f"SELECT {columns_str} FROM {dd_tables}"

        # 构建WHERE子句（使用参数化查询防注入）
        where_parts = []
        query_params = []
        for col, op, val, and_or in conditions:
            if col and op and val is not None and str(val).strip():
                if not VALID_IDENTIFIER.match(col):
                    return *error_prefix, f"条件字段名不合法: {col}", "danger", not is_open, ""
                where_parts.append((f"{col} {op} %s", and_or))
                query_params.append(str(val))

        if where_parts:
            where_sql_parts = []
            for j, (part, connector) in enumerate(where_parts):
                where_sql_parts.append(part)
                if j < len(where_parts) - 1 and connector:
                    where_sql_parts.append(connector)
            sql += " WHERE " + " ".join(where_sql_parts)

        if "limit" not in sql.lower():
            sql += f" LIMIT {flag_num}"

        logger.info(f"参数查询: {sql}, params={query_params}")

        if query_params:
            columns, data, error = _execute_query(sql, params=query_params)
        else:
            columns, data, error = _execute_query(sql)

        if error:
            return *error_prefix, f"查询失败: {error}", "danger", not is_open, ""
        row_count = len(data)
        info = f"共 {row_count} 条记录"
        return columns, data, "查询成功", "success", not is_open, info


@app.callback(
    Output("div_row_2", "hidden"),
    Output("div_row_3", "hidden"),
    Input("dd_and_or_1", "value"),
    Input("dd_and_or_2", "value"),
)
def func_condition_hidden(dd_and_or_1, dd_and_or_2):
    if dd_and_or_1:
        return False, bool(not dd_and_or_2)
    return True, True


@app.callback(
    Output("dd_tables", "options"),
    Input("url", "pathname"),
)
def func_get_tables(_pathname):
    """页面加载时获取数据表列表"""
    try:
        client = _get_client()
        try:
            lst_result, _ = client.execute("show tables")
            tables = [row[0] if isinstance(row, (list, tuple)) else str(row) for row in lst_result]
            return [{"label": t, "value": t} for t in tables]
        finally:
            client.close()
    except Exception as e:
        logger.error(f"获取表列表失败: {e}")
        return []


@app.callback(
    Output("dd_columns", "options"),
    Output("condition_dd_columns_1", "options"),
    Output("condition_dd_columns_2", "options"),
    Output("condition_dd_columns_3", "options"),
    Input("dd_tables", "value"),
)
def func_get_columns(value):
    """根据表名获取对应表的字段"""
    if not value:
        empty = [{"label": "", "value": ""}]
        return empty, empty, empty, empty

    database_use = get_conf(CLICKHOUSE_DASH).get("CLICKHOUSE", "database")
    logger.info(f"获取{value}表对应字段")

    client = _get_client()
    try:
        result_columns, _ = client.execute(
            "SELECT DISTINCT name FROM system.columns WHERE database=%s AND table=%s",
            parameters=[database_use, value]
        )
        lst_columns = [row[0] if isinstance(row, (list, tuple)) else str(row) for row in result_columns]
        column_options = [{"label": i, "value": i} for i in lst_columns]
        column_options_with_star = [{"label": "*", "value": "*"}] + column_options

        return column_options_with_star, column_options, column_options, column_options
    finally:
        client.close()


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
    Input("clear", "n_clicks"),
)
def func_clear_all(n_clicks):
    """清除所有输入"""
    return [None] * 15


@app.callback(
    Output("download_result", "data"),
    Input("button_download", "n_clicks"),
    Input("table_query_result", "data"),
    prevent_initial_call=True,
)
def func_download_result(n_clicks, data):
    ctx = dash.callback_context
    if not ctx.triggered:
        return dash.no_update

    button_id = ctx.triggered[0]['prop_id'].split('.')[0]
    if button_id == "button_download" and data:
        logger.info(f"结果导出，行数: {len(data)}")
        from datetime import datetime
        time_now = datetime.now().strftime("%Y%m%d%H%M%S")
        df = pd.DataFrame(data)
        return dcc.send_data_frame(df.to_csv, time_now + ".csv", index=False)

    return dash.no_update
