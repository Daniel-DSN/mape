# AI运费项目升级-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=7385
- **Section**: All Announcements
- **docId**: 7385
- **Author**: WB607948
- **Last modified**: 2026-07-31 17:44:34
- **Views**: 5515

---

# 1、业务背景和价值

  1. 业务痛点：
  2. 商家反馈相同sku属性的ai模版存在重复操作配置，对多sku并不友好；
  3. 因系统性能限制，目前AI模版一个item仅支持50个sku以内的设置；
  4. 价值：
  5. 为提升AI运费模版渗透率，推进isv AI模版对接，已有功能只支持单个sku编辑确认，经分析pop有80+%的sku属性一致，绝大部分商品可支持批量操作；
  6. 只要sku属性：包装尺寸、重量、特殊商品类型（普/特/敏等）、货值如果都一致，即可定义“单商品相同SKU”，AI运费模版对此类sku进行聚合分组



![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1782716108586__16rX.png)

# 2、时间节奏

2.1、项目范围：POP

2.2、AE卖家工作台上线时间：0615-0630

2.3、ISV灰测逻辑：

  1. 加白测试：ISV需要提供愿意配合的真实商家cnid给到平台技术进行加白，加白后才能进行功能测试



2.4、上线时间（ISV可以正式调用的时间）：功能已满足可以调用

2.5、期望isv开发完成时间：

  1. 7月30日（强制校验）



2.6、ISV不改造对商家的具体影响：

  1. 运费模版商家后台不一致，影响发品。（接口上线后会强制校验）



# 3.API及改动点

## 3.1 改动点对应商家端Demo

**关键节点及改动**| **WEB端示例**| **ISV链路依赖的API**  
---|---|---  
1、AI运费模板推荐第二步-AI运费模板推荐2、由by SKU维度推荐改为by SKU分组推荐3、SKU分组因子：长宽高、重量、物流属性、货值、global价、非半托管区域零售价| ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1782716120919__AWVn.png)  
| SKU维度AI运费模板推荐生成API（场景一、二）aliexpress.freight.redefining.recommendFreightTemplate  
1、AI运费模板推荐第四步-价格诊断(这一步非必须)2、若涉及运费更新，那么SKU对应的AI运费模板也可能存在变化，需要更新第二步返回的映射关系（SKU和AI运费模板的映射关系）| ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_3_1782716134482__jAh5.png)  
| aliexpress.product.freight.price.save  
  
  


## 3.2 API介绍

### 3.2.1 整体介绍

  1. **出参变化：红色代表有变化的字段**



序号| 名称|   
|   
| 字段类型| 描述| 特别说明| 是否需要在采纳接口中回填  
---|---|---|---|---|---|---|---  
1| itemId|   
|   
| Long| 商品id|   
| 是  
2| freightId|   
|   
| String| item运费模板id|   
| 是  
3| regionalPricingCountries|   
|   
| Set<String>| 可区域定价国家|   
| 是  
4| semiChoiceCountries|   
|   
| Set<String>| 当前商品选择的半托管国家列表,表示在哪些国家采用半托管模式进行物流配送|   
|   
  
5| benefitContext|   
|   
| String| 利益点上下文信息|   
|   
  
6| cateIds|   
|   
| List<String>| 商品类目ID列表，表示商品所属的类目层级路径,从一级类目到叶子类目的完整路径|   
|   
  
7| isBlockEditByItem|   
|   
| Boolean| 商品是否禁编|   
|   
  
8| currencyTransformTag|   
|   
| Boolean| 币种转换标识|   
|   
  
9| sellerIntentionDTO|   
|   
| SellerIntentionDTO| 商家偏好信息| 不一定会有返回，最好重新查询|   
  
10|   
| globalBlackShippingCountry|   
| List<String>| 一键屏蔽国家列表| sellerIntentionDTO对象内的字段|   
  
11|   
| globalPreferDeliveryOption|   
| List<String>| 偏好物流解决方案列表|   
  
12|   
| globalBlackDeliveryOption|   
| List<String>| 解决方案黑名单|   
  
13|   
| currentFreeShippingCountries|   
| List<String>| 包邮国家列表|   
  
14|   
| currentBaseShippingCountry|   
| List<String>| 物流成本计算的基准国家列表|   
  
15|   
| currentBlackShippingCountry|   
| List<String>| 当前的不发货国家|   
  
16| popupBenefitRenderDTO|   
|   
| PopupBenefitRenderDTO| 利益点渲染信息|   
|   
  
17|   
| strategyTextList|   
| List<String>| 策略文案列表| PopupBenefitRenderDTO对象内的字段|   
  
18|   
| resultTextList|   
| List<String>| 结果文案列表|   
  
23|   
| aiSummaryText|   
| String| ai小结文案|   
  
19|   
| indicatorTextList|   
| List<IndicatorText>| 指标文案列表，子模型的list|   
  
20|   
|   
| indexName| String| 指标名称| IndicatorText对象内的字段|   
  
21|   
|   
| indexValue| String| 指标值|   
  
22|   
|   
| subIndexHover| String| 子指标说明|   
  
24| deliveryOptionInfoList|   
|   
| List<DeliveryOptionInfo>| 线路信息|   
| 是  
25|   
| deliveryOption|   
| String| 线路编码| DeliveryOptionInfo对象内的字段| 是  
26|   
| deliveryOptionName|   
| String| 线路名称| 是  
27| destinations|   
|   
| List<Destination>| 国家信息|   
| 是  
28|   
| code|   
| String| 国家编码| Destination对象内的字段| 是  
29|   
| name|   
| String| 国家名称| 是  
**30**| **skuResponseList**|   
|   
| **List <SkuResponse>**| **sku列表**| **新版本该字段只放SKU分组锚点SKU的信息及运费模板详情的信息****分组内其他SKU的基础信息，参考SkuResponse模型新增字段skuGroupResponse**  
| **是**  
32| deliveryVersionMap|   
|   
| Map<String,String>| 线路价卡版本|   
| 是  
32| aplCountryList|   
|   
| apl国家列表| apl国家列表|   
|   
  
33| aplNewFlag|   
|   
| 是否是apl新流程| 是否是apl新流程|   
|   
  
  
**SkuResponse对象说明**

序号| 名称|   
| 字段类型| 描述| 特别说明| 是否需要在采纳接口中回填  
---|---|---|---|---|---|---  
1| skuId|   
| String| sku id|   
|   
  
2| skuUniqueKey|   
| String| skuUniqueKey| isv场景中不用关注|   
  
3| skuUniqueKeyForISV|   
| String| ISV场景下的sku唯一键| ISV场景下的sku唯一键，用于ISV做sku运费模板的匹配，生成逻辑：sku的pv对根据pid进行排序后，进行pid_vid_pid_vid的拼接|   
  
4| skuName|   
| String| sku名称|   
|   
  
5| skuFinalUniqueKey|   
| String| sku唯一key，给前端用的唯一键| isv场景中不用关注|   
  
6| freightId|   
| String| sku运费模板id|   
| 是  
7| skuCargoPrice|   
| String| SKU货值|   
|   
  
8| currencyCode|   
| String| 币种|   
|   
  
9| algoGlobalPrice|   
| String| 算法推荐的global价格|   
|   
  
10| algoGlobalPriceAiFlag|   
| Boolean| 算法推荐的global价格aiFlag|   
|   
  
11| algoGlobalPriceCalculateProcess|   
| String| 算法推荐的global价格|   
|   
  
12| globalPrice|   
| String| global价格|   
|   
  
13| logisticsAttributeDisplay|   
| String| 物流属性展示|   
|   
  
14| logisticsAttribute|   
| List<String>| 物流属性列表，描述SKU的物流特性,例如：普货、液体、电池等|   
| 是  
15| length|   
| String| 长度|   
| 是  
16| width|   
| String| 宽度|   
| 是  
17| height|   
| String| 高度|   
| 是  
18| weight|   
| String| 重量|   
| 是  
19| currentTemplateInValid|   
| Boolean| 当前模版是否无效,TRUE代表InValid 无效|   
|   
  
20| propertyDTOList|   
| List<PropertyDTO>|   
|   
| 是  
21|   
| pid| Long| 属性ID| PropertyDTO对象内的字段| 是  
22|   
| vid| Long| 属性值ID| 是  
23|   
| pText| String| 属性名|   
  
24|   
| vText| String| 属性值|   
  
25|   
| alias| String| 属性值别名|   
  
26| freightTemplateDetailList|   
| List<AgentFreightTemplateDetailDTO>|   
|   
| 是  
27|   
| id| String| 明细唯一标识|   
| 是  
28|   
| deliveryOptionCode| String| 线路code|   
| 是  
29|   
| deliveryOptionName| String| 线路名称|   
|   
  
30|   
| destination| String| 目的地二字码|   
| 是  
31|   
| destinationName| String| 目的地名称|   
|   
  
32|   
| currency| String| 币种|   
|   
  
33|   
| price| String| 零售价|   
| 是  
34|   
| algoPrice| String| 算法零售价结果，只有可区域定价的国家才会有|   
|   
  
35|   
| algoPriceAiFlag| Boolean| 算法零售价AiFlag|   
|   
  
36|   
| algoPriceCalculateProcess| String| 算法零售价计算过程|   
|   
  
37|   
| customType| String| 算法返回的计费类型STANDARD--标准运费FREE_SHIPPING--包邮|   
|   
  
38|   
| customTypeName| String| 计费类型名称|   
|   
  
39|   
| shippingCost| String| 运费成本，即标准运费结果|   
| 是  
40|   
| shippingFee| String| 外漏运费，即通过算法返回的折扣比例计算出来的c端外漏的运费，不含佣金不含税|   
| 是  
41|   
| shippingFeeAiFlag| Boolean| 外漏运费是否aiFlag|   
|   
  
42|   
| reCalculateOverShippingCost| Boolean| 调整浮动比例是否超过物流成本导致调整为物流成本|   
|   
  
43|   
| shippingFeeCalculateProcess| String| 外漏运费计算过程|   
|   
  
44|   
| discountRatio| BigDecimal| 如果customType是标准运费的话，这里可能会有折扣比例，-99到+99之间，有正负之分|   
|   
  
45|   
| discountRatioStr| String| 折扣比例字符串|   
|   
  
46|   
| benchmarkCost| String| 基准值运费成本，即标准运费结果|   
|   
  
47|   
| benchmarkFlag| Boolean| 是否是基准值|   
| 是  
48|   
| benchmarkCountryFlag| Boolean| 是否是基准国家|   
|   
  
49|   
| reachable| Boolean| 是否可达|   
| 是  
50|   
| canReplaceDeliveryCodeList| List<String> | 当前可替换的线路集合|   
|   
  
51|   
| priceReductionReachableFlag| Boolean| 降价可达线路标识|   
| 是  
52|   
| priceReductionReachableRenderStr| String| 降价文案渲染|   
|   
  
53|   
| deliveryLevel| String| 线路等级，可能是apl的等级，可能是gpn的线路等级apl等级：快，中，慢，特慢，OTHERgpn等级：快速，标准，建议，经济，OTHER  
| 5个等级对应的枚举值为：快/快速：FAST；中/标准：MODERATE；慢/建议：SLOW；特慢/经济：SLOWEST；其他/OTHER：OTHER  
| 是  
54|   
| deliveryLevelDisplay| String| 线路等级展示文案|   
|   
  
55|   
| deliveryLevelTip| String| 等级下的tips如USD0-2可使用该线路|   
|   
  
56|   
| aplSort| int| 排序|   
|   
  
57|   
| aplRecommendMinDay| Integer| APL推荐最小天数|   
|   
  
58|   
| aplRecommendMaxDay| Integer| APL推荐最大天数|   
|   
  
**59**| **skuGroupResponse**|   
| **SkuGroupResponse**| **SKU分组信息，及分组内SKU基础信息，不包含运费模板详情**|   
| **是**  
  
  


**SkuGroupResponse对象**

**序号**| **名称**| **字段类型**| **描述**| **特别说明**| **是否需要在采纳接口中回填**  
---|---|---|---|---|---  
**1**| **groupId**| **String**| **分组ID**|   
| **是**  
**2**| **groupName**| **String**| **分组名称或标识**|   
|   
  
**3**| **anchorSkuUniqueKey**| **String**| **锚点SKU唯一键**|   
|   
  
**4**| **skuResponseList**| **List <SkuBaseResponse>**| **分组内sku列表**| **不包含运费模板详情信息****只有sku基础信息**| **是**  
  
**SkuBaseResponse对象**

序号| 名称|   
| 字段类型| 描述| 特别说明| 是否需要在采纳接口中回填  
---|---|---|---|---|---|---  
1| skuId|   
| String| sku id|   
|   
  
2| skuUniqueKey|   
| String| skuUniqueKey| isv场景中不用关注|   
  
3| skuUniqueKeyForISV|   
| String| ISV场景下的sku唯一键| ISV场景下的sku唯一键，用于ISV做sku运费模板的匹配，生成逻辑：sku的pv对根据pid进行排序后，进行pid_vid_pid_vid的拼接|   
  
4| freightId|   
| String| sku运费模板Id|   
|   
  
5| skuFinalUniqueKey|   
| String| sku唯一key，给前端用的唯一键| isv场景中不用关注|   
  
6| skuCargoPrice|   
| String| SKU货值|   
|   
  
7| currencyCode|   
| String| 币种|   
|   
  
8| globalPrice|   
| String| global价格|   
|   
  
9| logisticsAttributeDisplay|   
| String| 物流属性展示|   
|   
  
10| logisticsAttribute|   
| List<String>| 物流属性列表，描述SKU的物流特性,例如：普货、液体、电池等|   
| 是  
11| length|   
| String| 长度|   
| 是  
12| width|   
| String| 宽度|   
| 是  
13| height|   
| String| 高度|   
| 是  
14| weight|   
| String| 重量|   
| 是  
15| propertyDTOList|   
| List<PropertyDTO>|   
|   
| 是  
16|   
| pid| Long| 属性ID| PropertyDTO对象内的字段| 是  
17|   
| vid| Long| 属性值ID| 是  
18|   
| pText| String| 属性名|   
  
19|   
| vText| String| 属性值|   
  
20|   
| alias| String| 属性值别名|   
  
  
  


  1. 入参示例：（这次升级中推荐入参是没有变化的可以不关注）



PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"compressedData": "H4sIAAAAAAAAA+1WTXOiQBD9NRxNMeCIOfJlwsYPSjC1uxeK4IhTQZgdwI3/fscPBBvdaCqHHJJDaux5/Xjd/RqVNENSlAUnNF4WTkFWlj8RAUnVt//FJTbFIQoL4szz/YftHTZQX1JMJIs/jFWtPneRhC3xcY+lgtGZH/MEBssI4XsZqX2sykdcJaCGCpzWw4rgVI+o/LUc0rxoyjhKbDPsDzVP73BTsTGeMcKLjaj4Iuua1nxbDqSgXeEHhsZtXQvzyVsBVMh3CEs2lvoDydCAjvWVeM1qdjYqOSdptDGzOQHJM88Cj4iT7CVMXE4jiMWyfCfLAJ6QNC6WAInauL90fg1suZvMFXSXcC19WSwGRqNcLwpOX8qiWdVhcoqsYCS8s79oNE6YyAx5nJ3rBjrXDZHQchVSdm7vCUd0UU/VcDtnltI/JXkiG5A6Z7tc1JPVztFSwZxFZV5kq6CDOh1UT1wQXu9w6KwPOlxBH3K4epvBW/Bvf39df8N3523+VtDn+Pv+k/zd/ZC/e7f5uwX/9vfX9Tcc6Y3+7l70d1M4WVFzmQnVZlamonCSn5ZdQzmJaZbuJ07T+F18Eb75Gwa70WVJY9F2xQkVEUlDTjODLMM1zbiTLrKzv/kWJCxKTkYhq2mrO5axknkkz4XKVm9D6pMVS8RPxgBpfVnR+ljDGCknS9/YgcINY+IdZAEudzqxZqYf2JbjgxFVyTspWclbZqhyXf3BDnQn8O2RO9R9O3iwx4BLNDeOCbfXgvBMIwez4TCY2oOp7T2e6ShJEiL6WIhk0Y+zzdwvsJGE0au3pIwdh7o5Hen2bHtAnTFtb0H1RiALwi2S0DXhmwnbPr9NaOrO2NEngefrY0ufWpfYdvL+R1YnhEliv7EsJ/NBEsagXYswycn5aQ04IacNaLl6e57OQHqrJ4PppSZVgRlMeYIITwcBZwgCo58gYELEDHIYv0DAhSmWDTmeQOCHC4VB848hqQl16LCFDvxSGbWUPoLAM9wT7wEEfJiiw+L81qAgwoXFmROoFBZnwseav2GDYGAInzJ8hsVVY2h9SxdGmJN39/Zo2jP5Vy1+c8/37xfN+gctHlpwoA8AAA==",

"compressFlag": "true",

"sellerId": 200042360

}

]

  1. 出参示例：（这是对应上面入参示例的出参，可以只关注变化的部分）



内容较大，暂时置空

  


#### 3.2.2.2 AI运费模版采纳

  1. 接口路径：aliexpress.freight.redefining.createFreightTemplate
  2. **入参变化：红色代表有变化的字段**



序号| 字段名称| 字段类型| 是否必填| 描述| 特别说明  
---|---|---|---|---|---  
1| sellerId| Number| 是| 商家ID|   
  
2| itemId| String| 是| 商品ID|   
  
3| freightId| String|   
| 商品维度运费模版ID|   
  
4| itemTagSet| String|   
| 商品维度数字标| 由Set<Long>格式对象转成JSONString传输  
5| taxType| String|   
（商品编辑/发布场景必传）| 税类型|   
  
6| currency| String|   
| 币种|   
  
7| baseShippingCountries| String| 是| 基础运费国家| 多个国家之间通过逗号分割，从偏好接口的返回里取  
8| freeShippingCountries| String| 是| 包邮国家| 多个国家之间通过逗号分割，从偏好接口的返回里取  
9| itemBlackShippingCountries| String| 是| 黑名单国家| 多个国家之间通过逗号分割，从偏好接口的返回里取  
10| regionalPricingCountries| String| 是| 区域定价国家| 多个国家之间通过逗号分割，从推荐接口的返回里取  
11| scenarioBehaviorInfoDTO| String|   
| 场景行为信息数据传输对象，包含当前场景信息、商家操作类型以及操作详情等上下文信息| 具体对象结构见下面scenarioBehaviorInfoDTO的结构说明，组装好数据后转成JSONString传输。不需要直接传入，放在compressedData中传输。采纳的场景分两种：1.商品编辑/发布页的采纳2.巡检任务的采纳  
**12**| **skuRequestList**| **String**|   
| **sku信息，CreateFreightSkuRequest对象的list。 List <CreateFreightSkuRequest>****分组锚点SKU及对应分组的运费模板详情**| **具体对象结构见下面CreateFreightSkuRequest的结构说明，组装好数据后转成JSONString传输。不需要直接传入，放在compressedData中传输**  
13| deliveryVersionMap| String|   
| 线路价卡版本| 从推荐接口出参获取由Map<String, String>对象转成JSONString传输不需要直接传入，放在compressedData中传输  
14| confirmRateCardDeliveryList| String|   
| 需要确认价卡的线路| 从创建接口的回参needConfirmRateCardDeliveryList获取。代表当前采纳的结果中部分3PL线路需要商家确认价卡，ISV链路中需要将该信息提示给商家，并由商家确认后，再次调用采纳接口。由List<String>对象转成JSONString传输不需要直接传入，放在compressedData中传输  
15| compressFlag| String| 是| 是否压缩，isv场景要求必须压缩| 写死传"true"  
16| compressedData| String| 是| 压缩后的数据 ，压缩的字段： 1.scenarioBehaviorInfoDTO（必传） **2.skuRequestList （必传）** 3.deliveryVersionMap（必传）4.confirmRateCardDeliveryList（非必传）  
| 压缩算法：URL编码->Gzip压缩->Base64压缩算法：URL编码->Gzip压缩->Base64  
  
  
###### CreateFreightSkuRequest对象说明

序号| 字段名称|   
| 字段类型| 是否必填| 描述| 特别说明  
---|---|---|---|---|---|---  
1| freightId|   
| String| 是| sku运费模板id| 推荐接口获取  
2| propertyDTOList|   
| List<PropertyDTO>| 是| 销售属性list| 推荐接口获取  
3|   
| pid| Long| 是| 属性ID| PropertyDTO对象内的字段  
4|   
| vid| Long| 是| 属性值ID  
5|   
| pText| String|   
| 属性名  
6|   
| vText| String|   
| 属性值  
7|   
| alias| String|   
| 属性值别名  
8| logisticsAttribute|   
| List<String>| 是| 物流属性列表，描述SKU的物流特性| 推荐接口获取  
9| length|   
| String| 是| 长度，单位：厘米(cm)| 推荐接口获取  
10| width|   
| String| 是| 宽度，单位：厘米(cm)| 推荐接口获取  
11| height|   
| String| 是| 高度，单位：厘米(cm)| 推荐接口获取  
12| weight|   
| String| 是| 重量，单位：千克(kg)| 推荐接口获取  
13| skuTags|   
| Set<Long>| 是| 商品维度数字标|   
  
14| detailRequestList|   
| List<UpdateFreightTemplateDetailRequest>| 是| 模版详情| 推荐接口获取  
15|   
| id| String| 是| 明细唯一标识| UpdateFreightTemplateDetailRequest对象内的字段。都可以通过推荐接口的返回获取。  
16|   
| deliveryOptionCode| String| 是| 线路code  
17|   
| destination| String| 是| 目的地二字码  
18|   
| shippingCost| BigDecimal| 是| 运费成本，即标准运费结果  
19|   
| shippingFee| BigDecimal| 是| 外漏运费，即通过算法返回的折扣比例计算出来的c端外漏的运费，不含佣金不含税  
20|   
| price| BigDecimal| 是| 零售价  
21|   
| benchmarkFlag| Boolean| 是| 是否是基准值  
22|   
| reachable| Boolean| 是| 是否可达  
23|   
| priceReductionReachableFlag| Boolean| 是| 降价可达标识  
24|   
| deliveryLevel| String| 是| 线路等级   
25| skuGroupRequest|   
| SkuGroupRequest| 是| sku分组信息  
  
###### skuGroupRequest对象说明

序号| 字段名称|   
| 字段类型| 是否必填| 描述| 特别说明  
---|---|---|---|---|---|---  
1| groupId|   
| String| 是| 分组id|   
  
2| groupName|   
| String| 是| 分组名称|   
  
3| anchorSkuUniqueKey|   
| String| 是| 锚点SKU|   
  
4| skuList|   
| List<SkuBaseRequest>| 是| 分组内SKU基础信息|   
  
  
  


###### SkuBaseRequest对象说明

序号| 字段名称|   
| 字段类型| 是否必填| 描述| 特别说明  
---|---|---|---|---|---|---  
1| skuFinalUniqueKey|   
| String| 是|   
|   
  
2| propertyDTOList|   
| List<PropertyDTO> | 是|   
|   
  
  
  1. 入参示例：



PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"regionalPricingCountries": "",

"compressedData": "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",

"allExposedFlag": null,

"itemTagSet": "[526666,1837018,1098872,2022549,299658,648839,382058,1997553,1517927,2006319,526940,1961321,381904,1966891,273138,111478,2000201,1976582,1998022,339135,1961383,1976581,1998021]",

"pageSize": null,

"language": null,

"compressFlag": "true",

"channelSellerId": null,

"current": null,

"isvFlag": null,

"sellerId": 200042360,

"freightId": "50176520003",

"currency": "USD",

"class": "com.aliexpress.global.merchant.freight.model.web.request.CreateFreightTemplateRequest",

"taxType": "4pl",

"freeShippingCountries": "RU,ES,FR,BR,US,KR,SA,IL,MX,CL,UA,BY,PL,DE,UK,JP,IT,NL,CA,AU,ID,MY,PH,VN,SG,TH,AE,TR,BE,PT,CO,MA,CH,CZ,NZ,LT,LV,SK",

"requestType": null,

"confirmRateCardDeliveryList": null,

"itemId": "1005011590138530",

"accountId": null,

"baseShippingCountries": "RU",

"scenarioBehaviorInfoDTO": null,

"skuRequestList": null,

"itemBlackShippingCountries": "BR",

"deliveryVersionMap": "{\"CAINIAO_STANDARD\":\"202605141778748532488\",\"FEDEX\":\"202602041770210495909\",\"CAINIAO_STANDARD_SG_AIR\":\"202601141768373574554\",\"CAINIAO_PREMIUM\":\"202605211779334544424\",\"DHL\":\"202605081778240009046\",\"UPSE\":\"202602041770210495960\"}"

}

]

  1. 出参示例



PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"data": {

"itemId": "1005011590138530",

"needConfirmRateCardDeliveryList": null,

"freightId": "50176520029",

"skuResponseList": [

{

"skuFinalUniqueKey": "0_200012118",

"freightId": 50176520030,

"class": "com.aliexpress.global.merchant.freight.model.web.response.CreateFreightTemplateResponse$SkuFreightResponse",

"skuUniqueKeyForISV": "0_200012118"

},

{

"skuFinalUniqueKey": "0_200012121",

"freightId": 50176520030,

"class": "com.aliexpress.global.merchant.freight.model.web.response.CreateFreightTemplateResponse$SkuFreightResponse",

"skuUniqueKeyForISV": "0_200012121"

},

{

"skuFinalUniqueKey": "0_200012124",

"freightId": 50176520030,

"class": "com.aliexpress.global.merchant.freight.model.web.response.CreateFreightTemplateResponse$SkuFreightResponse",

"skuUniqueKeyForISV": "0_200012124"

}

],

"class": "com.aliexpress.global.merchant.freight.model.web.response.CreateFreightTemplateResponse",

"freightName": "智能运费模板_商品1005011590138530_1780278682383"

},

"success": true,

"errorCode": null,

"error": null,

"type": null,

"class": "com.aliexpress.global.dada.result.DadaResponse"

}

#### 3.2.2.4 AI运费模版运费更新

接口名：aliexpress.product.freight.price.save

更新内容 ：之前的逻辑是入参是SKU 的运费模板 ID 和对应设置的运费，然后没有返回值，本次新增逻辑更新的时候需要把对应每个模板绑定的 SKU 的唯一 Key 传入，返回结果会新增 SKU 和运费模板 ID 的关联关系，一句话总结就是运费更新成功后运费模板ID会变，需要用新返回的模板 ID 作为SKU 的模板 ID。

  1. 入参：增加字段sku_unique_key 标识 SKU 的唯一 Key，可以是 SKUID 或者其他唯一字段，用于标识唯一的 SKU。
  2. 


PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"postage_id": 12321,

"sku_list" :[{

"sku_unique_key" : 123,

"postage_id" : 456,

"suggest_country_list": 运费信息

}]

}

  1. 出参：增加sku_freight_mapping_list标识新的sku唯一 key 和新的模板 ID 的映射关系。



PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"sku_freight_mapping_list": {

"123" : 456

}

}

---

## 中文原文

# 1、业务背景和价值

  1. 业务痛点：
  2. 商家反馈相同sku属性的ai模版存在重复操作配置，对多sku并不友好；
  3. 因系统性能限制，目前AI模版一个item仅支持50个sku以内的设置；
  4. 价值：
  5. 为提升AI运费模版渗透率，推进isv AI模版对接，已有功能只支持单个sku编辑确认，经分析pop有80+%的sku属性一致，绝大部分商品可支持批量操作；
  6. 只要sku属性：包装尺寸、重量、特殊商品类型（普/特/敏等）、货值如果都一致，即可定义“单商品相同SKU”，AI运费模版对此类sku进行聚合分组



![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1782716108586__16rX.png)

# 2、时间节奏

2.1、项目范围：POP

2.2、AE卖家工作台上线时间：0615-0630

2.3、ISV灰测逻辑：

  1. 加白测试：ISV需要提供愿意配合的真实商家cnid给到平台技术进行加白，加白后才能进行功能测试



2.4、上线时间（ISV可以正式调用的时间）：功能已满足可以调用

2.5、期望isv开发完成时间：

  1. 7月30日



2.6、ISV不改造对商家的具体影响：

  1. 运费模版商家后台不一致，影响发品。
  2. 同时支持老运费模版和AI运费模版，由商家和ISV自行选择使用。



# 3.API及改动点

## 3.1 改动点对应商家端Demo

**关键节点及改动**| **WEB端示例**| **ISV链路依赖的API**  
---|---|---  
1、AI运费模板推荐第二步-AI运费模板推荐2、由by SKU维度推荐改为by SKU分组推荐3、SKU分组因子：长宽高、重量、物流属性、货值、global价、非半托管区域零售价| ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1782716120919__AWVn.png)  
| SKU维度AI运费模板推荐生成API（场景一、二）aliexpress.freight.redefining.recommendFreightTemplate  
1、AI运费模板推荐第四步-价格诊断(这一步非必须)2、若涉及运费更新，那么SKU对应的AI运费模板也可能存在变化，需要更新第二步返回的映射关系（SKU和AI运费模板的映射关系）| ![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_3_1782716134482__jAh5.png)  
| aliexpress.product.freight.price.save  
  
  


## 3.2 API介绍

### 3.2.1 整体介绍

**序号**| **分类**| **API名称**| **path**| **改动点**  
---|---|---|---|---  
1| 运费| 查询是否在ISV灰度范围内| aliexpress.freight.redefining.queryInIsvGray| **无改动**  
2| AI运费模版商家偏好信息查询| aliexpress.freight.redefining.querySellerIntention| **无改动**  
3| SKU维度AI运费模板推荐生成| aliexpress.freight.redefining.recommendFreightTemplate| 入参：无改动出参：新增分组信息，前端需要根据SKU分组展示推荐结果  
4| AI运费模板采纳| aliexpress.freight.redefining.createFreightTemplate| 入参：新增分组信息，出参：无改动  
5| 商品| AI运费模板运费更新| aliexpress.product.freight.price.save| 入参：增加字段sku_unique_key 标识 SKU 的唯一 Key，可以是 SKUID 或者其他唯一字段，用于标识唯一的 SKU。出参：增加sku_freight_mapping_list标识新的sku唯一 key 和新的模板 ID 的映射关系。  
  
  


### 3.2.2 API详细介绍

#### 3.2.2.1 AI运费模版推荐

  1. 接口路径：aliexpress.freight.redefining.recommendFreightTemplate
  2. **出参变化：红色代表有变化的字段**



序号| 名称|   
|   
| 字段类型| 描述| 特别说明| 是否需要在采纳接口中回填  
---|---|---|---|---|---|---|---  
1| itemId|   
|   
| Long| 商品id|   
| 是  
2| freightId|   
|   
| String| item运费模板id|   
| 是  
3| regionalPricingCountries|   
|   
| Set<String>| 可区域定价国家|   
| 是  
4| semiChoiceCountries|   
|   
| Set<String>| 当前商品选择的半托管国家列表,表示在哪些国家采用半托管模式进行物流配送|   
|   
  
5| benefitContext|   
|   
| String| 利益点上下文信息|   
|   
  
6| cateIds|   
|   
| List<String>| 商品类目ID列表，表示商品所属的类目层级路径,从一级类目到叶子类目的完整路径|   
|   
  
7| isBlockEditByItem|   
|   
| Boolean| 商品是否禁编|   
|   
  
8| currencyTransformTag|   
|   
| Boolean| 币种转换标识|   
|   
  
9| sellerIntentionDTO|   
|   
| SellerIntentionDTO| 商家偏好信息| 不一定会有返回，最好重新查询|   
  
10|   
| globalBlackShippingCountry|   
| List<String>| 一键屏蔽国家列表| sellerIntentionDTO对象内的字段|   
  
11|   
| globalPreferDeliveryOption|   
| List<String>| 偏好物流解决方案列表|   
  
12|   
| globalBlackDeliveryOption|   
| List<String>| 解决方案黑名单|   
  
13|   
| currentFreeShippingCountries|   
| List<String>| 包邮国家列表|   
  
14|   
| currentBaseShippingCountry|   
| List<String>| 物流成本计算的基准国家列表|   
  
15|   
| currentBlackShippingCountry|   
| List<String>| 当前的不发货国家|   
  
16| popupBenefitRenderDTO|   
|   
| PopupBenefitRenderDTO| 利益点渲染信息|   
|   
  
17|   
| strategyTextList|   
| List<String>| 策略文案列表| PopupBenefitRenderDTO对象内的字段|   
  
18|   
| resultTextList|   
| List<String>| 结果文案列表|   
  
23|   
| aiSummaryText|   
| String| ai小结文案|   
  
19|   
| indicatorTextList|   
| List<IndicatorText>| 指标文案列表，子模型的list|   
  
20|   
|   
| indexName| String| 指标名称| IndicatorText对象内的字段|   
  
21|   
|   
| indexValue| String| 指标值|   
  
22|   
|   
| subIndexHover| String| 子指标说明|   
  
24| deliveryOptionInfoList|   
|   
| List<DeliveryOptionInfo>| 线路信息|   
| 是  
25|   
| deliveryOption|   
| String| 线路编码| DeliveryOptionInfo对象内的字段| 是  
26|   
| deliveryOptionName|   
| String| 线路名称| 是  
27| destinations|   
|   
| List<Destination>| 国家信息|   
| 是  
28|   
| code|   
| String| 国家编码| Destination对象内的字段| 是  
29|   
| name|   
| String| 国家名称| 是  
**30**| **skuResponseList**|   
|   
| **List <SkuResponse>**| **sku列表**| **新版本该字段只放SKU分组锚点SKU的信息及运费模板详情的信息****分组内其他SKU的基础信息，参考SkuResponse模型新增字段skuGroupResponse**  
| **是**  
32| deliveryVersionMap|   
|   
| Map<String,String>| 线路价卡版本|   
| 是  
32| aplCountryList|   
|   
| apl国家列表| apl国家列表|   
|   
  
33| aplNewFlag|   
|   
| 是否是apl新流程| 是否是apl新流程|   
|   
  
  
**SkuResponse对象说明**

序号| 名称|   
| 字段类型| 描述| 特别说明| 是否需要在采纳接口中回填  
---|---|---|---|---|---|---  
1| skuId|   
| String| sku id|   
|   
  
2| skuUniqueKey|   
| String| skuUniqueKey| isv场景中不用关注|   
  
3| skuUniqueKeyForISV|   
| String| ISV场景下的sku唯一键| ISV场景下的sku唯一键，用于ISV做sku运费模板的匹配，生成逻辑：sku的pv对根据pid进行排序后，进行pid_vid_pid_vid的拼接|   
  
4| skuName|   
| String| sku名称|   
|   
  
5| skuFinalUniqueKey|   
| String| sku唯一key，给前端用的唯一键| isv场景中不用关注|   
  
6| freightId|   
| String| sku运费模板id|   
| 是  
7| skuCargoPrice|   
| String| SKU货值|   
|   
  
8| currencyCode|   
| String| 币种|   
|   
  
9| algoGlobalPrice|   
| String| 算法推荐的global价格|   
|   
  
10| algoGlobalPriceAiFlag|   
| Boolean| 算法推荐的global价格aiFlag|   
|   
  
11| algoGlobalPriceCalculateProcess|   
| String| 算法推荐的global价格|   
|   
  
12| globalPrice|   
| String| global价格|   
|   
  
13| logisticsAttributeDisplay|   
| String| 物流属性展示|   
|   
  
14| logisticsAttribute|   
| List<String>| 物流属性列表，描述SKU的物流特性,例如：普货、液体、电池等|   
| 是  
15| length|   
| String| 长度|   
| 是  
16| width|   
| String| 宽度|   
| 是  
17| height|   
| String| 高度|   
| 是  
18| weight|   
| String| 重量|   
| 是  
19| currentTemplateInValid|   
| Boolean| 当前模版是否无效,TRUE代表InValid 无效|   
|   
  
20| propertyDTOList|   
| List<PropertyDTO>|   
|   
| 是  
21|   
| pid| Long| 属性ID| PropertyDTO对象内的字段| 是  
22|   
| vid| Long| 属性值ID| 是  
23|   
| pText| String| 属性名|   
  
24|   
| vText| String| 属性值|   
  
25|   
| alias| String| 属性值别名|   
  
26| freightTemplateDetailList|   
| List<AgentFreightTemplateDetailDTO>|   
|   
| 是  
27|   
| id| String| 明细唯一标识|   
| 是  
28|   
| deliveryOptionCode| String| 线路code|   
| 是  
29|   
| deliveryOptionName| String| 线路名称|   
|   
  
30|   
| destination| String| 目的地二字码|   
| 是  
31|   
| destinationName| String| 目的地名称|   
|   
  
32|   
| currency| String| 币种|   
|   
  
33|   
| price| String| 零售价|   
| 是  
34|   
| algoPrice| String| 算法零售价结果，只有可区域定价的国家才会有|   
|   
  
35|   
| algoPriceAiFlag| Boolean| 算法零售价AiFlag|   
|   
  
36|   
| algoPriceCalculateProcess| String| 算法零售价计算过程|   
|   
  
37|   
| customType| String| 算法返回的计费类型STANDARD--标准运费FREE_SHIPPING--包邮|   
|   
  
38|   
| customTypeName| String| 计费类型名称|   
|   
  
39|   
| shippingCost| String| 运费成本，即标准运费结果|   
| 是  
40|   
| shippingFee| String| 外漏运费，即通过算法返回的折扣比例计算出来的c端外漏的运费，不含佣金不含税|   
| 是  
41|   
| shippingFeeAiFlag| Boolean| 外漏运费是否aiFlag|   
|   
  
42|   
| reCalculateOverShippingCost| Boolean| 调整浮动比例是否超过物流成本导致调整为物流成本|   
|   
  
43|   
| shippingFeeCalculateProcess| String| 外漏运费计算过程|   
|   
  
44|   
| discountRatio| BigDecimal| 如果customType是标准运费的话，这里可能会有折扣比例，-99到+99之间，有正负之分|   
|   
  
45|   
| discountRatioStr| String| 折扣比例字符串|   
|   
  
46|   
| benchmarkCost| String| 基准值运费成本，即标准运费结果|   
|   
  
47|   
| benchmarkFlag| Boolean| 是否是基准值|   
| 是  
48|   
| benchmarkCountryFlag| Boolean| 是否是基准国家|   
|   
  
49|   
| reachable| Boolean| 是否可达|   
| 是  
50|   
| canReplaceDeliveryCodeList| List<String> | 当前可替换的线路集合|   
|   
  
51|   
| priceReductionReachableFlag| Boolean| 降价可达线路标识|   
| 是  
52|   
| priceReductionReachableRenderStr| String| 降价文案渲染|   
|   
  
53|   
| deliveryLevel| String| 线路等级，可能是apl的等级，可能是gpn的线路等级apl等级：快，中，慢，特慢，OTHERgpn等级：快速，标准，建议，经济，OTHER  
| 5个等级对应的枚举值为：快/快速：FAST；中/标准：MODERATE；慢/建议：SLOW；特慢/经济：SLOWEST；其他/OTHER：OTHER  
| 是  
54|   
| deliveryLevelDisplay| String| 线路等级展示文案|   
|   
  
55|   
| deliveryLevelTip| String| 等级下的tips如USD0-2可使用该线路|   
|   
  
56|   
| aplSort| int| 排序|   
|   
  
57|   
| aplRecommendMinDay| Integer| APL推荐最小天数|   
|   
  
58|   
| aplRecommendMaxDay| Integer| APL推荐最大天数|   
|   
  
**59**| **skuGroupResponse**|   
| **SkuGroupResponse**| **SKU分组信息，及分组内SKU基础信息，不包含运费模板详情**|   
| **是**  
  
  


**SkuGroupResponse对象**

**序号**| **名称**| **字段类型**| **描述**| **特别说明**| **是否需要在采纳接口中回填**  
---|---|---|---|---|---  
**1**| **groupId**| **String**| **分组ID**|   
| **是**  
**2**| **groupName**| **String**| **分组名称或标识**|   
|   
  
**3**| **anchorSkuUniqueKey**| **String**| **锚点SKU唯一键**|   
|   
  
**4**| **skuResponseList**| **List <SkuBaseResponse>**| **分组内sku列表**| **不包含运费模板详情信息****只有sku基础信息**| **是**  
  
**SkuBaseResponse对象**

序号| 名称|   
| 字段类型| 描述| 特别说明| 是否需要在采纳接口中回填  
---|---|---|---|---|---|---  
1| skuId|   
| String| sku id|   
|   
  
2| skuUniqueKey|   
| String| skuUniqueKey| isv场景中不用关注|   
  
3| skuUniqueKeyForISV|   
| String| ISV场景下的sku唯一键| ISV场景下的sku唯一键，用于ISV做sku运费模板的匹配，生成逻辑：sku的pv对根据pid进行排序后，进行pid_vid_pid_vid的拼接|   
  
4| freightId|   
| String| sku运费模板Id|   
|   
  
5| skuFinalUniqueKey|   
| String| sku唯一key，给前端用的唯一键| isv场景中不用关注|   
  
6| skuCargoPrice|   
| String| SKU货值|   
|   
  
7| currencyCode|   
| String| 币种|   
|   
  
8| globalPrice|   
| String| global价格|   
|   
  
9| logisticsAttributeDisplay|   
| String| 物流属性展示|   
|   
  
10| logisticsAttribute|   
| List<String>| 物流属性列表，描述SKU的物流特性,例如：普货、液体、电池等|   
| 是  
11| length|   
| String| 长度|   
| 是  
12| width|   
| String| 宽度|   
| 是  
13| height|   
| String| 高度|   
| 是  
14| weight|   
| String| 重量|   
| 是  
15| propertyDTOList|   
| List<PropertyDTO>|   
|   
| 是  
16|   
| pid| Long| 属性ID| PropertyDTO对象内的字段| 是  
17|   
| vid| Long| 属性值ID| 是  
18|   
| pText| String| 属性名|   
  
19|   
| vText| String| 属性值|   
  
20|   
| alias| String| 属性值别名|   
  
  
  


  1. 入参示例：（这次升级中推荐入参是没有变化的可以不关注）



PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"compressedData": "H4sIAAAAAAAAA+1WTXOiQBD9NRxNMeCIOfJlwsYPSjC1uxeK4IhTQZgdwI3/fscPBBvdaCqHHJJDaux5/Xjd/RqVNENSlAUnNF4WTkFWlj8RAUnVt//FJTbFIQoL4szz/YftHTZQX1JMJIs/jFWtPneRhC3xcY+lgtGZH/MEBssI4XsZqX2sykdcJaCGCpzWw4rgVI+o/LUc0rxoyjhKbDPsDzVP73BTsTGeMcKLjaj4Iuua1nxbDqSgXeEHhsZtXQvzyVsBVMh3CEs2lvoDydCAjvWVeM1qdjYqOSdptDGzOQHJM88Cj4iT7CVMXE4jiMWyfCfLAJ6QNC6WAInauL90fg1suZvMFXSXcC19WSwGRqNcLwpOX8qiWdVhcoqsYCS8s79oNE6YyAx5nJ3rBjrXDZHQchVSdm7vCUd0UU/VcDtnltI/JXkiG5A6Z7tc1JPVztFSwZxFZV5kq6CDOh1UT1wQXu9w6KwPOlxBH3K4epvBW/Bvf39df8N3523+VtDn+Pv+k/zd/ZC/e7f5uwX/9vfX9Tcc6Y3+7l70d1M4WVFzmQnVZlamonCSn5ZdQzmJaZbuJ07T+F18Eb75Gwa70WVJY9F2xQkVEUlDTjODLMM1zbiTLrKzv/kWJCxKTkYhq2mrO5axknkkz4XKVm9D6pMVS8RPxgBpfVnR+ljDGCknS9/YgcINY+IdZAEudzqxZqYf2JbjgxFVyTspWclbZqhyXf3BDnQn8O2RO9R9O3iwx4BLNDeOCbfXgvBMIwez4TCY2oOp7T2e6ShJEiL6WIhk0Y+zzdwvsJGE0au3pIwdh7o5Hen2bHtAnTFtb0H1RiALwi2S0DXhmwnbPr9NaOrO2NEngefrY0ufWpfYdvL+R1YnhEliv7EsJ/NBEsagXYswycn5aQ04IacNaLl6e57OQHqrJ4PppSZVgRlMeYIITwcBZwgCo58gYELEDHIYv0DAhSmWDTmeQOCHC4VB848hqQl16LCFDvxSGbWUPoLAM9wT7wEEfJiiw+L81qAgwoXFmROoFBZnwseav2GDYGAInzJ8hsVVY2h9SxdGmJN39/Zo2jP5Vy1+c8/37xfN+gctHlpwoA8AAA==",

"compressFlag": "true",

"sellerId": 200042360

}

]

  1. 出参示例：（这是对应上面入参示例的出参，可以只关注变化的部分）
  2. 出参内容较多，此处贴的钉钉文档，有需要联系AE小二开通查看权限



https://alidocs.dingtalk.com/i/nodes/vy20BglGWOdd4wd6igr4rj0PVA7depqY?utm_scene=person_space

  


#### 3.2.2.2 AI运费模版采纳

  1. 接口路径：aliexpress.freight.redefining.createFreightTemplate
  2. **入参变化：红色代表有变化的字段**



序号| 字段名称| 字段类型| 是否必填| 描述| 特别说明  
---|---|---|---|---|---  
1| sellerId| Number| 是| 商家ID|   
  
2| itemId| String| 是| 商品ID|   
  
3| freightId| String|   
| 商品维度运费模版ID|   
  
4| itemTagSet| String|   
| 商品维度数字标| 由Set<Long>格式对象转成JSONString传输  
5| taxType| String|   
（商品编辑/发布场景必传）| 税类型|   
  
6| currency| String|   
| 币种|   
  
7| baseShippingCountries| String| 是| 基础运费国家| 多个国家之间通过逗号分割，从偏好接口的返回里取  
8| freeShippingCountries| String| 是| 包邮国家| 多个国家之间通过逗号分割，从偏好接口的返回里取  
9| itemBlackShippingCountries| String| 是| 黑名单国家| 多个国家之间通过逗号分割，从偏好接口的返回里取  
10| regionalPricingCountries| String| 是| 区域定价国家| 多个国家之间通过逗号分割，从推荐接口的返回里取  
11| scenarioBehaviorInfoDTO| String|   
| 场景行为信息数据传输对象，包含当前场景信息、商家操作类型以及操作详情等上下文信息| 具体对象结构见下面scenarioBehaviorInfoDTO的结构说明，组装好数据后转成JSONString传输。不需要直接传入，放在compressedData中传输。采纳的场景分两种：1.商品编辑/发布页的采纳2.巡检任务的采纳  
**12**| **skuRequestList**| **String**|   
| **sku信息，CreateFreightSkuRequest对象的list。 List <CreateFreightSkuRequest>****分组锚点SKU及对应分组的运费模板详情**| **具体对象结构见下面CreateFreightSkuRequest的结构说明，组装好数据后转成JSONString传输。不需要直接传入，放在compressedData中传输**  
13| deliveryVersionMap| String|   
| 线路价卡版本| 从推荐接口出参获取由Map<String, String>对象转成JSONString传输不需要直接传入，放在compressedData中传输  
14| confirmRateCardDeliveryList| String|   
| 需要确认价卡的线路| 从创建接口的回参needConfirmRateCardDeliveryList获取。代表当前采纳的结果中部分3PL线路需要商家确认价卡，ISV链路中需要将该信息提示给商家，并由商家确认后，再次调用采纳接口。由List<String>对象转成JSONString传输不需要直接传入，放在compressedData中传输  
15| compressFlag| String| 是| 是否压缩，isv场景要求必须压缩| 写死传"true"  
16| compressedData| String| 是| 压缩后的数据 ，压缩的字段： 1.scenarioBehaviorInfoDTO（必传） **2.skuRequestList （必传）** 3.deliveryVersionMap（必传）4.confirmRateCardDeliveryList（非必传）  
| 压缩算法：URL编码->Gzip压缩->Base64压缩算法：URL编码->Gzip压缩->Base64  
  
  
###### CreateFreightSkuRequest对象说明

序号| 字段名称|   
| 字段类型| 是否必填| 描述| 特别说明  
---|---|---|---|---|---|---  
1| freightId|   
| String| 是| sku运费模板id| 推荐接口获取  
2| propertyDTOList|   
| List<PropertyDTO>| 是| 销售属性list| 推荐接口获取  
3|   
| pid| Long| 是| 属性ID| PropertyDTO对象内的字段  
4|   
| vid| Long| 是| 属性值ID  
5|   
| pText| String|   
| 属性名  
6|   
| vText| String|   
| 属性值  
7|   
| alias| String|   
| 属性值别名  
8| logisticsAttribute|   
| List<String>| 是| 物流属性列表，描述SKU的物流特性| 推荐接口获取  
9| length|   
| String| 是| 长度，单位：厘米(cm)| 推荐接口获取  
10| width|   
| String| 是| 宽度，单位：厘米(cm)| 推荐接口获取  
11| height|   
| String| 是| 高度，单位：厘米(cm)| 推荐接口获取  
12| weight|   
| String| 是| 重量，单位：千克(kg)| 推荐接口获取  
13| skuTags|   
| Set<Long>| 是| 商品维度数字标|   
  
14| detailRequestList|   
| List<UpdateFreightTemplateDetailRequest>| 是| 模版详情| 推荐接口获取  
15|   
| id| String| 是| 明细唯一标识| UpdateFreightTemplateDetailRequest对象内的字段。都可以通过推荐接口的返回获取。  
16|   
| deliveryOptionCode| String| 是| 线路code  
17|   
| destination| String| 是| 目的地二字码  
18|   
| shippingCost| BigDecimal| 是| 运费成本，即标准运费结果  
19|   
| shippingFee| BigDecimal| 是| 外漏运费，即通过算法返回的折扣比例计算出来的c端外漏的运费，不含佣金不含税  
20|   
| price| BigDecimal| 是| 零售价  
21|   
| benchmarkFlag| Boolean| 是| 是否是基准值  
22|   
| reachable| Boolean| 是| 是否可达  
23|   
| priceReductionReachableFlag| Boolean| 是| 降价可达标识  
24|   
| deliveryLevel| String| 是| 线路等级   
25| skuGroupRequest|   
| SkuGroupRequest| 是| sku分组信息  
  
###### skuGroupRequest对象说明

序号| 字段名称|   
| 字段类型| 是否必填| 描述| 特别说明  
---|---|---|---|---|---|---  
1| groupId|   
| String| 是| 分组id|   
  
2| groupName|   
| String| 是| 分组名称|   
  
3| anchorSkuUniqueKey|   
| String| 是| 锚点SKU|   
  
4| skuList|   
| List<SkuBaseRequest>| 是| 分组内SKU基础信息|   
  
  
  


###### SkuBaseRequest对象说明

序号| 字段名称|   
| 字段类型| 是否必填| 描述| 特别说明  
---|---|---|---|---|---|---  
1| skuFinalUniqueKey|   
| String| 是|   
|   
  
2| propertyDTOList|   
| List<PropertyDTO> | 是|   
|   
  
  
  1. 入参示例：



PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

[

{

"regionalPricingCountries": "",

"compressedData": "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",

"allExposedFlag": null,

"itemTagSet": "[526666,1837018,1098872,2022549,299658,648839,382058,1997553,1517927,2006319,526940,1961321,381904,1966891,273138,111478,2000201,1976582,1998022,339135,1961383,1976581,1998021]",

"pageSize": null,

"language": null,

"compressFlag": "true",

"channelSellerId": null,

"current": null,

"isvFlag": null,

"sellerId": 200042360,

"freightId": "50176520003",

"currency": "USD",

"class": "com.aliexpress.global.merchant.freight.model.web.request.CreateFreightTemplateRequest",

"taxType": "4pl",

"freeShippingCountries": "RU,ES,FR,BR,US,KR,SA,IL,MX,CL,UA,BY,PL,DE,UK,JP,IT,NL,CA,AU,ID,MY,PH,VN,SG,TH,AE,TR,BE,PT,CO,MA,CH,CZ,NZ,LT,LV,SK",

"requestType": null,

"confirmRateCardDeliveryList": null,

"itemId": "1005011590138530",

"accountId": null,

"baseShippingCountries": "RU",

"scenarioBehaviorInfoDTO": null,

"skuRequestList": null,

"itemBlackShippingCountries": "BR",

"deliveryVersionMap": "{\"CAINIAO_STANDARD\":\"202605141778748532488\",\"FEDEX\":\"202602041770210495909\",\"CAINIAO_STANDARD_SG_AIR\":\"202601141768373574554\",\"CAINIAO_PREMIUM\":\"202605211779334544424\",\"DHL\":\"202605081778240009046\",\"UPSE\":\"202602041770210495960\"}"

}

]

  1. 出参示例



PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"data": {

"itemId": "1005011590138530",

"needConfirmRateCardDeliveryList": null,

"freightId": "50176520029",

"skuResponseList": [

{

"skuFinalUniqueKey": "0_200012118",

"freightId": 50176520030,

"class": "com.aliexpress.global.merchant.freight.model.web.response.CreateFreightTemplateResponse$SkuFreightResponse",

"skuUniqueKeyForISV": "0_200012118"

},

{

"skuFinalUniqueKey": "0_200012121",

"freightId": 50176520030,

"class": "com.aliexpress.global.merchant.freight.model.web.response.CreateFreightTemplateResponse$SkuFreightResponse",

"skuUniqueKeyForISV": "0_200012121"

},

{

"skuFinalUniqueKey": "0_200012124",

"freightId": 50176520030,

"class": "com.aliexpress.global.merchant.freight.model.web.response.CreateFreightTemplateResponse$SkuFreightResponse",

"skuUniqueKeyForISV": "0_200012124"

}

],

"class": "com.aliexpress.global.merchant.freight.model.web.response.CreateFreightTemplateResponse",

"freightName": "智能运费模板_商品1005011590138530_1780278682383"

},

"success": true,

"errorCode": null,

"error": null,

"type": null,

"class": "com.aliexpress.global.dada.result.DadaResponse"

}

#### 3.2.2.4 AI运费模版运费更新

接口名：aliexpress.product.freight.price.save

更新内容 ：之前的逻辑是入参是SKU 的运费模板 ID 和对应设置的运费，然后没有返回值，本次新增逻辑更新的时候需要把对应每个模板绑定的 SKU 的唯一 Key 传入，返回结果会新增 SKU 和运费模板 ID 的关联关系，一句话总结就是运费更新成功后运费模板ID会变，需要用新返回的模板 ID 作为SKU 的模板 ID。

  1. 入参：增加字段sku_unique_key 标识 SKU 的唯一 Key，可以是 SKUID 或者其他唯一字段，用于标识唯一的 SKU。
  2.   




PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"postage_id": 12321,

"sku_list" :[{

"sku_unique_key" : 123,

"postage_id" : 456,

"suggest_country_list": 运费信息

}]

}

  1. 出参：增加sku_freight_mapping_list标识新的sku唯一 key 和新的模板 ID 的映射关系。



PlainBashC++C#CSSDiffHTML/XMLJavaJavascriptMarkdownPHPPythonRubySQL

{

"sku_freight_mapping_list": {

"123" : 456

}

}
