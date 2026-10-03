# Retrieve Dispute Details

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Refund&return
- **docId**: 685

## Overview

Retrieve Dispute Details

- **Last modified**: 2022-04-07 16:13:00
- **Views**: 8460
- **Auth type**: 1
- **Path**: `aliexpress.issue.detail.get`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | no | channel Seller id |
| `buyer_login_id` | String | yes | buyer login id |
| `issue_id` | Number | yes | issue id |

## Common (system) parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `app_key` | String | yes | Unique app ID issued by AE Open Platform console when you apply for an app category |
| `timestamp` | String | yes | The time stamp of the request e.g. 2022-04-28 10:46:37 (TOP Protocol) or 1651113997000 (GOP Protocol), with less than 7200s difference from UTC time |
| `access_token` | String | yes | API interface call credentials |
| `sign_method` | String | yes | The HMAC hash algorithm you are using to calculate your signature |
| `sign` | String | yes | Part of the authentication process that is used for identifying and verifying who is sending a request (click <a target='_blank' href='https://developers.aliexpress.com/doc.htm?docId=107468&docType=1'>here</a> for details) |

## Response parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `result_object` | Object | no | Return result |
| `result_object.sku_main_pic_url` | String | no | sku image url |
| `result_object.issue_quantity` | Number | no | issue quantity |
| `result_object.issue_type` | String | no | issue type |
| `result_object.product_id` | String | no | product id |
| `result_object.reverse_detail_status` | String | no | Dispute Detailed Status： (wait_for_seller_response，wait_for_buyer_response，wait_for_service_provider_response，wait_for_AE_feedback， wait_for_your_response，wait_for_your_evidence， wait_for_final_solution，wait_for_seller_set_return_address， wait_for_buyer_return，wait_for_seller_confirmation，wait_for_warehouse_confirmation，wait_for_warehouse_quality_check，wait_ae_final_feedback，return_success，refund_success，refund_reject，ae_feedback_finish) |
| `result_object.timeout_type` | String | no | Dispute TIMEOUT type：WAIT_SOLUTION_TIMEOUT， WAIT_SELLER_FILL_ADDRESS_TIMEOUT， WAIT_RECEIVE_ITEM_TIMEOUT |
| `result_object.timeout_trigger_time` | String | no | timeout trigger time |
| `result_object.gmt_create` | String | no | gmt create |
| `result_object.id` | Number | no | id |
| `result_object.issue_reason` | String | no | issue reason |
| `result_object.issue_reason_id` | Number | no | issue reason id |
| `result_object.issue_status` | String | no | issue status |
| `result_object.order_id` | Number | no | order id |
| `result_object.parent_order_id` | Number | no | parent order id |
| `result_object.platform_solution_list` | Object[] | no | platform solution list |
| `result_object.platform_solution_list.buyer_accept_time` | String | no | buyer accept time |
| `result_object.platform_solution_list.content` | String | no | content |
| `result_object.platform_solution_list.is_default` | Boolean | no | is default |
| `result_object.platform_solution_list.gmt_create` | String | no | gmt create |
| `result_object.platform_solution_list.gmt_modified` | String | no | gmt modified |
| `result_object.platform_solution_list.id` | Number | no | id |
| `result_object.platform_solution_list.issue_id` | Number | no | issue id |
| `result_object.platform_solution_list.logistics_fee_amount` | Number | no | logistics fee amount |
| `result_object.platform_solution_list.logistics_fee_amount_currency` | String | no | logistics fee amount currency |
| `result_object.platform_solution_list.logistics_fee_bear_role` | String | no | logistics fee bear role |
| `result_object.platform_solution_list.order_id` | Number | no | order id |
| `result_object.platform_solution_list.reached_time` | String | no | reached time |
| `result_object.platform_solution_list.reached_type` | String | no | reached type |
| `result_object.platform_solution_list.refund_money` | String | no | refund money |
| `result_object.platform_solution_list.refund_money_currency` | String | no | refund money currency |
| `result_object.platform_solution_list.refund_money_post` | String | no | refund money post |
| `result_object.platform_solution_list.refund_money_post_currency` | String | no | refund money post currency |
| `result_object.platform_solution_list.seller_accept_time` | String | no | seller accept time |
| `result_object.platform_solution_list.solution_owner` | String | no | solution owner |
| `result_object.platform_solution_list.solution_type` | String | no | solution type |
| `result_object.platform_solution_list.status` | String | no | status |
| `result_object.platform_solution_list.version` | Number | no | version |
| `result_object.product_name` | String | no | product name |
| `result_object.product_price` | String | no | product price |
| `result_object.product_price_currency` | String | no | product price currency |
| `result_object.refund_money_max` | String | no | refund money max |
| `result_object.refund_money_max_currency` | String | no | refund money max currency |
| `result_object.refund_money_max_local` | String | no | refund money max local |
| `result_object.refund_money_max_local_currency` | String | no | refund money max local currency |
| `result_object.seller_solution_list` | Object[] | no | seller solution list |
| `result_object.seller_solution_list.buyer_accept_time` | String | no | buyer accept time |
| `result_object.seller_solution_list.content` | String | no | content |
| `result_object.seller_solution_list.is_default` | Boolean | no | is default |
| `result_object.seller_solution_list.gmt_create` | String | no | gmt create |
| `result_object.seller_solution_list.gmt_modified` | String | no | gmt modified |
| `result_object.seller_solution_list.id` | Number | no | id |
| `result_object.seller_solution_list.issue_id` | Number | no | issue id |
| `result_object.seller_solution_list.logistics_fee_amount` | Number | no | logistics fee amount |
| `result_object.seller_solution_list.logistics_fee_amount_currency` | String | no | logistics fee amount currency |
| `result_object.seller_solution_list.logistics_fee_bear_role` | String | no | logistics fee bear role |
| `result_object.seller_solution_list.order_id` | Number | no | order id |
| `result_object.seller_solution_list.reached_time` | String | no | reached time |
| `result_object.seller_solution_list.reached_type` | String | no | reached type |
| `result_object.seller_solution_list.refund_money` | String | no | refund money |
| `result_object.seller_solution_list.refund_money_currency` | String | no | refund money currency |
| `result_object.seller_solution_list.refund_money_post` | String | no | refund money post |
| `result_object.seller_solution_list.refund_money_post_currency` | String | no | refund money post currency |
| `result_object.seller_solution_list.seller_accept_time` | String | no | seller accept time |
| `result_object.seller_solution_list.solution_owner` | String | no | solution owner |
| `result_object.seller_solution_list.solution_type` | String | no | solution type |
| `result_object.seller_solution_list.status` | String | no | status |
| `result_object.seller_solution_list.version` | Number | no | version |
| `result_object.process_dto_list` | Object[] | no | process list |
| `result_object.process_dto_list.action_type` | String | no | action type |
| `result_object.process_dto_list.attachments` | Object[] | no | attachments |
| `result_object.process_dto_list.attachments.file_path` | String | no | file path |
| `result_object.process_dto_list.attachments.gmt_create` | String | no | gmt create |
| `result_object.process_dto_list.attachments.issue_id` | Number | no | issue id |
| `result_object.process_dto_list.attachments.issue_process_id` | Number | no | issue process id |
| `result_object.process_dto_list.attachments.owner` | String | no | owner:buyer or seller |
| `result_object.process_dto_list.content` | String | no | content |
| `result_object.process_dto_list.gmt_create` | String | no | gmt_create |
| `result_object.process_dto_list.has_buyer_video` | Boolean | no | has buyer video |
| `result_object.process_dto_list.has_seller_video` | Boolean | no | has seller video |
| `result_object.process_dto_list.id` | Number | no | id |
| `result_object.process_dto_list.issue_id` | Number | no | issue id |
| `result_object.process_dto_list.receive_goods` | Boolean | no | is receive goods |
| `result_object.process_dto_list.submit_member_type` | String | no | submit member type |
| `result_object.after_sale_warranty` | Boolean | no | after sale warranty |
| `result_object.buyer_login_id` | String | no | buyer login id |
| `result_object.buyer_return_logistics_company` | String | no | buyer return logistics company |
| `result_object.buyer_return_logistics_lp_no` | String | no | buyer return logistics lp no |
| `result_object.buyer_return_no` | String | no | buyer return no |
| `result_object.buyer_solution_list` | Object[] | no | buyer solution list |
| `result_object.buyer_solution_list.buyer_accept_time` | String | no | buyer accept time |
| `result_object.buyer_solution_list.content` | String | no | content |
| `result_object.buyer_solution_list.is_default` | Boolean | no | is default solution |
| `result_object.buyer_solution_list.gmt_create` | String | no | gmt create time |
| `result_object.buyer_solution_list.gmt_modified` | String | no | gmt modified time |
| `result_object.buyer_solution_list.id` | Number | no | id |
| `result_object.buyer_solution_list.issue_id` | Number | no | issue id |
| `result_object.buyer_solution_list.logistics_fee_amount` | Number | no | logistics fee amount |
| `result_object.buyer_solution_list.logistics_fee_amount_currency` | String | no | logistics fee amount currency |
| `result_object.buyer_solution_list.logistics_fee_bear_role` | String | no | logistics fee bear role |
| `result_object.buyer_solution_list.order_id` | Number | no | order id |
| `result_object.buyer_solution_list.reached_time` | String | no | reached time |
| `result_object.buyer_solution_list.reached_type` | String | no | reached type |
| `result_object.buyer_solution_list.refund_money` | String | no | refund money |
| `result_object.buyer_solution_list.refund_money_currency` | String | no | refund money currency |
| `result_object.buyer_solution_list.refund_money_post` | String | no | refund money post |
| `result_object.buyer_solution_list.refund_money_post_currency` | String | no | refund money post currency |
| `result_object.buyer_solution_list.seller_accept_time` | String | no | seller accept time |
| `result_object.buyer_solution_list.solution_owner` | String | no | solution owner |
| `result_object.buyer_solution_list.solution_type` | String | no | solution type |
| `result_object.buyer_solution_list.status` | String | no | status |
| `result_object.buyer_solution_list.version` | Number | no | version |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.issue.detail.get' \
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \
-d 'app_key=12345678' \
-d 'timestamp=1791051598602' \
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \
-d 'sign_method=sha256' \
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \
-d 'channel_seller_id=12333' \
-d 'buyer_login_id=tom' \
-d 'issue_id=1122339900' \
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.issue.detail.get')
request.add_api_param('channel_seller_id', '12333')
request.add_api_param('buyer_login_id', 'tom')
request.add_api_param('issue_id', '1122339900')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
  "result_object": {
    "gmt_create": "2018-12-13 23:10:20",
    "product_price_currency": "USD",
    "issue_reason": "1122334455",
    "timeout_type": "WAIT_SOLUTION_TIMEOUT",
    "refund_money_max_local_currency": "USD",
    "refund_money_max": "10.00",
    "product_price": "1.01",
    "platform_solution_list": [
      {
        "gmt_create": "2018-12-13 23:10:20",
        "reached_type": "negotiation_consensus",
        "refund_money_post_currency": "1",
        "seller_accept_time": "2018-12-13 23:10:20",
        "issue_id": "112233",
        "solution_type": "return_and_refund",
        "logistics_fee_amount_currency": "USD",
        "is_default": "true",
        "gmt_modified": "2018-12-13 23:10:20",
        "logistics_fee_bear_role": "seller",
        "solution_owner": "cn123",
        "version": "2",
        "content": "test",
        "logistics_fee_amount": "1.01",
        "refund_money_currency": "USD",
        "refund_money": "1.01",
        "refund_money_post": "1.01",
        "id": "445566",
        "reached_time": "2018-12-13 23:10:20",
        "buyer_accept_time": "2018-12-13 23:10:20",
        "order_id": "1122334455",
        "status": "wait_buyer_and_seller_accept"
      }
    ],
    "issue_reason_id": "11",
    "product_id": "3435355",
    "seller_solution_list": [
      {
        "gmt_create": "2018-12-13 23:10:20",
        "reached_type": "negotiation_consensus",
        "refund_money_post_currency": "1",
        "seller_accept_time": "2018-12-13 23:10:20",
        "issue_id": "1.01",
        "solution_type": "return_and_refund",
        "logistics_fee_amount_currency": "USD",
        "is_default": "true",
        "gmt_modified": "2018-12-13 23:10:20",
        "logistics_fee_bear_role": "seller",
        "solution_owner": "cn123",
        "version": "2",
        "content": "test",
        "logistics_fee_amount": "1.01",
        "refund_money_currency": "USD",
        "refund_money": "1.01",
        "refund_money_post": "1.01",
        "id": "445566",
        "reached_time": "2018-12-13 23:10:20",
        "buyer_accept_time": "2018-12-13 23:10:20",
        "order_id": "1122334455",
        "status": "wait_buyer_and_seller_accept"
      }
    ],
    "buyer_login_id": "tom",
    "buyer_return_no": "334455",
    "buyer_solution_list": [
      {
        "gmt_create": "2018-12-13 23:10:20",
        "reached_type": "negotiation_consensus",
        "refund_money_post_currency": "1",
        "seller_accept_time": "2018-12-13 23:10:20",
        "issue_id": "776655",
        "solution_type": "refund",
        "logistics_fee_amount_currency": "USD",
        "is_default": "true",
        "gmt_modified": "2018-12-13 23:10:20",
        "logistics_fee_bear_role": "seller",
        "solution_owner": "cn123",
        "version": "2",
        "content": "test",
        "logistics_fee_amount": "1.01",
        "refund_money_currency": "USD",
        "refund_money": "1.01",
        "refund_money_post": "1.01",
        "id": "445566",
        "reached_time": "2018-12-13 23:10:20",
        "buyer_accept_time": "2018-12-13 23:10:20",
        "order_id": "1122334455",
        "status": "wait_buyer_and_seller_accept"
      }
    ],
    "id": "112233",
    "parent_order_id": "332222",
    "issue_quantity": "1",
    "refund_money_max_currency": "USD",
    "reverse_detail_status": "wait_for_seller_response",
    "buyer_return_logistics_lp_no": "112233",
    "issue_type": "local_complimentary_return",
    "issue_status": "processing",
    "refund_money_max_local": "10.00",
    "product_name": "test",
    "after_sale_warranty": "false",
    "sku_main_pic_url": "http://www.aliexpress.com/xx.jpg",
    "timeout_trigger_time": "2023-12-04 12:44:55",
    "order_id": "22233",
    "buyer_return_logistics_company": "DHL",
    "process_dto_list": [
      {
        "gmt_create": "2018-12-13 23:10:20",
        "has_seller_video": "false",
        "attachments": [
          {
            "gmt_create": "2018-12-13 23:10:20",
            "owner": "buyer",
            "file_path": "abcd",
            "issue_id": "2222333",
            "issue_process_id": "1111"
          }
        ],
        "issue_id": "221122",
        "action_type": "initiate",
        "submit_member_type": "seller",
        "id": "11",
        "receive_goods": "false",
        "content": "close",
        "has_buyer_video": "false"
      }
    ]
  },
  "code": "0",
  "request_id": "0ba2887315178178017221014"
}
```

## Error codes

| Code | Meaning | Solution |
|---|---|---|
| `4001` | No dispute record found or current status cannot be processed! | Check if the dispute ID is correct |
| `4003` | No permission to view or operate this dispute! | You have no permission to view or handle this dispute! |
| `5000` | Service call failed, please try again later! | Service call failed. Please try again later! |
| `4002` | The seller's information was not found! | The seller information could not be found. Please verify that the seller is correct. |
