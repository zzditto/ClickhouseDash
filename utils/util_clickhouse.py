"""
@Author: LWZ
@Datetime: 2021/6/25 15:29
@File: util_clickhouse.py
@Description: 
"""
import clickhouse_connect


class ClickHouseClient:
    def __init__(self, client):
        self._client = client

    def execute(self, query):
        result = self._client.query(query)
        return result.result_rows

    def query(self, query):
        return self._client.query(query)

    def close(self):
        self._client.close()


class UtilClickHouse(object):

    @classmethod
    def func_client(cls, host, port, user, password, database, send_receive_timeout=5):
        client = clickhouse_connect.get_client(
            host=host,
            port=port,
            username=user,
            password=password,
            database=database,
            connect_timeout=send_receive_timeout,
            send_receive_timeout=send_receive_timeout
        )
        return ClickHouseClient(client)
