"""
@Author: LWZ
@Datetime: 2021/6/18 14:56
@File: app.py
@Description: 
"""

import dash
import dash_bootstrap_components as dbc

radio_group_css = r"./assets/radio_group.css"

app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP, radio_group_css], suppress_callback_exceptions=True, prevent_initial_callbacks=True)
server = app.server
