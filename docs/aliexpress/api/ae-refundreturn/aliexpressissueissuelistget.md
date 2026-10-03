# Retrieve Dispute List

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Refund&return
- **docId**: 684

## Overview

Retrieve Dispute List

- **Last modified**: 2022-04-07 16:12:59
- **Views**: 7719
- **Auth type**: 1
- **Path**: `aliexpress.issue.issuelist.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `query_dto` | Object | no | query param |
| `query_dto.channel_seller_id` | Number | no | channel seller id |
| `query_dto.create_time_start` | String | no | the start of dispute create time for dispute range query |
| `query_dto.create_time_end` | String | no | the end of dispute create time for dispute range query |
| `query_dto.buyer_login_id` | String | no | buyer login id |
| `query_dto.current_page` | Number | yes | current page |
| `query_dto.issue_status` | String | no | issue status:processing canceled_issue finish |
| `query_dto.order_no` | Number | no | order no |
| `query_dto.page_size` | Number | yes | page size,<=50 |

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
| `current_page` | Number | no | current page |
| `data_list` | Object[] | no | data list result |
| `data_list.buyer_login_id` | String | no | buyer login id |
| `data_list.gmt_create` | String | no | gmt create |
| `data_list.gmt_modified` | String | no | gmt modified |
| `data_list.issue_id` | Number | no | issue id |
| `data_list.issue_status` | String | no | issue status:processing canceled_issue finish  |
| `data_list.order_id` | Number | no | order id |
| `data_list.parent_order_id` | Number | no | parent order id |
| `data_list.reason_chinese` | String | no | reason chinese |
| `data_list.reason_english` | String | no | reason english |
| `page_size` | Number | no | page size |
| `total_item` | Number | no | total item |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.issue.issuelist.get' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051598548' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'query_dto=%7B%22order_no%22%3A%225566778899%22%2C%22channel_seller_id%22%3A%221233%22%2C%22buyer_login_id%22%3A%22tom%22%2C%22issue_status%22%3A%22processing%22%2C%22create_time_start%22%3A%221767196801000%22%2C%22create_time_end%22%3A%221769875201000%22%2C%22current_page%22%3A%221%22%2C%22page_size%22%3A%2210%22%7D' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.issue.issuelist.get')
request.add_api_param('query_dto', '{\\"order_no\\":\\"5566778899\\",\\"channel_seller_id\\":\\"1233\\",\\"buyer_login_id\\":\\"tom\\",\\"issue_status\\":\\"processing\\",\\"create_time_start\\":\\"1767196801000\\",\\"create_time_end\\":\\"1769875201000\\",\\"current_page\\":\\"1\\",\\"page_size\\":\\"10\\"}')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "data_list": [
 {
 "gmt_create": "2018-03-12 12:12:12",
 "issue_id": "11111222",
 "buyer_login_id": "tom",
 "issue_status": "processing",
 "parent_order_id": "222333",
 "gmt_modified": "2018-03-12 12:12:12",
 "reason_english": "test",
 "order_id": "11122",
 "reason_chinese": "哈哈"
 }
 ],
 "total_item": "31",
 "code": "0",
 "request_id": "0ba2887315178178017221014",
 "current_page": "1",
 "page_size": "10"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `4099` | Parameter validation failed, please confirm and try again! | Check if the parameters are correct. |
| `5000` | Service call failed, please try again later! | Service call failed. Please try again later! |
