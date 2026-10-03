# get featuredpromo info

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Affiliate
- **docId**: 701

## Overview

get featuredpromo info

- **Last modified**: 2022-04-07 16:14:14
- **Views**: 13285
- **Auth type**: 0
- **Path**: `aliexpress.affiliate.featuredpromo.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `app_signature` | String | no | API signature |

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
| `resp_result` | Object | no | Respond results |
| `resp_result.resp_code` | Number | no | Status code of Response results |
| `resp_result.resp_msg` | String | no | Status description of response result |
| `resp_result.result` | Object | no | Details of response results |
| `resp_result.result.current_record_count` | Number | no | Current record count of return |
| `resp_result.result.promos` | Object[] | no | Returned list of featured promotion |
| `resp_result.result.promos.promo_desc` | String | no | Product number of featured promotion |
| `resp_result.result.promos.promo_name` | String | no | The description of featured promotion |
| `resp_result.result.promos.product_num` | Number | no | The name of featured promotion |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.affiliate.featuredpromo.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051533561' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'app_signature=your_signature' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.affiliate.featuredpromo.get')
request.add_api_param('app_signature', 'your_signature')
response = client.execute(request)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "resp_result": {
 "result": {
 "current_record_count": "50",
 "promos": [
 {
 "promo_name": "single days big sale",
 "promo_desc": "single days big sale",
 "product_num": "100"
 }
 ]
 },
 "resp_code": "200",
 "resp_msg": "success"
 },
 "request_id": "0ba2887315178178017221014"
}
```
