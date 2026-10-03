# 商机信息列表

- **Source**: https://openservice.aliexpress.com/doc/api.htm
- **Section**: AE-Seller
- **docId**: 982

## Overview

商机信息列表

- **Last modified**: 2022-07-21 10:52:58
- **Views**: 2497
- **Auth type**: 1
- **Path**: `ae.merchant.assortment.seller.arrangement.plan.list`
- **Method**: `GET/POST`

## Request parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `planType` | Number | no | 机会类型 |
| `planId` | Number | no | 计划ID |
| `pageNo` | Number | yes | 分页查询 - 开始页码 |
| `pageSize` | Number | yes | 分页查询 - 每页记录数 |
| `sort` | String | no | 排序字段，"sort": {"startTime": "asc"} |
| `categoryPath` | String[] | no | 类目ID列表 |
| `region` | String | no | 目标市场，国家/地区 |
| `priceRange` | String | no | 价格带 |
| `priceRangeCurrency` | String | no | 价格带币种 |
| `opportunitySource` | String | no | 机会来源，如：SheIn |
| `joinStatus` | Number | no | 我参与的，1：只看已参与；0：所有分配给我的计划 |
| `planStatus` | Number | no | 补品计划状态，1：招募中；2：已结束；3：未开始 |
| `hasCollected` | Boolean | no | 只看收藏，true：只看收藏；false：所有分配给我的计划 |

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
| `data` | Object | yes | - |
| `data.page_info` | Object | yes | - |
| `data.page_info.current` | Number | yes | - |
| `data.page_info.total` | Number | yes | - |
| `data.page_info.page_size` | Number | yes | - |
| `data.today_new_plans` | Number | yes | - |
| `data.data_source` | Object[] | yes | - |
| `data.data_source.title_keywords` | String | yes | - |
| `data.data_source.chance_count` | String | yes | - |
| `data.data_source.car_format_version` | String | yes | - |
| `data.data_source.plan_status` | Number | yes | - |
| `data.data_source.plan_name` | String | yes | - |
| `data.data_source.trims` | String | yes | - |
| `data.data_source.start_time_str` | String | yes | - |
| `data.data_source.years` | String | yes | - |
| `data.data_source.pictures` | Object[] | yes | - |
| `data.data_source.pictures.src` | String | yes | - |
| `data.data_source.auditing_cnt` | Number | yes | - |
| `data.data_source.mode` | String | yes | - |
| `data.data_source.opportunity_desc` | String | yes | - |
| `data.data_source.opportunity_index` | Number | yes | - |
| `data.data_source.image_url` | String | yes | - |
| `data.data_source.model` | String | yes | - |
| `data.data_source.plan_id` | Number | yes | - |
| `data.data_source.currency` | String | yes | - |
| `data.data_source.start_time` | Number | yes | - |
| `data.data_source.make` | String | yes | - |
| `data.data_source.opportunity_source` | String | yes | - |
| `data.data_source.audited_cnt` | Number | yes | - |
| `data.data_source.plan_type` | Number | yes | - |
| `data.data_source.plan_quantity` | Number | yes | - |
| `data.data_source.category_path` | Object[] | yes | - |
| `data.data_source.category_path.label` | String | yes | - |
| `data.data_source.category_path.value` | Number | yes | - |
| `data.data_source.remain_time` | Number | yes | - |
| `data.data_source.is_new` | Boolean | yes | - |
| `data.data_source.plan_status_text` | String | yes | - |
| `data.data_source.omei` | String | yes | - |
| `data.data_source.end_time_str` | String | yes | - |
| `data.data_source.plan_process` | Number | yes | - |
| `data.data_source.short_desc` | String | yes | - |
| `data.data_source.end_time` | Number | yes | - |
| `data.data_source.region` | String | yes | - |
| `data.data_source.price_range` | String | yes | - |
| `data.data_source.favorite` | Boolean | yes | - |
| `data.data_source.properties_str` | String | yes | - |
| `data.data_source.car_info_attributes` | String | yes | - |
| `data.data_source.is_last_day` | Boolean | yes | - |
| `data.data_source.properties` | Object[] | yes | - |
| `data.data_source.properties.values` | Object[] | yes | - |
| `data.data_source.properties.values.id` | Number | yes | - |
| `data.data_source.properties.values.label` | String | yes | - |
| `data.data_source.properties.id` | Number | yes | - |
| `data.data_source.properties.label` | String | yes | - |
| `data.data_source.admin_member_seq` | Number | yes | - |
| `success` | Boolean | yes | - |
| `error_code` | String | yes | - |
| `type` | String | yes | - |
| `error` | String | yes | - |

## Request example (cURL)

```bash
curl -X POST url + 'ae.merchant.assortment.seller.arrangement.plan.list' \\
-H 'Content-Type:application/x-www-form-urlencoded;charset=utf-8' \\
-d 'app_key=12345678' \\
-d 'timestamp=1791051592872' \\
-d 'access_token=37c66819338b4562e17675b8c5c4dbd0' \\
-d 'sign_method=sha256' \\
-d 'sign=D13F2A03BE94D9AAE9F933FFA7B13E0A5AD84A3DAEBC62A458A3C382EC2E91EC' \\
-d 'planType=12' \\
-d 'planId=1' \\
-d 'pageNo=-' \\
-d 'pageSize=-' \\
-d 'sort=-' \\
-d 'categoryPath=-' \\
-d 'region=-' \\
-d 'priceRange=-' \\
-d 'priceRangeCurrency=-' \\
-d 'opportunitySource=-' \\
-d 'joinStatus=-' \\
-d 'planStatus=-' \\
-d 'hasCollected=-' \\
```

## Request example (Python)

```python
client = iop.IopClient(url, appkey ,appSecret)
request = iop.IopRequest('ae.merchant.assortment.seller.arrangement.plan.list')
request.add_api_param('planType', '12')
request.add_api_param('planId', '1')
request.add_api_param('pageNo', '-')
request.add_api_param('pageSize', '-')
request.add_api_param('sort', '-')
request.add_api_param('categoryPath', '-')
request.add_api_param('region', '-')
request.add_api_param('priceRange', '-')
request.add_api_param('priceRangeCurrency', '-')
request.add_api_param('opportunitySource', '-')
request.add_api_param('joinStatus', '-')
request.add_api_param('planStatus', '-')
request.add_api_param('hasCollected', '-')
response = client.execute(request, access_token)
print(response.type)
print(response.body)
```

## Response example

```json
{
 "code": "0",
 "data": {
 "today_new_plans": "0",
 "page_info": {
 "current": "1",
 "total": "20",
 "page_size": "20"
 },
 "data_source": [
 {
 "chance_count": "null",
 "end_time_str": "2021-02-08 23:59:59",
 "plan_status_text": "Plan is end",
 "plan_type": "2",
 "admin_member_seq": "200042360",
 "trims": "null",
 "price_range": "30 ~ 40",
 "auditing_cnt": "0",
 "audited_cnt": "0",
 "years": "null",
 "pictures": [
 {
 "src": "https://ae01.alicdn.com/kf/H80df082c446b4795a12c9f7ef17c813bX.jpg"
 }
 ],
 "mode": "null",
 "is_last_day": "false",
 "plan_process": "0",
 "model": "null",
 "currency": "USD",
 "remain_time": "-44843676039",
 "make": "null",
 "car_info_attributes": "null",
 "properties_str": "[{\\"pText\\":\\"上衣长度\\",\\"pid\\":200000303,\\"values\\":[{\\"vText\\":\\"短的\\",\\"vid\\":1876}]},{\\"pText\\":\\"是否带帽\\",\\"pid\\":200001031,\\"values\\":[{\\"vText\\":\\"带帽\\",\\"vid\\":200005296},{\\"vText\\":\\"无帽\\",\\"vid\\":200005297}]},{\\"pText\\":\\"颜色\\",\\"pid\\":14,\\"values\\":[{\\"vText\\":\\"MULTI\\",\\"vid\\":200003699},{\\"vText\\":\\"浅绿\\",\\"vid\\":200006152}]}]",
 "opportunity_desc": "descripton",
 "is_new": "false",
 "image_url": "https://img.alicdn.com/imgextra/i1/O1CN01Bq4mCg1u2QosHcypE_!!6000000005979-2-tps-100-100.png",
 "end_time": "1612857599000",
 "opportunity_source": "AE",
 "plan_quantity": "222",
 "plan_name": "1",
 "start_time": "1610092800000",
 "title_keywords": "null",
 "car_format_version": "null",
 "opportunity_index": "1",
 "category_path": [
 {
 "label": "Women\'s Clothing",
 "value": "200000345"
 }
 ],
 "omei": "null",
 "start_time_str": "2021-01-08 00:00:00",
 "short_desc": "descripton",
 "region": "ZH",
 "favorite": "true",
 "plan_id": "203",
 "properties": [
 {
 "values": [
 {
 "id": "1876",
 "label": "Short"
 }
 ],
 "id": "200000303",
 "label": "Clothing Length"
 }
 ],
 "plan_status": "2"
 }
 ]
 },
 "success": "true",
 "error_code": "null",
 "type": "null",
 "error": "null",
 "request_id": "0ba2887315178178017221014"
}
```
