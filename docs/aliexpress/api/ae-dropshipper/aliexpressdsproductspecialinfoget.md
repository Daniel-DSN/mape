# get products' special info like certification

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Dropshipper
- **docId**: 1458

## Overview

get products' special info like certification

- **Last modified**: 2023-11-22 07:06:25
- **Views**: 9196
- **Auth type**: 0
- **Path**: `aliexpress.ds.product.specialinfo.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `itemId` | Number | yes | product id |
| `countryCodes` | String[] | yes | country code |
| `appKey` | String | yes | your appkey |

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
| `result` | Object | yes | result |
| `result.ret` | Boolean | yes | bool to tag if it is success |
| `result.code` | String | yes | error code  |
| `result.data` | Object | yes | data_demo |
| `result.data.product_id` | String | yes | productId |
| `result.data.item_qualification_list` | Object[] | yes | item certification list |
| `result.data.item_qualification_list.value_type` | String | yes | certification type |
| `result.data.item_qualification_list.name` | String | yes | certification name |
| `result.data.item_qualification_list.value` | String | yes | certification url |
| `result.data.item_qualification_list.key` | String | yes | certification key |
| `result.err_message` | String | yes | error message |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.ds.product.specialinfo.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051580712' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'itemId=317776878' \\
-d 'countryCodes=US' \\
-d 'appKey=your+app+code' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.ds.product.specialinfo.get')
request.add_api_param('itemId', '317776878')
request.add_api_param('countryCodes', 'US')
request.add_api_param('appKey', 'your app code')
response = client.execute(request)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "ret": "true",
 "code": "null",
 "data": {
 "item_qualification_list": [
 {
 "value_type": "EU_CE",
 "name": "null",
 "value": "https://example.pdf",
 "key": "item_EU_CE_certificate"
 }
 ],
 "product_id": "317776878"
 },
 "err_message": "\\"\\""
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
