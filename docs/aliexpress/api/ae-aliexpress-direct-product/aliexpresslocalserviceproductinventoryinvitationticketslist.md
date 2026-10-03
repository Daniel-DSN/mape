# Query overseas custody inventory invitation list

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Aliexpress-Direct-Product
- **docId**: 7036

## Overview

Query overseas custody inventory invitation list

- **Last modified**: 2026-06-13 17:22:25
- **Views**: 1094
- **Auth type**: 1
- **Path**: `aliexpress.local.service.product.inventory.invitation.tickets.list`
- **Method**: `post`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `send_start_time` | Number | yes | send ticket start time |
| `page_size` | Number | yes | page size |
| `language` | String | no | language |
| `channel_seller_id` | Number | yes | channel.seller id |
| `invitation_type` | String | no | Invitation Type (Daily: DAILY; Bidding: LOCAL_LINK) |
| `page_no` | Number | yes | page no |
| `ticket_status` | Number | no | Invitation status (Pending acceptance: 2, Accepted: 3, Rejected: 4, Task timeout: 10) |
| `item_id_list` | Number[] | no | item id list |
| `sku_id_list` | String[] | no | sku id list |
| `send_end_time` | Number | yes | send ticket end time |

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
| `result.result` | Object[] | yes | result data  |
| `result.result.accept_end_time` | Number | yes | accept end time |
| `result.result.real_inventory` | Number | yes | real inventory |
| `result.result.accept_count` | Number | yes | accept count |
| `result.result.cal_arrival_inventory` | Number | yes | calculate arrival inventory |
| `result.result.seller_id` | Number | yes | channel seller id |
| `result.result.seller_operate_time` | Number | yes | seller operate time |
| `result.result.region_approved_supply_price_list` | Object[] | yes | region approved supply price lsit |
| `result.result.region_approved_supply_price_list.supply_price` | String | yes | supply price |
| `result.result.region_approved_supply_price_list.country_code` | String | yes | country code  |
| `result.result.sale_stop_audit_reject_reason` | String | yes | sale stop audit reject reason |
| `result.result.sku_id` | String | yes | sku id |
| `result.result.ship_from` | String | yes | ship from |
| `result.result.suggest_inventory` | Number | yes | suggest inventory |
| `result.result.sc_item_id` | Number | yes | sc item id |
| `result.result.approved_supply_price_interval` | String | yes | approved supply price interval |
| `result.result.send_time` | Number | yes | send time |
| `result.result.arrival_plan_list` | Object[] | yes | arrival plan list |
| `result.result.arrival_plan_list.arrival_time` | Number | yes | arrival time |
| `result.result.arrival_plan_list.plan_id` | Number | yes | plan id |
| `result.result.arrival_plan_list.plan_inventory` | Number | yes | plan inventory |
| `result.result.arrival_plan_list.status` | Number | yes | status |
| `result.result.arrival_end_time` | Number | yes | arrival end time |
| `result.result.item_id` | Number | yes | item id  |
| `result.result.local_link_activity_list` | Object[] | yes | local link activity list |
| `result.result.local_link_activity_list.activity_id` | String | no | activity id |
| `result.result.local_link_activity_list.sale_period_start_time` | Number | no | sale period start time |
| `result.result.local_link_activity_list.sale_period_end_time` | Number | no | sale period end time |
| `result.result.invitation_type` | String | yes | invitation type |
| `result.result.sale_stop_audit_status` | String | yes | sale stop audit status |
| `result.result.cal_inventory` | Number | yes | calculate inventory |
| `result.result.ticket_status` | Number | yes | ticket status |
| `result.result.warehouse_type` | String | yes | warehouse type |
| `result.result.currency_code` | String | yes | currency code |
| `result.result.seller_reject_reason` | String | yes | seller reject reason |
| `result.result.sku_code` | String | yes | sku code |
| `result.result.ticket_id` | Number | yes | ticket id |
| `result.result.task_id` | Number | yes | task id |
| `result.page_no` | Boolean | yes | page no |
| `result.success` | String | yes | success |
| `result.error_message` | String | yes | error message |
| `result.page_size` | Number | yes | page size |
| `result.error_code` | String | yes | error code |
| `result.total_count` | Number | yes | total count |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.local.service.product.inventory.invitation.tickets.list' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051566545' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'send_start_time=1777564800000' \\
-d 'page_size=10' \\
-d 'language=en_US' \\
-d 'channel_seller_id=2678881002' \\
-d 'invitation_type=DAILY' \\
-d 'page_no=1' \\
-d 'ticket_status=2' \\
-d 'item_id_list=%5B111%2C1212%5D' \\
-d 'sku_id_list=%5B111%2C1212%5D' \\
-d 'send_end_time=1787564800000' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.local.service.product.inventory.invitation.tickets.list')
request.add_api_param('send_start_time', '1777564800000')
request.add_api_param('page_size', '10')
request.add_api_param('language', 'en_US')
request.add_api_param('channel_seller_id', '2678881002')
request.add_api_param('invitation_type', 'DAILY')
request.add_api_param('page_no', '1')
request.add_api_param('ticket_status', '2')
request.add_api_param('item_id_list', '[111,1212]')
request.add_api_param('sku_id_list', '[111,1212]')
request.add_api_param('send_end_time', '1787564800000')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "result": [
 {
 "warehouse_type": "MERCHANT_WAREHOUSE",
 "sale_stop_audit_status": "AUDIT_PASSED",
 "task_id": "4688",
 "suggest_inventory": "555",
 "region_approved_supply_price_list": [
 {
 "country_code": "GLO",
 "supply_price": "2.00"
 }
 ],
 "currency_code": "CNY",
 "arrival_plan_list": [
 {
 "plan_inventory": "12",
 "arrival_time": "1781068393000",
 "plan_id": "1",
 "status": "0"
 }
 ],
 "cal_arrival_inventory": "44",
 "accept_count": "1",
 "seller_id": "2678881002",
 "seller_operate_time": "1780905957053",
 "ticket_status": "4",
 "ship_from": "ES",
 "seller_reject_reason": "pc.export.invitation_reject_reason8",
 "item_id": "1005012238989123",
 "local_link_activity_list": [
 {
 "sale_period_start_time": "1781068393000",
 "sale_period_end_time": "1781068393000",
 "activity_id": "123"
 }
 ],
 "approved_supply_price_interval": "2.0~43.35",
 "real_inventory": "5",
 "sku_id": "12000057835289065",
 "cal_inventory": "3",
 "ticket_id": "4038003",
 "sale_stop_audit_reject_reason": "null",
 "send_time": "1780906351682",
 "accept_end_time": "1781539199000",
 "arrival_end_time": "1788710399999",
 "invitation_type": "DAILY",
 "sku_code": "null",
 "sc_item_id": "1050261541270"
 }
 ],
 "error_message": "null",
 "success": "true",
 "total_count": "68",
 "error_code": "null",
 "page_no": "1",
 "page_size": "10"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
