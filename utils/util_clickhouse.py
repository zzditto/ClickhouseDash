"""
@Author: LWZ
@Datetime: 2021/6/25 15:29
@File: util_clickhouse.py
@Description: 
"""
from clickhouse_driver.client import Client


class UtilClickHouse(object):

    @classmethod
    def func_client(cls, host, port, user, password, database, send_receive_timeout=5):
        """
        获取ch连接
        :param send_receive_timeout:
        :param database:
        :param password:
        :param user:
        :param port:
        :param host:
        :return:
        """
        return Client(host=host, port=port, user=user, password=password, database=database, send_receive_timeout=send_receive_timeout)
