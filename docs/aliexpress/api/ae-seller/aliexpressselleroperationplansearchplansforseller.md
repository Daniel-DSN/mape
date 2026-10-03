# search plan list

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Seller
- **docId**: 7467

## Overview

search plan list

- **Last modified**: 2026-07-02 09:45:27
- **Views**: 931
- **Auth type**: 1
- **Path**: `aliexpress.seller.operation.plan.searchPlansForSeller`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `country_code_list` | String[] | no | country |
| `effective_end_time` | Number | no | end time |
| `page_size` | Number | no | pageSize |
| `plan_name` | String | no | plan name |
| `language` | String | no | language |
| `effective_start_time` | Number | no | start time |
| `channel_seller_id` | Number | yes | channelSellerId |
| `plan_id_list` | Number[] | no | plan id list |
| `page_index` | Number | no | page index |
| `category_id` | Number | no | category id |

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
| `result.page_total` | Number | yes | page total |
| `result.data` | Object[] | yes | data |
| `result.data.category_id` | Number[] | no | category id |
| `result.data.plan_type` | Number | yes | plan type |
| `result.data.plan_benefits` | String[] | yes | benefit |
| `result.data.category_path` | String | yes | category |
| `result.data.title` | String | yes | title |
| `result.data.sim_score` | String | yes | sim score |
| `result.data.burst_probability` | Number | yes | burst probability |
| `result.data.image_url_list` | String[] | yes | image |
| `result.data.product_properties_desc` | String | yes | properties |
| `result.data.status_text` | String | yes | status |
| `result.data.preferred_opportunity` | Number | yes | preferred_opportunity |
| `result.data.plan_id` | Number | yes | plan id |
| `result.data.country_name` | String | yes | country |
| `result.data.is_favorite` | Boolean | yes | favorite |
| `result.page_index` | Number | yes | page index |
| `result.err_code` | String | yes | err code |
| `result.success` | Boolean | yes | success |
| `result.page_size` | Number | yes | page size |
| `result.total_count` | Number | yes | total count |
| `result.err_message` | String | yes | err message |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.seller.operation.plan.searchPlansForSeller' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051589049' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'country_code_list=%5B%22CN%22%5D' \\
-d 'effective_end_time=1785309079000' \\
-d 'page_size=10' \\
-d 'plan_name=%E4%B9%94%E4%B8%B9' \\
-d 'language=en_US' \\
-d 'effective_start_time=1785309079000' \\
-d 'channel_seller_id=2671514005' \\
-d 'plan_id_list=%5B123%5D' \\
-d 'page_index=1' \\
-d 'category_id=123' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.seller.operation.plan.searchPlansForSeller')
request.add_api_param('country_code_list', '[\\"CN\\"]')
request.add_api_param('effective_end_time', '1785309079000')
request.add_api_param('page_size', '10')
request.add_api_param('plan_name', '\乔\丹')
request.add_api_param('language', 'en_US')
request.add_api_param('effective_start_time', '1785309079000')
request.add_api_param('channel_seller_id', '2671514005')
request.add_api_param('plan_id_list', '[123]')
request.add_api_param('page_index', '1')
request.add_api_param('category_id', '123')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": [
 {
 "plan_type": "21",
 "is_favorite": "false",
 "sim_score": "85%",
 "title": "Fosi Audio ZD3 全平衡桌面 DAC 前置放大器",
 "product_properties_desc": "输出:平衡XLR RCA;连接性:蓝牙 USB 光纤同轴 HDMI;DAC芯片:ESS ES9038Q2M 艾索斯;品牌:福斯音响;物品类型:DAC 前置放大器;认证:高解析度音频;信噪比:128分贝;功率:直流24V;频率响应:20赫兹-40千赫",
 "image_url_list": [
 "https://ae-pic-a1.aliexpress-media.com/kf/S16ed39ce30fc4a1c8f0a5f2f054b672cL.jpg"
 ],
 "plan_benefits": [
 "新品流量加权"
 ],
 "preferred_opportunity": "1",
 "burst_probability": "5",
 "category_id": [
 1231,
 13
 ],
 "category_path": "消费电子\>家用音视频设备\>家用功率放大器,消费电子\>家用音视频设备\>家庭影院系统,消费电子\>零配件\>电池\>蓄电池",
 "country_name": "西班牙",
 "status_text": "审核中",
 "plan_id": "26998572"
 }
 ],
 "page_total": "532",
 "success": "true",
 "total_count": "2660",
 "page_index": "1",
 "err_code": "error",
 "page_size": "5",
 "err_message": "错误"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
