import json
import app_config
import requests


def get_token():
    url = app_config.settings.USERID_URL

    payload = json.dumps({
        "userName": app_config.settings.USERID_USERNAME,
        "password": app_config.settings.USERID_USERNAME
    })
    headers = {
        'Content-Type': 'application/json',
        'Cookie': 'JSESSIONID=941C6671CF686EA765DCC54BC9EE7CFE; JSESSIONID=CFB8C083E750D8E78DB1096D88924010'
    }

    response = requests.request("POST", url, headers=headers, data=payload)

    return response.text
