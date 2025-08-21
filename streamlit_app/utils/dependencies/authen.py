import time

import requests

from app import vnd_log, dconfig
from fastapi import Header, HTTPException


async def auth_secret_key(x_auth_token: str = Header()):
    if x_auth_token is None or x_auth_token != dconfig.config_object.SECRET_AUTHEN_KEY:
        raise HTTPException(status_code=403, detail="Access Denied")


# async def auth_vnd_jwt_token(x_auth_token: str = Header()):
#     try:
#         if x_auth_token is not None and len(x_auth_token) > 0:
#             res = requests.post(
#                 f"{dconfig.config_object.VND_ID_INTERNAL_DOMAIN}authentication/auth-by-session",
#
#                 headers={"token-id": x_auth_token},
#                 timeout=15, verify=True)
#             vnd_log.dlog_i(f"verify_vnd_jwt_token jauthson_response:{res.status_code} {res.text}")
#             if res.status_code == 200:
#                 return
#     except Exception as exc:
#         vnd_log.dlog_e(exc)
#     raise HTTPException(status_code=403, detail="Access Denied")


def health_check_auth_api():
    try:
        start_time = time.time()
        res = requests.head(
            f"{dconfig.config_object.VND_ID_INTERNAL_DOMAIN}actuator/health",
            timeout=15, verify=True)
        vnd_log.dlog_i(f"health_check_auth_api json_response:{res.status_code} {res.text}")
        ping_time = time.time() - start_time
        return {'service': dconfig.config_object.VND_ID_INTERNAL_DOMAIN, 'time': f'{ping_time}s',
                'status_code': res.status_code}
    except Exception as exc:
        vnd_log.dlog_e(exc)
    return False
