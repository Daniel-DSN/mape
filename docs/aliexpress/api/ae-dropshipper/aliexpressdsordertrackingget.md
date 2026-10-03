# Ds Order Tracking

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Dropshipper
- **docId**: 1647

## Overview

Get DropShip Order Tracking info

- **Last modified**: 2024-07-09 18:01:56
- **Views**: 9800
- **Auth type**: 1
- **Path**: `aliexpress.ds.order.tracking.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `ae_order_id` | String | yes | Order ID which you get from order.create |
| `language` | String | yes | language |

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
| `result` | Object | yes | result |
| `result.ret` | Boolean | yes | true for success |
| `result.code` | String | yes | error code |
| `result.data` | Object | yes | tracking list dto |
| `result.data.tracking_detail_line_list` | Object[] | yes | tracking list |
| `result.data.tracking_detail_line_list.mail_no` | String | yes | mail number |
| `result.data.tracking_detail_line_list.detail_node_list` | Object[] | yes | tracking node |
| `result.data.tracking_detail_line_list.detail_node_list.tracking_name` | String | yes | tracking node description |
| `result.data.tracking_detail_line_list.detail_node_list.time_stamp` | Number | yes | timestamp |
| `result.data.tracking_detail_line_list.detail_node_list.tracking_detail_desc` | String | yes | tracking node description |
| `result.data.tracking_detail_line_list.carrier_name` | String | yes | carrier name |
| `result.data.tracking_detail_line_list.eta_time_stamps` | Number | yes | timestamp |
| `result.data.tracking_detail_line_list.package_item_list` | Object[] | yes | package item |
| `result.data.tracking_detail_line_list.package_item_list.item_id` | Number | yes | item id |
| `result.data.tracking_detail_line_list.package_item_list.quantity` | Number | yes | count |
| `result.data.tracking_detail_line_list.package_item_list.item_title` | String | yes | item title |
| `result.data.tracking_detail_line_list.package_item_list.sku_desc` | String | yes | sku desc |
| `result.data.tracking_detail_line_list.package_item_list.sku_id` | Number | no | sku id |
| `result.data.tracking_detail_line_list.cp_name` | String | no | carrier partner name |
| `result.data.tracking_detail_line_list.cp_website_url` | String | no | carrier partner website url |
| `result.msg` | String | yes | error message |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.ds.order.tracking.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051579434' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'ae_order_id=12345' \\
-d 'language=en_US' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.ds.order.tracking.get')
request.add_api_param('ae_order_id', '12345')
request.add_api_param('language', 'en_US')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "ret": "true",
 "msg": "error message",
 "code": "error code",
 "data": {
 "tracking_detail_line_list": [
 {
 "detail_node_list": [
 {
 "time_stamp": "1720181940000",
 "tracking_detail_desc": "Package delivered",
 "tracking_name": "Delivery update"
 }
 ],
 "cp_name": "YunExpress",
 "cp_website_url": "https://www.yunexpress.com/",
 "package_item_list": [
 {
 "sku_desc": "Color:Large",
 "quantity": "1",
 "item_id": "1005005511268056",
 "sku_id": "12000033361133017",
 "item_title": "car sunshade car sunshade retractable sunscreen heat insulation front windshield parasol"
 }
 ],
 "carrier_name": "AliExpress Selection Standard",
 "mail_no": "62727952231",
 "eta_time_stamps": "1720514236934"
 }
 ]
 }
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `UnsupportedParamMapping` | UnsupportedParamMapping | Parameter error, please check the parameters |
| `TRACKING DATA NOT FOUND` | TRACKING DATA NOT FOUND | The logistics number is wrong, please check the logistics number |
