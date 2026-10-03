# Local supply available shipping service query

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AliExpress Direct Logistic
- **docId**: 1577

## Overview

You can use this interface to find out what logistics providers are allowed to be used for shipment of an order

- **Last modified**: 2024-02-29 10:02:54
- **Views**: 12556
- **Auth type**: 1
- **Path**: `aliexpress.asf.local.supply.shipping.service.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `tradeOrderId` | Number | yes | trade order id |
| `tradeOrderItemIdList` | Number[] | yes | sub trade order id list |
| `sellerId` | Number | yes | sellerId |
| `locale` | String | no | language |
| `includeThirdPartyShippingService` | Boolean | no | include 3PL solution |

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
| `data.shipmentProviderDTOList` | Object[] | no | Solution List |
| `data.shipmentProviderDTOList.shipmentProviderName` | String | no | Shipping Service Name |
| `data.shipmentProviderDTOList.shipmentProviderCode` | String | no | Shipping Service Code |
| `data.shipmentProviderDTOList.deliveryMode` | String | no | Shipping Type |
| `data.shipmentProviderDTOList.carrierInfoDTOList` | Object[] | no | Carrier Info List |
| `data.shipmentProviderDTOList.carrierInfoDTOList.carrierName` | String | no | Carrier Name |
| `data.shipmentProviderDTOList.carrierInfoDTOList.carrierCode` | String | no | Carrier Code |
| `data.shipmentProviderDTOList.shippingTypes` | Object[] | no | Shipping Types |
| `data.shipmentProviderDTOList.shippingTypes.code` | String | no | Shipping Type Code |
| `data.shipmentProviderDTOList.shippingTypes.name` | String | no | Shipping Type Name |
| `data.unusableShipmentProviderList` | Object[] | no | Unusable Shipment Provider List |
| `data.unusableShipmentProviderList.shipmentProviderName` | String | no | Shipping Service Name |
| `data.unusableShipmentProviderList.shipmentProviderCode` | String | no | Shipping Service Code |
| `data.unusableShipmentProviderList.unusableReason` | String | no | Unusable Reason |
| `success` | Boolean | no | success |
| `errorCode` | String | no | error code |
| `errorMessage` | String | no | error message |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.asf.local.supply.shipping.service.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051600114' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'tradeOrderId=tradeOrderId' \\
-d 'tradeOrderItemIdList=tradeOrderItemIdList' \\
-d 'sellerId=sellerId' \\
-d 'locale=es_ES' \\
-d 'includeThirdPartyShippingService=includeThirdPartyShippingService' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.asf.local.supply.shipping.service.get')
request.add_api_param('tradeOrderId', 'tradeOrderId')
request.add_api_param('tradeOrderItemIdList', 'tradeOrderItemIdList')
request.add_api_param('sellerId', 'sellerId')
request.add_api_param('locale', 'es_ES')
request.add_api_param('includeThirdPartyShippingService', 'includeThirdPartyShippingService')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "data": {
 "unusableShipmentProviderList": [
 {
 "shipmentProviderName": "泛欧配送",
 "shipmentProviderCode": "AE_MX_XXX",
 "unusableReason": "Reason xxx"
 }
 ],
 "shipmentProviderDTOList": [
 {
 "shipmentProviderName": "泛欧配送",
 "shippingTypes": [
 {
 "code": "DOOR_PICKUP",
 "name": "上门揽收"
 }
 ],
 "deliveryMode": "DBS",
 "carrierInfoDTOList": [
 {
 "carrierName": "carrierName",
 "carrierCode": "carrierCode"
 }
 ],
 "shipmentProviderCode": "AE_MX_XXX"
 }
 ]
 },
 "success": "success",
 "errorMessage": "errorMessage",
 "errorCode": "errorCode",
 "request_id": "0ba2887315178178017221014"
}
```
