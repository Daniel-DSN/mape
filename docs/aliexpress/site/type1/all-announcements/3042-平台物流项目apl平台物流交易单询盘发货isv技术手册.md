# 【平台物流项目】APL平台物流—交易单&询盘&发货——ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=3042
- **Section**: All Announcements
- **docId**: 3042
- **Author**: WB01077531
- **Last modified**: 2026-07-17 14:45:38
- **Views**: 9138

---

#### 【平台物流项目】APL平台物流—交易单&询盘&发货——ISV技术手册

---

## 中文原文

# 1、业务背景和价值

  1. C端体验：无需选择多条线路，按服务时效分层，统一消费者心智。
  2. ![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1773387191895-15ae6c33-028e-457d-bb5f-a2324290dfd5.png)
  3. B端体验：解决POP商家在选择跨境物流线路时的一系列体验问题：
  4. 配置运费模板时难以分辨线路承运货品属性&时效；
  5. 发货时因货品属性与线路能力错配导致卡单；
  6. 因线路不准确，导致运费成本增加...
  7.   




平台动作：

  1. 线路分层管理升级：根据线路的履约时效，将线路分为 快速/标准/经济（原简易）/经济四个时效层级，进行线路推荐，并根据线路表现情况进行周期性调整；
  2. 商家需严格按照商品属性选线路发货，例如商品为普货，只能选普货线路发货，不建议商家换线路发货。



# 2、时间节奏

2.1、项目范围：

  1. 商家范围：中国跨境商家（使用<https://csp.aliexpress.com/>后台）
  2. 业务范围：POP



2.2、AE卖家工作台上线时间：

需求一，APL平台物流

  1. ERP改造时间：2026年3月16日——2026年4月14日，
  2. 2026年4月15日开始订单放量
  3. 2026年6月30日，系统会校验发货询盘和提交接口的入参** _必填_**



需求二，老接口下线执行：2026年4月14日

2.3、ISV灰测逻辑：

  1. 需求一，APL平台物流相关改造：有灰度。
  2. 2026年3月26日开始，3月份内仅纯端面的商家逐步开量，4月14日正式ISV逐步开量。
  3. 灰度命中逻辑：by商家ID，by国家，且交易订单上有上游APL标→才会命中APL逻辑。
  4. 需求二，老接口下线执行：不灰度， 2026年4月14日直接下线。



2.4、API上线时间（ISV可以正式调用的时间）：

需求一：APL平台物流相关改造

  1. 【交易】订单查询接口（查订单标）：预计2026年3月27日发布
  2. 【履约】询盘接口，物流单创单接口：已于2026年3月11日完成发布



需求二：老接口下线执行：2026年4月14日

2.5、ISV不改造对商家的具体影响：

  1. 需求一，APL平台物流相关改造：若未配合修改会无法创建物流单，阻断发货。
  2. 需求二，老接口下线执行：若未配合修改，使用老接口的ERP会无法创单。



2.6、其他注意事项，如有请补充：

  1. 发货时，包裹属性、包裹件重尺请按准确的信息传入，否则会导致匹配的线路范围错误。
  2. 可选来源1（强烈建议）：AE平台订单上的APL物流属性和件重尺信息（前序来自商家在AE商品上的属性维护，平台映射）。
  3. 可选来源2：商家在ERP自己维护的属性和件重尺信息，物流属性需要ERP自行映射到AE平台创单用到的几种属性内。
  4. 前序询盘查询：强烈建议在提交创单前，根据交易订单的APL物流信息（上述来源1），并查履约询盘接口，确认线路是否在可发范围内。再根据询盘的出参获取线路层级和标签tag，引导商家选择推荐线路或优质线路，提示使用劣势线路的风险。
  5. 新发和存量：需求一，不涉及存量订单，仅针对 _灰度国家_ &&_灰度订单_ &&_2026年3月1日00:00_ 后的订单。
  6. 如果需要灰度测试订单，可以提供真实商家ID给到@赵耀，提交AE发货台域加白。



# 3、API及改动点

## 3.1业务流程图/卖家工作台DEMO

![](https://intranetproxy.alipay.com/skylark/lark/0/2026/svg/21756395/1773387191678-a5b21d2d-584d-40b0-ad73-b9156e3b99a4.svg)

  
| **功能**| **使用环节**|  配合要求| **说明**| **示意图**  
---|---|---|---|---|---  
1| APL平台物流相关接口改动 1.交易订单信息查询接口 2.发货询盘接口 3.发货创单接口*发货声发环节的APL发货限制本次不涉及，后续再迭代| 创建物流订单| 1、根据订单上查询到的件重尺、APL物流属性等信息作为初始参数，允许商家校正修改。2、创单前查询盘接口，入参本次要发的包裹相关物流因子，根据出参tag展示并引导商家选择优质线路或推荐线路。| 询盘接口入参的物流信息要求： 1.可查询AE交易子订单上的物流因子信息（件重尺，APL物流属性，目的国），或ERP也可使用商家在ERP维护的信息。APL平台物流属性共5种：普货，GENERAL，聚合优先级Top5带电，ELECTRICAL，聚合优先级Top4特货，SPECIAL，聚合优先级Top3纯电，BATTERIES，聚合优先级Top2特敏，SENSITIVE，聚合优先级Top1——（本期不会有这样的订单，可忽略） 2.询盘时，a.物流属性。需ERP将包裹内多个子订单信息自行聚合到包裹维度（作为初始默认值），商家确认后，再传入询盘接口，查询本包裹的可用线路。**APL物流属性** 建议聚合逻辑：根据上述属性优先级就高取其一b.件重尺。需ERP将包裹内多个子订单信息自行聚合到包裹维度（作为初始默认值），商家确认后，再传入询盘接口，查询本包裹的可用线路。**件重尺** 建议聚合逻辑：重量累加；长取最长，宽取最宽，高取最高。*或ERP有自己的更优聚合方案，只要尽量准确即可。 3.提交创单时，a.物流属性：ERP只需传入包裹内对应交易子单的物流因子，系统会将多个子单物流属性按APL优先级择高取一，聚合到包裹维度；无需ERP自己聚合。b.件重尺。需ERP将包裹内多个子订单信息自行聚合到包裹维度，再提交。**件重尺** 建议聚合逻辑：重量累加；长取最长，宽取最宽，高取最高。*或ERP有自己的更优聚合方案，只要尽量准确即可。新老物流属性映射关系参考：![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1773387191949-038050cf-dbaf-4776-b9df-ce585a67e689.png)——————————————————询盘出参信息介绍： 1.线路分层：a.下单置顶，顺序：1b.命中APL的订单：新APL等级分层APL经济，页面建议顺序2APL经济（原简易），页面建议顺序3APL标准，页面建议顺序4APL快速，页面建议顺序5APL其他，页面建议顺序6c.未命中APL的订单：原GPN等级分层GPN经济，页面建议顺序2GPN简易，页面建议顺序3GPN标准，页面建议顺序4GPN快速，页面建议顺序5GPN其他，页面建议顺序6 2.层级内线路标签：a.推荐线路：平台建议使用b.优质线路：平台建议使用c.劣质线路：商家可选 3.线路过滤规则加强：a.根据新增的入参（件重尺，属性等）进行可发线路的严格过滤——请务必创单前，查询询盘接口，确认线路是否在可发范围内。| ![](https://intranetproxy.alipay.com/skylark/lark/0/2026/png/21756395/1773387191886-99be5b51-cef8-45ee-bb45-ebc80d8ec1a6.png)  
2| 旧接口下线| (老的)创单、声发、询盘|   
| 不再进行APL相关改造，直接在DDL下线|   
  
  
## 3.2 API改动明细

### **改动一：APL平台物流相关接口改动，** 可调用时间：2026年3月5日

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
1| 交易订单查询| aliexpress.trade.new.redefining.findorderbyid| https://open.aliexpress.com/doc/api.htm?_mtopPrev_=use-pre-acs&_pluginSafe_=yes#/api?cid=20905&path=aliexpress.trade.new.redefining.findorderbyid&methodType=GET/POST|  1.增加订单件重尺的查询。a.skub.item 2.增加APL物流属性的查询，for下游发货时参参考。{"aliexpress_trade_new_redefining_findorderbyid_response": { "child_order_list": { "aeop_tp_child_order_dto": [ { "extend_map": "{\t\t\t\t\t\t\"width\":\"20\",\t\t\t\t\t\t\"length\":\"20\",\t\t\t\t\t\t\"weight\":\"1.000\",\t\t\t\t\t\t\"height\":\"20\",\t\t\t\t\t\t\"seller_sku_package_info\":\"{\\\\\"length\\\\\":20.0,\\\\\"width\\\\\":20.0,\\\\\"weight\\\\\":1.0,\\\\\"height\\\\\":20.0}\",\t\t\t\t\t \"fft_isApl\":\"1\",\t\t\t\t\t \"fft_aplLogisticsAttr\":\"GENERAL\"\n\t\t\t\t\t}" } ] } }}子单extend_map中新增width, length, weight, height, seller_sku_package_info, fft_isApl, fft_aplLogisticsAttr其中： 1.外层的件重尺信息是item维度的 2.seller_sku_package_info中是sku维度件重尺信息 3.fft_isApl：是否APL订单 4.fft_aplLogisticsAttr：APL物流属性  
2| 【询盘接口】根据交易单查询可用物流方案| aliexpress.logistics.service.query| https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.service.query&methodType=GET/POST| 历史已有api。 1.新增入参a.件重尺（已有，网关选填；系统必填，若传入=0时，平台会查询商品信息填充，**2026年****06月30日** 后该项必填）b.商品属性（新增，选填，不传平台会认为是普货；**2026年****06月30日** 后该项必填） 2.新增返回结果信息，for展示  
新增入参（选填） constraints_type 包裹物流属性，String枚举值： cf_normal 普货 cf_has_battery 带电 cf_special_goods 特货 cf_battery 纯电  
*若不传入，则系统根据订单上信息查询和就高聚合。  
新增返回值：线路等级Code String apl_level_code;线路等级名称 String apl_level_name;线路等级排序 Integer apl_level_rank;线路标签Code String apl_delivery_tag;线路标签名称 String apl_delivery_name;线路标签排序 Integer apl_delivery_rank;排序依据 Integer sort;  
相关枚举信息如下：**apl_level_code｜apl_level_name** TOP｜下单置顶FAST｜快速MODERATE｜标准SLOW｜经济（原简易）SLOWEST｜经济OTHER｜其他  
**apl_delivery_tag｜apl_delivery_name** RECOMMEND｜锚定线路GOOD｜优质线路BAD｜劣质线路  
3| 【创单接口】创建物流订单| aliexpress.logistics.order.createorder| https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.order.createorder&methodType=GET/POST| 历史已有api。 1.新增入参a.件重尺（新增，选填，不传平台会查询订单信息补充；**2026年****06月30日** 后该项必填）新增入参 goods_length goods_width goods_height包裹维度的长宽高，单位为厘米，数据格式为Long，多子单需要ERP自行聚合  
2.可用线路背后校验逻辑会增加严格：如果订单命中APL平台物流灰度，会根据包裹属性和商品件重尺进行严格的线路过滤。  
  
### **改动二：老API接口废弃和下线，****执行时间：2026年4月14日**

**序号**| **API名称**| **path**| **url**| **改动点**  
---|---|---|---|---  
1| 创建物流订单| aliexpress.logistics.createwarehouseorder| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.createwarehouseorder&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.createwarehouseorder&methodType=GET/POST)| 下线请尽快替换到接口：aliexpress.logistics.order.createorder[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.order.createorder&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.order.createorder&methodType=GET/POST)  
2| 声明发货-主单| aliexpress.logistics.sellershipmentfortop| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.sellershipmentfortop&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.sellershipmentfortop&methodType=GET/POST)| 下线请尽快替换到接口：aliexpress.logistics.order.shipment[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.order.shipment&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.order.shipment&methodType=GET/POST)  
3| 声明发货-子单| aliexpress.logistics.sellershipmentsupportsubtradeorder| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.sellershipmentsupportsubtradeorder&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.sellershipmentsupportsubtradeorder&methodType=GET/POST)| 下线请尽快替换到接口：aliexpress.logistics.order.shipment[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.order.shipment&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.order.shipment&methodType=GET/POST)  
4| 修改声明发货-主单| aliexpress.logistics.sellermodifiedshipmentfortop| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.sellermodifiedshipmentfortop&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.sellermodifiedshipmentfortop&methodType=GET/POST)| 下线请尽快替换到接口：aliexpress.logistics.order.modifyshipment[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.order.modifyshipment&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.order.modifyshipment&methodType=GET/POST)  
5| 修改声明发货-子单| aliexpress.logistics.redefining.sellermodifiedshipmentsupportsubtradeorder| [https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.redefining.sellermodifiedshipmentsupportsubtradeorder&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.redefining.sellermodifiedshipmentsupportsubtradeorder&methodType=GET/POST)| 下线请尽快替换到接口：aliexpress.logistics.order.modifyshipment[https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.order.modifyshipment&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?_mtopPrev_=sgvpc-pre-acs&testGlobalVersionId=58222&targetPoint=KRA010&networkVersionId=58222&tb_eagleeyex_scm_project=uop_cgmp&_pluginSafe_=yes#/api?cid=20892&path=aliexpress.logistics.order.modifyshipment&methodType=GET/POST)  
6| 根据交易订单查询可用物流方案| aliexpress.logistics.redefining.getonlinelogisticsservicelistbyorderid| [https://open.aliexpress.com/doc/api.htm#/api?cid=20892&path=aliexpress.logistics.redefining.getonlinelogisticsservicelistbyorderid&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20892&path=aliexpress.logistics.redefining.getonlinelogisticsservicelistbyorderid&methodType=GET/POST)| 下线请尽快替换到接口：aliexpress.logistics.service.query[https://open.aliexpress.com/doc/api.htm#/api?cid=20892&path=aliexpress.logistics.service.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm#/api?cid=20892&path=aliexpress.logistics.service.query&methodType=GET/POST)
