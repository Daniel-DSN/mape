# Does it support wig size upgrade

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1926

## Overview

Does it support wig size upgrade grayscale query interface

- **Last modified**: 2025-06-02 15:09:06
- **Views**: 1234
- **Auth type**: 1
- **Path**: `aliexpress.offer.redefining.supportwigupgrade`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | no | channel seller id |
| `category_id` | Number | yes | leaf category id |

## Common (system) parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `app_key` | String | yes | Unique app ID issued by AE Open Platform console when you apply for an app category |
| `timestamp` | String | yes | The time stamp of the request e.g. 2022-04-28 10:46:37 (TOP Protocol) or 1651113997000 (GOP Protocol), with less than 7200s difference from UTC time |
| `access_token` | String | yes | API interface call credentials |
| `sign_method` | String | yes | The HMAC hash algorithm you are using to calculate your signature |
| `sign` | String | yes | Part of the authentication process that is used for identifying and verifying who is sending a request (click [here](https://developers.aliexpress.com/doc.htm?docId=107468&docType=1) for details) |

## Response parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `success` | Boolean | no | response success |
| `support_net_weight` | Boolean | no | does it support net weight |
| `length_prop_list` | String | no | list of straightening length attributes |
| `error_message` | String | no | error message |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.offer.redefining.supportwigupgrade' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051555151' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=2671514005' \\
-d 'category_id=211105' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.offer.redefining.supportwigupgrade')
request.add_api_param('channel_seller_id', '2671514005')
request.add_api_param('category_id', '211105')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "error_message": "categoryId cannot be empty",
 "code": "0",
 "success": "true",
 "support_net_weight": "true",
 "length_prop_list": "[200000703]",
 "request_id": "0ba2887315178178017221014"
}
```
