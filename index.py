"""
@Author: LWZ
@Datetime: 2021/6/18 14:58
@File: index.py
@Description: 
"""
import sys

sys.path.append("/home/zz/project/project_training/")
import dash_bootstrap_components as dbc
import dash_html_components as html
import dash_core_components as dcc
from dash.dependencies import Input, Output, State
from app import app
from apps import ch_show

# 导航栏值
nav = dbc.Nav([
    dbc.NavLink("Data", href="/apps/ch_show", active="partial"),
    # dbc.NavLink("History", href="/apps/ch_history", active="partial"),
])

# 导航栏布局
navbar = dbc.Navbar([
    html.A(dbc.Row([
        dbc.Col(html.Img(src="/static/tangerine.png", height="30px")),
    ], align="center", no_gutters=True), href="#"),
    dbc.NavbarToggler(id="navbar-toggler"),
    dbc.Collapse(nav, id="navbar-collapse", navbar=True),
])

# 页面整体 布局
app.layout = dbc.Container([
    dcc.Location(id='url', refresh=False),
    dbc.Row(dbc.Col(
        html.Div([navbar])
    ), align="center", ),
    dbc.Row([
        dbc.Col(id="page-content")
    ])
])


# 添加callback用于在小屏幕上进行折叠
@app.callback(
    Output("navbar-collapse", "is_open"),
    [Input("navbar-toggler", "n_clicks")],
    [State("navbar-collapse", "is_open")],
)
def toggle_navbar_collapse(n, is_open):
    if n:
        return not is_open
    return is_open


# 页面跳转
@app.callback(
    Output("page-content", "children"),
    Input("url", "pathname")
)
def display_page(pathname):
    if pathname == "/apps/ch_show":
        return ch_show.layout
    # elif pathname == "/apps/ch_history":
    #     return ch_show.layout
    else:
        return ch_show.layout


if __name__ == '__main__':
    app.run_server(debug=True)
