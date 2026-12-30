"""Execute a case table and read back the same object."""
from http.client import HTTPConnection
import json


def execute(port, cases):
    rows = []
    for case in cases:
        connection = HTTPConnection('127.0.0.1', port, timeout=3)
        url = '/profile/' + case['sample']
        try:
            connection.request('PUT', url, json.dumps({'name': case['input']}),
                               {'Content-Type': 'application/json'})
            response = connection.getresponse()
            saved = json.load(response)['saved']
            connection.request('GET', url)
            detail = connection.getresponse()
            actual = json.load(detail)['name']
            ok = (response.status == case['status'] and saved == (case['status'] == 200)
                  and detail.status == 200 and actual == case['expected'])
            rows.append(dict(case, put=response.status, saved=saved, get=detail.status,
                             actual=actual, result='通过' if ok else '失败'))
        finally:
            connection.close()
    return rows
