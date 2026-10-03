# 查询履约包裹详情

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Logistics
- **docId**: 1996

## Overview

You can use this interface to ship packages that have already been packed for platform logistics orders. After this operation, logistics will come to collect the packages. Please note that this interface should not be used for DBS packages.

- **Last modified**: 2025-12-08 14:24:30
- **Views**: 1900
- **Auth type**: 1
- **Path**: `aliexpress.asf.fulfillment.package.query`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `tradeOrderId` | String | no | Trade Order Id |
| `locale` | String | no | language |
| `packageId` | String | no | Package Id |
| `createStartTime` | String | no | Timestamp (13 digits) |
| `createEndTime` | String | no | Timestamp (13 digits) |
| `current` | String | no | Pages |
| `pageSize` | String | no | Page size（Maximum 50 items per query） |
| `channelSellerId` | String | no | channel Seller Id |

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
| `result` | Object | no | result |
| `result.data` | Object | no | data |
| `result.data.dataSource` | Object[] | no | PackageList |
| `result.data.dataSource.tradeOrderId` | String | no | Trade Order Id |
| `result.data.dataSource.trackingNumber` | String | no | Mail No |
| `result.data.dataSource.packageId` | String | no | Package id |
| `result.data.dataSource.createTime` | String | no | Package creation time |
| `result.data.dataSource.waybillAssignFailedReason` | String | no | Reason for failed assignment of shipping order number |
| `result.data.dataSource.shippingProviderName` | String | no | Ship Line Name |
| `result.data.dataSource.shippingProviderCode` | String | no | Ship Line Code |
| `result.data.dataSource.deliveryServiceProvider` | String | no | Delivery service provider |
| `result.data.dataSource.pickupServiceProvider` | String | no | Pickup service provider |
| `result.data.dataSource.status` | String | no | Package status |
| `result.data.dataSource.subStatus` | String | no | Sub Status |
| `result.data.dataSource.extendFields` | String | no | Extend Fields |
| `result.data.pageInfo` | Object | no | Page detail |
| `result.data.pageInfo.current` | String | no | 页码 |
| `result.data.pageInfo.pageSize` | String | no | Number of items per page |
| `result.data.pageInfo.total` | String | no | Total Num |
| `result.success` | Boolean | no |  success |
| `result.errorMessage` | String | no | errorMessage |
| `result.errorCode` | String | no | errorCode |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.asf.fulfillment.package.query' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051547037' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'tradeOrderId=tradeOrderId' \\
-d 'locale=es_ES' \\
-d 'packageId=packageId' \\
-d 'createStartTime=1756349803958' \\
-d 'createEndTime=1756349803958' \\
-d 'current=1' \\
-d 'pageSize=20' \\
-d 'channelSellerId=200042360' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.asf.fulfillment.package.query')
request.add_api_param('tradeOrderId', 'tradeOrderId')
request.add_api_param('locale', 'es_ES')
request.add_api_param('packageId', 'packageId')
request.add_api_param('createStartTime', '1756349803958')
request.add_api_param('createEndTime', '1756349803958')
request.add_api_param('current', '1')
request.add_api_param('pageSize', '20')
request.add_api_param('channelSellerId', '200042360')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": {
 "pageInfo": {
 "current": "1",
 "total": "1",
 "pageSize": "1"
 },
 "dataSource": [
 {
 "shippingProviderCode": "AE_XXX",
 "pickupServiceProvider": "INPOST",
 "createTime": "1756349803958",
 "waybillAssignFailedReason": "The failed reason is xxx",
 "tradeOrderId": "tradeOrderId",
 "packageId": "FP123123123",
 "deliveryServiceProvider": "INPOST",
 "extendFields": "扩展字段",
 "shippingProviderName": "AE_XXX",
 "trackingNumber": "trackingNumber",
 "subStatus": "待分配运单号",
 "status": "待安排发货"
 }
 ]
 },
 "success": " true",
 "errorMessage": "errorMessage",
 "errorCode": "errorCode"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
