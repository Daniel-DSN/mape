# get order list

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Affiliate
- **docId**: 539

## Overview

get order list

- **Last modified**: 2022-03-31 09:38:55
- **Views**: 15837
- **Auth type**: 0
- **Path**: `aliexpress.affiliate.order.list`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `time_type` | String | no | The type of time you are querying: Payment Completed Time(The time of payment for the order), Buyer Confirmed Receipt Time(The time when the buyer confirms receipt) Completed Settlement Time(The time when commission is paid into Account Balance) |
| `app_signature` | String | no | API signature |
| `end_time` | String | yes | End time, PST time |
| `fields` | String | no | Respond parameter list. eg: commission_rate,sale_price |
| `locale_site` | String | no | locate |
| `page_no` | Number | no | Page number |
| `page_size` | Number | no | record count of each page, 1 - 50 |
| `start_time` | String | yes | Start time, PST time |
| `status` | String | yes | Order status: Payment Completed(Buyer paid successfully), Buyer Confirmed Receipt(This status only change when:Buyer confirms receipt and settlement task begins which is manually executed by our operation team), Completed Settlement(Orders have been verified and commission has been paid), Invalid(Orders will not be settled including buyer refunds, order risks, antispam/penalty appeal failed, antispam/penalty appeal overdue, order not settled being over 180 days apart from the Completed Payment Time (such as in abnormal state like dispute), etc.) |

## Common (system) parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `app_key` | String | yes | Unique app ID issued by AE Open Platform console when you apply for an app category |
| `timestamp` | String | yes | The time stamp of the request e.g. 2022-04-28 10:46:37 (TOP Protocol) or 1651113997000 (GOP Protocol), with less than 7200s difference from UTC time |
| `access_token` | String | no | API interface call credentials |
| `sign_method` | String | yes | The HMAC hash algorithm you are using to calculate your signature |
| `sign` | String | yes | Part of the authentication process that is used for identifying and verifying who is sending a request (click [here](https://developers.aliexpress.com/doc.htm?docId=107468&docType=1) for details) |

## Response parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `resp_result` | Object | no | Respond result |
| `resp_result.resp_code` | Number | no | Respond status code |
| `resp_result.resp_msg` | String | no | Description of the respond status code |
| `resp_result.result` | Object | no | Detail of the respond |
| `resp_result.result.current_page_no` | Number | no | current page number |
| `resp_result.result.current_record_count` | Number | no | records count in current page |
| `resp_result.result.orders` | Object[] | no | order list |
| `resp_result.result.orders.completed_settlement_time` | String | no | The time when commission is paid into Account Balance |
| `resp_result.result.orders.order_platform` | String | no | You can check the parameter "order_platform": to identify the order attribution. influencer_platform: The order is attributed to influencer platform. affiliate_platform: The order is attributed to Portals or non-influencer platform. |
| `resp_result.result.orders.order_id` | Number | no | order ID:discarded.pls use sub_order_id |
| `resp_result.result.orders.order_number` | Number | no | order ID:discarded.pls use sub_order_id |
| `resp_result.result.orders.sub_order_id` | Number | no | order ID |
| `resp_result.result.orders.tracking_id` | String | no | trackingId |
| `resp_result.result.orders.category_id` | Number | no | Category ID |
| `resp_result.result.orders.is_hot_product` | String | no | hot product:Y OR N |
| `resp_result.result.orders.effect_detail_status` | String | no | order detail status:discarded.pls use order_status |
| `resp_result.result.orders.incentive_commission_rate` | String | no | The additional commission rate from the CPX 2.0 incentive program. |
| `resp_result.result.orders.estimated_incentive_paid_commission` | Number | no | Estimated incentive commission from CPX 2.0 CPS program when the order is paid. This is a preliminary estimate and may change after order completion. |
| `resp_result.result.orders.estimated_incentive_finished_commission` | Number | no | discarded |
| `resp_result.result.orders.is_affiliate_product` | String | no | is affiliate product |
| `resp_result.result.orders.order_type` | String | no | global、ru_site、es_site、it_site |
| `resp_result.result.orders.parent_order_number` | Number | no | parent order ID::discarded. pls use order_id |
| `resp_result.result.orders.order_status` | String | no | Order status: Payment Completed(Buyer paid successfully), Buyer Confirmed Receipt(This status only change when:Buyer confirms receipt and settlement task begins which is manually executed by our operation team), Completed Settlement(Orders have been verified and commission has been paid), Invalid(Orders will not be settled including buyer refunds, order risks, antispam/penalty appeal failed, antispam/penalty appeal overdue, order not settled being over 180 days apart from the Completed Payment Time (such as in abnormal state like dispute), etc.) |
| `resp_result.result.orders.created_time` | String | no | order created time |
| `resp_result.result.orders.commission_rate` | String | no | Commission rate |
| `resp_result.result.orders.paid_amount` | Number | no | payment amount of the order |
| `resp_result.result.orders.paid_time` | String | no | The time of payment for the order |
| `resp_result.result.orders.estimated_paid_commission` | Number | no | estimated commission for paid order |
| `resp_result.result.orders.finished_amount` | Number | no | Amount of finished order |
| `resp_result.result.orders.finished_time` | String | no | The time when the buyer confirms receipt |
| `resp_result.result.orders.estimated_finished_commission` | Number | no | estimated commission for finished order |
| `resp_result.result.orders.is_new_buyer` | String | no | Is new buyer or not |
| `resp_result.result.orders.settled_currency` | String | no | settled currency |
| `resp_result.result.orders.custom_parameters` | String | no | custom paramters |
| `resp_result.result.orders.new_buyer_bonus_commission` | Number | no | new buyer bonus |
| `resp_result.result.orders.product_id` | Number | no | Product ID |
| `resp_result.result.orders.product_title` | String | no | Product title |
| `resp_result.result.orders.product_detail_url` | String | no | Product detail url |
| `resp_result.result.orders.product_main_image_url` | String | no | Main image url of product |
| `resp_result.result.orders.product_count` | Number | no | product count |
| `resp_result.result.orders.ship_to_country` | String | no | ship to country/region |
| `resp_result.result.total_page_no` | Number | no | total page number |
| `resp_result.result.total_record_count` | Number | no | total record number |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.affiliate.order.list' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051535531' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'time_type=Payment+Completed+Time' \\
-d 'app_signature=aaaaa' \\
-d 'end_time=2019-08-15+00%3A00%3A00' \\
-d 'fields=commission_rate%2Ccreated_time' \\
-d 'locale_site=ru_site' \\
-d 'page_no=1' \\
-d 'page_size=50' \\
-d 'start_time=2019-08-14+00%3A00%3A00' \\
-d 'status=Payment+Completed' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.affiliate.order.list')
request.add_api_param('time_type', 'Payment Completed Time')
request.add_api_param('app_signature', 'aaaaa')
request.add_api_param('end_time', '2019-08-15 00:00:00')
request.add_api_param('fields', 'commission_rate,created_time')
request.add_api_param('locale_site', 'ru_site')
request.add_api_param('page_no', '1')
request.add_api_param('page_size', '50')
request.add_api_param('start_time', '2019-08-14 00:00:00')
request.add_api_param('status', 'Payment Completed')
response = client.execute(request)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "resp_result": {
 "result": {
 "current_record_count": "50",
 "total_record_count": "3333311",
 "total_page_no": "200",
 "current_page_no": "1",
 "orders": [
 {
 "estimated_finished_commission": "1111",
 "product_detail_url": "https://www.aliexpress.com/item/32974866139.html",
 "estimated_paid_commission": "1111",
 "product_count": "1",
 "order_number": "222222",
 "is_hot_product": "N",
 "parent_order_number": "3333333",
 "product_main_image_url": "https://ae01.alicdn.com/kf/HTB1tyl7bELrK1Rjy0Fjq6zYXFXaC/Spring-Autumn-mother-daughter-dress-matching-family-outfits-mother-kids-dress-matching-outfits-flamingo-embroidery-1.jpg",
 "order_status": "Payment Completed",
 "category_id": "111111",
 "settled_currency": "USD",
 "product_id": "22222223333",
 "order_type": "global",
 "tracking_id": "trackingId",
 "created_time": "2019-08-15 00:00:00",
 "finished_time": "2019-08-15 00:00:00",
 "completed_settlement_time": "2019-08-15 00:00:00",
 "paid_time": "2019-08-15 00:00:00",
 "is_new_buyer": "Y",
 "sub_order_id": "222222",
 "custom_parameters": "{\\"af\\":0,\\"dp\\":1111}",
 "ship_to_country": "RU",
 "product_title": "Apple iPhone XS Max",
 "incentive_commission_rate": "1%",
 "new_buyer_bonus_commission": "30",
 "estimated_incentive_paid_commission": "10",
 "is_affiliate_product": "N",
 "paid_amount": "1000",
 "effect_detail_status": "FullRefund",
 "estimated_incentive_finished_commission": "10",
 "commission_rate": "3.5%",
 "finished_amount": "1000",
 "order_platform": "affiliate_platform",
 "order_id": "3333333"
 }
 ]
 },
 "resp_code": "200",
 "resp_msg": "success"
 },
 "request_id": "0ba2887315178178017221014"
}
```
