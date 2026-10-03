# generateSecurityToken

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: System Tool
- **docId**: 1265

## Overview

generate access_token safely for call api

- **Last modified**: 2023-04-17 10:29:03
- **Views**: 411953
- **Auth type**: 0
- **Path**: `/auth/token/security/create`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `code` | String | yes | oauth code, get from app callback URL |
| `uuid` | String | no | uuid |

## Common (system) parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `app_key` | String | yes | Unique app ID issued by AE Open Platform console when you apply for an app category |
| `timestamp` | String | yes | The time stamp of the request e.g. 2022-04-28 10:46:37 (TOP Protocol) or 1651113997000 (GOP Protocol), with less than 7200s difference from UTC time |
| `access_token` | String | no | API interface call credentials |
| `sign_method` | String | yes | The HMAC hash algorithm you are using to calculate your signature |
| `sign` | String | yes | Part of the authentication process that is used for identifying and verifying who is sending a request (click [here](https://developers.aliexpress.com/doc.htm?docId=107468&docType=1) for details) |

## Response parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `expires_in` | Number | yes | The expiring time of the access token, in seconds |
| `account_id` | String | yes | Account ID，Allow null. if(account_platform=seller_center) account_id=null |
| `user_id` | String | yes | user id |
| `seller_id` | String | no | seller id |
| `access_token` | String | yes | Access token |
| `refresh_token` | String | yes | Refresh token, used to refresh the token when “refresh_expires_in”>0. |
| `refresh_expires_in` | Number | yes | The expiring time of th refresh token |
| `expire_time` | Number | no | expire time |
| `refresh_token_valid_time` | Number | no | refresh token valid time |
| `sp` | String | no | sp |
| `locale` | String | no | locale |

## Request example (cURL)

```bash
curl -X POST url + '/auth/token/security/create' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051533536' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'code=0_2DL4DV3jcU1UOT7WGI1A4rY91' \\
-d 'uuid=uuid' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('/auth/token/security/create')
request.add_api_param('code', '0_2DL4DV3jcU1UOT7WGI1A4rY91')
request.add_api_param('uuid', 'uuid')
response = client.execute(request)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "refresh_token_valid_time": "1437129035362",
 "code": "0",
 "expire_time": "1437129035362",
 "locale": "zh_CN",
 "access_token": "50000601c30atpedfgu3LVvik87Ixlsvle3mSoB7701ceb156fPunYZ43GBg",
 "refresh_token": "500016000300bwa2WteaQyfwBMnPxurcA0mXGhQdTt18356663CfcDTYpWoi",
 "account_id": "7063844",
 "user_id": "1001",
 "refresh_expires_in": "60",
 "expires_in": "10",
 "sp": "ae",
 "request_id": "0ba2887315178178017221014",
 "seller_id": "1001"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `isv.402` | Creation failed | Parameter error, please check the parameters |
