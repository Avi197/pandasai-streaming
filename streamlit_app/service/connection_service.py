import json

import requests


def get_token():
    url = "https://id-uat.vndirect.com.vn/authentication/login/jwt"

    payload = json.dumps({
        "userName": "coco421",
        "password": "12345678"
    })
    headers = {
        'Content-Type': 'application/json',
        'Cookie': 'JSESSIONID=941C6671CF686EA765DCC54BC9EE7CFE; JSESSIONID=CFB8C083E750D8E78DB1096D88924010'
    }

    response = requests.request("POST", url, headers=headers, data=payload)

    return response.text
