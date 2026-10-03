# queryPlanDetail

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Seller
- **docId**: 7466

## Overview

queryPlanDetail

- **Last modified**: 2026-07-02 09:45:27
- **Views**: 876
- **Auth type**: 1
- **Path**: `aliexpress.seller.operation.plan.queryPlanDetail`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `channel_seller_id` | Number | yes | channelSellerId |
| `plan_id` | Number | yes | planId |
| `language` | String | no | language |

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
| `result.data` | Object | yes | data |
| `result.data.other_features_desc` | String | yes | other features |
| `result.data.plan_type` | Number | yes | plan type |
| `result.data.plan_benefits` | String[] | yes | benefits |
| `result.data.lower_price` | String | yes | lower price |
| `result.data.category_path` | String | yes | category |
| `result.data.effective_end_time` | Number | yes | end time |
| `result.data.theme_id` | String | yes | theme id |
| `result.data.plan_name` | String | yes | plan name |
| `result.data.memo` | String | yes | memo |
| `result.data.properties_desc` | String | yes | properties |
| `result.data.sim_score` | String | yes | sim score |
| `result.data.effective_start_time` | Number | yes | start time |
| `result.data.image_url_list` | String[] | yes | image |
| `result.data.product_properties_desc` | String | yes | productProperties |
| `result.data.upper_price` | String | yes | upper price |
| `result.data.plan_id` | Number | yes | planId |
| `result.data.currency` | String | yes | currency |
| `result.data.country_name` | String | yes | country |
| `result.data.selling_points` | String | yes | sellingPoints |
| `result.data.apply_status` | String | yes | status |
| `result.data.category_id` | Number[] | no | categoryId |
| `result.err_code` | String | yes | errCode |
| `result.success` | Boolean | yes | success |
| `result.err_message` | String | yes | errMessage |

## Request example (cURL)

```bash
curl -X POST url + 'aliexpress.seller.operation.plan.queryPlanDetail' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051589078' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'channel_seller_id=2671514005' \\
-d 'plan_id=12314' \\
-d 'language=en_US' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('aliexpress.seller.operation.plan.queryPlanDetail')
request.add_api_param('channel_seller_id', '2671514005')
request.add_api_param('plan_id', '12314')
request.add_api_param('language', 'en_US')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "result": {
 "data": {
 "effective_start_time": "1781452800000",
 "plan_type": "29",
 "effective_end_time": "1785309079000",
 "theme_id": "intent_20260514_eu2_27_0#36",
 "memo": "备注",
 "apply_status": "null",
 "sim_score": "85%",
 "other_features_desc": "脚趾形状:圆头;场合:日常通勤/休闲运动;目标受众:情侣;外底材质:EVA/橡胶;款式:复古;轴高:低帮;图案元素:缝合接缝;鞋面材质:合成皮革;闭合类型:系带款;特定款式:滑板鞋",
 "product_properties_desc": "产品属性",
 "plan_name": "李宁月白2 | 板鞋男鞋夏季复古百搭黑色休闲鞋情侣白色运动鞋女鞋",
 "properties_desc": "属性",
 "image_url_list": [
 "https://img.alicdn.com/imgextra/i2/92688455/O1CN01S573WO2CKRsunWjWA_!!4611686018427383879-0-item_pic.jpg"
 ],
 "selling_points": "null",
 "plan_benefits": [
 "发品绿通"
 ],
 "category_id": [
 13,
 123
 ],
 "category_path": "运动鞋服及包配\>运动鞋\>板鞋,运动鞋服及包配\>运动鞋\>羽毛球鞋",
 "lower_price": "499.00",
 "country_name": "德国",
 "currency": "USD",
 "upper_price": "499.00",
 "plan_id": "26998583"
 },
 "success": "true",
 "err_code": "null",
 "err_message": "null"
 },
 "code": "0",
 "request_id": "0ba2887315178178017221014"
}
```
