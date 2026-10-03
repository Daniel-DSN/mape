# refreshToken

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: System Tool
- **docId**: 834

## Overview

refresh access_token, the endpoint is https://api-sg.aliexpress.com/rest

- **Last modified**: 2022-04-22 16:07:04
- **Views**: 37536
- **Auth type**: 0
- **Path**: `/auth/token/refresh`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `refresh_token` | String | yes | refresh_token |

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
| `expires_in` | Number | yes | The expiring time of the access token, in seconds,Relative Time |
| `account_id` | String | yes | Account Allow null. if(account_platform=seller_center) account_id=null |
| `seller_id` | String | no | seller id |
| `user_id` | String | no | user id |
| `user_nick` | String | no | user nick |
| `havana_id` | String | no | havana id |
| `account_platform` | String | yes | Account platform |
| `access_token` | String | yes | Access token |
| `account` | String | yes | User account(login user) |
| `refresh_token` | String | yes | Refresh token, used to refresh the token when ârefresh_expires_inâ>0. |
| `refresh_expires_in` | Number | yes | The expiring time of the refresh token,Relative Time |
| `expire_time` | Number | no | Expired time of access token, absolute time |
| `refresh_token_valid_time` | Number | no | Expired time of refresh token,absolute time |
| `sp` | String | no | authorization platform |
| `locale` | String | no | language |

## Request example (cURL)

```bash
curl -X POST url + '/auth/token/refresh' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051533562' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'refresh_token=50001600212wcwiOabwyjtEH11acc19aBOvQr9ZYkYDlr987D8BB88LIB8bj' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('/auth/token/refresh')
request.add_api_param('refresh_token', '50001600212wcwiOabwyjtEH11acc19aBOvQr9ZYkYDlr987D8BB88LIB8bj')
response = client.execute(request)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "refresh_token_valid_time": "1500",
 "havana_id": "10000",
 "code": "0",
 "expire_time": "1500",
 "locale": "zh_CN",
 "user_nick": "cn1001",
 "access_token": "50000601c30atpedfgu3LVvik87Ixlsvle3mSoB7701ceb156fPunYZ43GBg",
 "refresh_token": "500016000300bwa2WteaQyfwBMnPxurcA0mXGhQdTt18356663CfcDTYpWoi",
 "account_id": "7063844",
 "user_id": "10101",
 "account_platform": "seller_center",
 "refresh_expires_in": "60",
 "expires_in": "10",
 "sp": "global",
 "request_id": "0ba2887315178178017221014",
 "seller_id": "1001",
 "account": "xxx@126.com"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `IllegalRefreshToken` | Illegal Refresh Token | The specified refresh token is invalid or expired, please check and try again |
| `AUTH_TYPE_UNSUPPORTED` | Authorization type not supported | The authorization type is not supported. Please check the authorization type. |
| `IllegalAccessToken` | Illegal Access Token | The access token is invalid, please check and try again |
