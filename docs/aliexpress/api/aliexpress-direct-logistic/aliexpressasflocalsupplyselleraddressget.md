# Seller address query

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AliExpress Direct Logistic
- **docId**: 1970

## Overview

You can use this interface to query your shipping address and return address. Please use the shipping address ID as the address ID in the input parameter of the platform logistics packaging interface.

- **Last modified**: 2025-09-13 00:32:45
- **Views**: 1968
- **Auth type**: 1
- **Path**: `aliexpress.asf.local.supply.seller.address.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `addressType` | String | yes | Please fill in the address type as "pickup" or "refund", or use a comma to separate them if both are applicable. The address ID returned by this interface can be used as the address ID parameter in the platform logistics packed interface. However, please note that currently the "packed" interface only requires the address ID of the "pickup" type to be passed, and there is no need to pass the address ID of the "refund" type (i.e. there is no need to pass the return address). |
| `locale` | String | yes | locale |
| `channelSellerId` | String | no | channel seller Id |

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
| `result.data.pickupSellerAddressList` | Object[] | no | pickupSellerAddressList |
| `result.data.pickupSellerAddressList.addressId` | Number | no | Address ID, used for packaging and transmitting parameters |
| `result.data.pickupSellerAddressList.city` | String | no | City |
| `result.data.pickupSellerAddressList.country` | String | no | Country |
| `result.data.pickupSellerAddressList.province` | String | no | Province |
| `result.data.pickupSellerAddressList.defaultAddress` | Boolean | no | Is this the default address |
| `result.data.pickupSellerAddressList.memberType` | String | no | Member Type |
| `result.data.pickupSellerAddressList.name` | String | no | Contact Name |
| `result.data.pickupSellerAddressList.phone` | String | no | Phone |
| `result.data.pickupSellerAddressList.postCode` | String | no | Post Code |
| `result.data.pickupSellerAddressList.email` | String | no | Email |
| `result.data.pickupSellerAddressList.streetAddress` | String | no | Detail Address |
| `result.data.pickupSellerAddressList.street` | String | no | Street |
| `result.data.pickupSellerAddressList.localityIdentifier` | String | no | Street Number |
| `result.data.pickupSellerAddressList.area` | String | no | Area |
| `result.data.pickupSellerAddressList.serviceProviderType` | String | no | warehouse type |
| `result.data.pickupSellerAddressList.warehouseCode` | String | no | warehouse code |
| `result.data.refundSellerAddressList` | Object[] | no | Collection Address List |
| `result.data.refundSellerAddressList.addressId` | Number | no | Address ID, used for packaging and transmitting parameters |
| `result.data.refundSellerAddressList.city` | String | no | City |
| `result.data.refundSellerAddressList.country` | String | no | Country |
| `result.data.refundSellerAddressList.province` | String | no | Province |
| `result.data.refundSellerAddressList.defaultAddress` | Boolean | no | Is this the default address |
| `result.data.refundSellerAddressList.memberType` | String | no | Member Type |
| `result.data.refundSellerAddressList.name` | String | no | Contact Name |
| `result.data.refundSellerAddressList.phone` | String | no | Phone |
| `result.data.refundSellerAddressList.postCode` | String | no | Post Code |
| `result.data.refundSellerAddressList.email` | String | no | Email |
| `result.data.refundSellerAddressList.streetAddress` | String | no | Detail Address |
| `result.data.refundSellerAddressList.area` | String | no | Area |
| `result.data.refundSellerAddressList.street` | String | no | Street |
| `result.data.refundSellerAddressList.localityIdentifier` | String | no | Street Number |
| `result.data.refundSellerAddressList.serviceProviderType` | String | no | warehouse type |
| `result.data.refundSellerAddressList.warehouseCode` | String | no | warehouse code |
| `result.success` | Boolean | no | success |
| `result.errorMessage` | String | no | errorMessage |
| `result.errorCode` | String | no | errorCode |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.asf.local.supply.seller.address.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051602420' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'addressType=pickup' \\
-d 'locale=es_ES' \\
-d 'channelSellerId=1000001' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.asf.local.supply.seller.address.get')
request.add_api_param('addressType', 'pickup')
request.add_api_param('locale', 'es_ES')
request.add_api_param('channelSellerId', '1000001')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": {
 "pickupSellerAddressList": [
 {
 "area": "Area",
 "country": "Brazil",
 "city": "Osasco",
 "warehouseCode": "CNUS001",
 "addressId": "addressId",
 "localityIdentifier": "Test building no",
 "province": "Sao Paulo",
 "phone": "phone",
 "streetAddress": "streetAddress",
 "street": "Street",
 "name": " name",
 "postCode": "postCode",
 "memberType": "memberType",
 "email": "email",
 "defaultAddress": "defaultAddress",
 "serviceProviderType": "COOPERATIVE"
 }
 ],
 "refundSellerAddressList": [
 {
 "area": "Area",
 "country": "Brazil",
 "city": "Osasco",
 "warehouseCode": "CNUS001",
 "addressId": "addressId",
 "localityIdentifier": "Test building no",
 "province": "Sao Paulo",
 "phone": "phone",
 "streetAddress": "streetAddress",
 "street": "Street",
 "name": "name",
 "postCode": "postCode",
 "memberType": "memberType",
 "email": "email",
 "defaultAddress": "defaultAddress",
 "serviceProviderType": "COOPERATIVE"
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
