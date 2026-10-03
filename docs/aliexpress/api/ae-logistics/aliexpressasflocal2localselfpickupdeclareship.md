# Local self pick up declare ship

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Logistics
- **docId**: 1768

## Overview

This interface supports self-pickup order declaration shipping only for local stores

- **Last modified**: 2025-01-09 17:53:26
- **Views**: 2347
- **Auth type**: 1
- **Path**: `aliexpress.asf.local2local.self.pickup.declareship`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `tradeOrderId` | String | yes | tradeOrderId |
| `tradeOrderLineList` | String[] | yes | subTradeOrderList |
| `sellerId` | Number | yes | sellerId |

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
| `success` | Boolean | no | success |
| `errorCode` | String | no | errorCode |
| `errorMessage` | String | no | errorMessage |
| `data` | Object | no | data |
| `data.successList` | Object[] | no | successList |
| `data.successList.fulfillmentPackageId` | String | no | fulfillmentPackageId |
| `data.successList.tradeOrderId` | String | no | tradeOrderId |
| `data.successList.errorCode` | String | no | errorCode |
| `data.successList.errorMsg` | String | no | errorMsg |
| `data.failList` | Object[] | no | failList |
| `data.failList.fulfillmentPackageId` | String | no | fulfillmentPackageId |
| `data.failList.tradeOrderId` | String | no | tradeOrderId |
| `data.failList.errorCode` | String | no | errorCode |
| `data.failList.errorMsg` | String | no | errorMsg |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.asf.local2local.self.pickup.declareship' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051547796' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'tradeOrderId=tradeOrderId' \\
-d 'tradeOrderLineList=%5B%221109917450146008%22%5D' \\
-d 'sellerId=sellerId' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.asf.local2local.self.pickup.declareship')
request.add_api_param('tradeOrderId', 'tradeOrderId')
request.add_api_param('tradeOrderLineList', '[\\"1109917450146008\\"]')
request.add_api_param('sellerId', 'sellerId')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "data": {
 "successList": [
 {
 "fulfillmentPackageId": "fulfillmentPackageId",
 "tradeOrderId": "tradeOrderId",
 "errorCode": "errorCode",
 "errorMsg": "errorMsg"
 }
 ],
 "failList": [
 {
 "fulfillmentPackageId": "fulfillmentPackageId",
 "tradeOrderId": "tradeOrderId",
 "errorCode": "errorCode",
 "errorMsg": "errorMsg"
 }
 ]
 },
 "success": "success",
 "errorMessage": "errorMessage",
 "errorCode": "errorCode",
 "request_id": "0ba2887315178178017221014"
}
```
