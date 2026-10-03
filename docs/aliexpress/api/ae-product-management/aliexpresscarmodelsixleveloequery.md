# OE query car model

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 8689

## Overview

Use the OE number to find the compatible vehicle model for the part.

- **Last modified**: 2026-08-06 11:25:25
- **Views**: 981
- **Auth type**: 1
- **Path**: `aliexpress.carmodel.sixlevel.oe.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `param` | Object | yes | param |
| `param.channelSellerId` | Number | yes | channelSellerId |
| `param.version` | String | yes | version |
| `param.vehicleType` | String | yes | vehicleType |
| `param.oeIds` | String[] | yes | OE id list |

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
| `result` | Object | no | response |
| `result.model` | Object | no | OE query response |
| `result.model.carList` | Object[] | no | alternative car list |
| `result.model.carList.afId` | String | no | car id |
| `result.model.carList.make` | String | no | make |
| `result.model.carList.model` | String | no | model |
| `result.model.carList.year` | String | no | year |
| `result.model.carList.type` | String | no | type |
| `result.model.carList.platform` | String | no | platform |
| `result.model.carList.engine` | String | no | engine |
| `result.model.carList.trim` | String | no | trim |
| `result.model.carList.ccm` | String | no | ccm |
| `result.model.carList.submodel` | String | no | submodel |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.carmodel.sixlevel.oe.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051551869' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'param=%7B%22channelSellerId%22%3A%221%22%2C%22oeIds%22%3A%5B%22%5B%5C%22123%5C%22%5D%22%2C%22%5B%5C%22123%5C%22%5D%22%5D%2C%22version%22%3A%22EU%22%2C%22vehicleType%22%3A%22car%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.carmodel.sixlevel.oe.query')
request.add_api_param('param', '{\\"channelSellerId\\":\\"1\\",\\"oeIds\\":[\\"[\\\\\\"123\\\\\\"]\\",\\"[\\\\\\"123\\\\\\"]\\"],\\"version\\":\\"EU\\",\\"vehicleType\\":\\"car\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "model": {
 "carList": [
 {
 "trim": "trim",
 "year": "year",
 "engine": "engine",
 "submodel": "submodel",
 "model": "model",
 "type": "type",
 "ccm": "ccm",
 "afId": "td123",
 "make": "make",
 "platform": "platform"
 }
 ]
 }
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
