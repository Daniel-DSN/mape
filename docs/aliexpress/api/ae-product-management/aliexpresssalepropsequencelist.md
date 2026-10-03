# get sale prop sequence

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Product Management
- **docId**: 1835

## Overview

get sale prop sequence

- **Last modified**: 2025-05-14 05:17:23
- **Views**: 2795
- **Auth type**: 1
- **Path**: `aliexpress.sale.prop.sequence.list`
- **Method**: `get`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `aeopProductSalePropSortRequestDTO` | Object | yes |  |
| `aeopProductSalePropSortRequestDTO.sellerId` | String | yes |  |
| `aeopProductSalePropSortRequestDTO.productId` | String | yes |  |
| `aeopProductSalePropSortRequestDTO.lang` | String | no |  |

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
| `result.defaultObj` | Object[] | no | property sequence list |
| `result.defaultObj.propertyId` | Number | no | propertyId |
| `result.defaultObj.propertyName` | String | no | property name |
| `result.defaultObj.values` | Object[] | no | value id sequence |
| `result.defaultObj.values.value` | Number | no | vid |
| `result.defaultObj.values.text` | String | no | value text |

## Request example (cURL)

```bash
curl -X GET url + 'aliexpress.sale.prop.sequence.list?timestamp=1791051558646&app_key=12345678&sign_method=sha256&sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC&access_token=37c66819338b4562e17675b8c5c4dbd0&aeopProductSalePropSortRequestDTO=%7B%22sellerId%22%3A%22200042360%22%2C%22productId%22%3A%221005008683016115%22%2C%22lang%22%3A%22zh%22%7D'
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.sale.prop.sequence.list','GET')
request.add_api_param('aeopProductSalePropSortRequestDTO', '{\\"sellerId\\":\\"200042360\\",\\"productId\\":\\"1005008683016115\\",\\"lang\\":\\"zh\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "defaultObj": [
 {
 "propertyName": "颜色",
 "values": [
 {
 "text": "棕色",
 "value": "333"
 }
 ],
 "propertyId": "14"
 }
 ]
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
