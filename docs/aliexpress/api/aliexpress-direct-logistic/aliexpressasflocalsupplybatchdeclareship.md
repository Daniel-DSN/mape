# Local supply batch declareship

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AliExpress Direct Logistic
- **docId**: 1575

## Overview

You can use this interface to batch statement delivery orders, the interface does not support child single split multiple packages, such as the need to break up, please use: aliexpress.asf.local.supply.sub.declareship

- **Last modified**: 2024-02-29 09:58:55
- **Views**: 10197
- **Auth type**: 1
- **Path**: `aliexpress.asf.local.supply.batch.declareship`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `declareShipOpenRequestList` | Object[] | yes | declare order List |
| `declareShipOpenRequestList.tradeOrderId` | Number | yes | order id |
| `declareShipOpenRequestList.tradeOrderItemIdList` | Number[] | yes | sub trade order id |
| `declareShipOpenRequestList.trackingNumber` | String | yes | tracking number |
| `declareShipOpenRequestList.shippingServiceCode` | String | yes | shipping service code |
| `declareShipOpenRequestList.carrierCode` | String | no | carrier code |
| `sellerId` | Number | yes | seller id |
| `locale` | String | no | language |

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
| `data` | Object | no | data |
| `data.successPackageInfoList` | Object[] | no | package list |
| `data.successPackageInfoList.fulfillmentPackageId` | String | no | package id |
| `data.successPackageInfoList.tradeOrderId` | String | no | order id |
| `data.successPackageInfoList.tradeOrderLineId` | String | no | sub order id |
| `data.successPackageInfoList.trackingNumber` | String | no | tracking number |
| `data.successPackageInfoList.shippingServiceCode` | String | no | shipping service code |
| `data.successPackageInfoList.errorCode` | String | no | error code |
| `data.successPackageInfoList.errorMsg` | String | no | error message |
| `data.failPackageInfoList` | Object[] | no | fail pacakge |
| `data.failPackageInfoList.fulfillmentPackageId` | String | no | package id |
| `data.failPackageInfoList.tradeOrderId` | String | no | order id |
| `data.failPackageInfoList.tradeOrderLineId` | String | no | sub order id |
| `data.failPackageInfoList.trackingNumber` | String | no | tracking number |
| `data.failPackageInfoList.shippingServiceCode` | String | no | shipping service code |
| `data.failPackageInfoList.errorCode` | String | no | error code |
| `data.failPackageInfoList.errorMsg` | String | no | error message |
| `success` | Boolean | no | success boolean |
| `errorCode` | String | no | errorCode |
| `errorMessage` | String | no | error message |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.asf.local.supply.batch.declareship' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051600248' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'declareShipOpenRequestList=%5B%7B%22tradeOrderId%22%3A%22tradeOrderId%22%2C%22tradeOrderItemIdList%22%3A%5B%22tradeOrderItemIdList%22%2C%22tradeOrderItemIdList%22%5D%2C%22carrierCode%22%3A%22carrierCode%22%2C%22shippingServiceCode%22%3A%22shippingServiceCode%22%2C%22trackingNumber%22%3A%22trackingNumber%22%7D%5D' \\
-d 'sellerId=sellerId' \\
-d 'locale=es_ES' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.asf.local.supply.batch.declareship')
request.add_api_param('declareShipOpenRequestList', '[{\\"tradeOrderId\\":\\"tradeOrderId\\",\\"tradeOrderItemIdList\\":[\\"tradeOrderItemIdList\\",\\"tradeOrderItemIdList\\"],\\"carrierCode\\":\\"carrierCode\\",\\"shippingServiceCode\\":\\"shippingServiceCode\\",\\"trackingNumber\\":\\"trackingNumber\\"}]')
request.add_api_param('sellerId', 'sellerId')
request.add_api_param('locale', 'es_ES')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "data": {
 "successPackageInfoList": [
 {
 "fulfillmentPackageId": "fulfillmentPackageId",
 "tradeOrderId": "tradeOrderId",
 "errorCode": "errorCode",
 "shippingServiceCode": "shippingServiceCode",
 "trackingNumber": "trackingNumber",
 "tradeOrderLineId": "tradeOrderLineId",
 "errorMsg": "errorMsg"
 }
 ],
 "failPackageInfoList": [
 {
 "fulfillmentPackageId": "fulfillmentPackageId",
 "tradeOrderId": "tradeOrderId",
 "errorCode": "errorCode",
 "shippingServiceCode": "shippingServiceCode",
 "trackingNumber": "trackingNumber",
 "tradeOrderLineId": "tradeOrderLineId",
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
