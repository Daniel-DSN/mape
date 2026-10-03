# Package available shipping service query

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Logistics
- **docId**: 1431

## Overview

Package available shipping service query

- **Last modified**: 2023-10-11 14:41:28
- **Views**: 5194
- **Auth type**: 1
- **Path**: `aliexpress.asf.package.shipping.service.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `locale` | String | yes | locale |
| `tradeOrderId` | Number | yes | tradeOrderId |
| `tradeOrderItemIdList` | Number[] | yes | tradeOrderItemIdList |
| `pageSize` | Number | no | pageSize |
| `pageNo` | Number | no | pageNo |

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
| `result.data.shipmentProviderList` | Object[] | no | shipmentProviderList |
| `result.data.shipmentProviderList.shipmentProviderName` | String | no | Shipping Service Name |
| `result.data.shipmentProviderList.shipmentProviderCode` | String | no | Shipping Service Code |
| `result.data.shipmentProviderList.deliveryMode` | String | no | Shipping Type |
| `result.data.shipmentProviderList.carrierInfoDTOList` | Object[] | no | carrier info list |
| `result.data.shipmentProviderList.carrierInfoDTOList.carrierName` | String | no | carrier name |
| `result.data.shipmentProviderList.carrierInfoDTOList.carrierCode` | String | no | carrier code |
| `result.data.shipmentProviderList.shippingTypes` | Object[] | no | Shipping Types |
| `result.data.shipmentProviderList.shippingTypes.code` | String | no | Code |
| `result.data.shipmentProviderList.shippingTypes.name` | String | no | Name |
| `result.data.unusableShipmentProviderList` | Object[] | no | Unusable Shipment Provider List |
| `result.data.unusableShipmentProviderList.shipmentProviderName` | String | no | Shipping Service Name |
| `result.data.unusableShipmentProviderList.shipmentProviderCode` | String | no | Shipping Service Code |
| `result.data.unusableShipmentProviderList.unusableReason` | String | no | Unusable Reason |
| `result.success` | Boolean | no | success |
| `result.errorMessage` | String | no | errorMessage |
| `result.errorCode` | String | no | errorCode |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.asf.package.shipping.service.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051538433' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'locale=es_ES' \\
-d 'tradeOrderId=tradeOrderId' \\
-d 'tradeOrderItemIdList=tradeOrderItemIdList' \\
-d 'pageSize=pageSize' \\
-d 'pageNo=pageNo' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.asf.package.shipping.service.get')
request.add_api_param('locale', 'es_ES')
request.add_api_param('tradeOrderId', 'tradeOrderId')
request.add_api_param('tradeOrderItemIdList', 'tradeOrderItemIdList')
request.add_api_param('pageSize', 'pageSize')
request.add_api_param('pageNo', 'pageNo')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": {
 "unusableShipmentProviderList": [
 {
 "shipmentProviderName": "泛欧派送",
 "shipmentProviderCode": "AE_MX_DBA",
 "unusableReason": "Reason is xxx"
 }
 ],
 "shipmentProviderList": [
 {
 "shipmentProviderName": "泛欧派送",
 "shippingTypes": [
 {
 "code": "DOOR_PICKUP",
 "name": "上门揽"
 }
 ],
 "deliveryMode": "DBS",
 "carrierInfoDTOList": [
 {
 "carrierName": "carrierName",
 "carrierCode": "carrierCode"
 }
 ],
 "shipmentProviderCode": "AE_MX_DBA"
 }
 ]
 },
 "success": "success",
 "errorMessage": "errorMessage",
 "errorCode": "errorCode"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
