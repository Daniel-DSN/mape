# Fully Managed Supply Chain Questions

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1354
- **Section**: Open Platform / Only for Chinese developers / FAQ / Supply Chain Questions
- **docId**: 1354
- **Author**: WB855413
- **Last modified**: 2025-03-26 18:11:16
- **Views**: 2684

---

This announcement is only applicable to Chinese developers , Chinese developers please switch to Chinese to view, overseas developers please ignore this announcement.

---

## 中文原文

## 全托管供应链域API接入文档：

[https://open.aliexpress.com/announcement/index.htm?spm=a2o9m.11193531.0.0.4c9c4bd69z9KwG#/announcement/detail?id=1232&entitle=All%20Announcements&queryid=129&cntitle=%E6%89%80%E6%9C%89%E5%85%AC%E5%91%8A&_k=xa0l7a](https://open.aliexpress.com/announcement/index.htm?spm=a2o9m.11193531.0.0.4c9c4bd69z9KwG#/announcement/detail?id=1232&entitle=All%20Announcements&queryid=129&cntitle=%E6%89%80%E6%9C%89%E5%85%AC%E5%91%8A&_k=xa0l7a)

  


## 全托管JIT备货模式

“JIT即时送货到仓”模式，是商家备现货在自己仓库，全托管商品出单后，商家通过“预约揽收”或“自寄发货”，即时将商品送仓完成履约。

  


## 全托管商家后台JIT如何创建揽收单？

针对菜鸟揽收商家，点击菜单【JIT备货】，在待确认页面接单。在待发货页面点击发货按钮，选择揽收发货。

注意：商家在首次发货的时候，在选择上门揽收后，会跳出商家联系人界面，务必编辑好商家联系人信息才能创建揽收单成功，并且透出司机信息

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1691573489142__NUEV.png)

  


## 退仓地址维护重要性

商家务必维护好系统退仓地址，否则不符合要求商品可能无法退回。

在【地址管理】-【基础信息管理】-【退货地址】编辑

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_2_1691573525309__H2QX.png)

  


## 预约了上门揽收，司机没来

问题：明明预约了上门揽收，为什么司机没来？

解答：当天15点前产生的销售订单，需要预约当天揽收，司机会在当日24点前揽收；

当天15点后产生的销售订单，需要预约明天揽收。

  


## 采购单明细查询API不返回金额字段的情况

接口：aliexpress.ascp.po.item.query（AliExpress采购单明细查询API）

问题：该接口的对外接口文档中，明明写了返回的数据中是有如下这4个金额字段的，为什么实际调用接口的时候，发现没返回？

no_tax_purchase_amount_dec

purchase_amount_dec

no_tax_purchase_price_dec

purchase_price_dec

解答：这四个金额字段，是自营模式才有的数据，全托管供应链模式下不返回。

  


## 仓发备货的订单未开放接口

问题：目前全托管仓发备货的订单，可用接口有哪些？

解答：仓发备货还没有开放接口，建议isv不要用现有接口查仓发备货的订单。后续开放仓发备货相关API会进行公告通知大家。

  


  


## 全托管创建揽收单接口对应商家后台哪个操作？

接口：aliexpress.ascp.po.createPickupOrder（创建揽收单）

问题：全托管创建揽收单接口对应商家后台哪个操作？

解答：对应【JIT备货】菜单，待发货页面的【发货】或【批量发货】操作。

在JIT备货页面，可以选择单个PON单的揽收发货，也可以选择批量揽收发货。

  


## 消费者中途取消订单是否影响商家发货

问题：如果全托管-交易订单出单并且已生成JIT备货单，但消费者中途取消了订单，此时该JIT备货单会有什么影响？

解答：分二种情况：

JIT备货单，商家接单后，不管交易单什么状态，都不影响商家发货。如果交易关单，送到仓的货品会上架成为实仓库存。

JIT备货单，商家不接单，如果交易单后续被取消了，JIT备货单也会取消。

  


  


  


## 揽收单内可以有多个订单吗？

问题：JIT创建揽收单，是一个订单对应一个揽收单，还是可以多个订单创建一个揽收单？

解答：可以多个PON单（订单）创建一个揽收单。

  


  


## 创建揽收单支持传多个店铺的采购单吗？

接口：aliexpress.ascp.po.createPickupOrder（创建揽收单）

问题：商家有多个全托管店铺，创建揽收单时，能不能把多店铺的采购单放一起创建？

解答：即便一个商家有多个全托管店铺，订单创建揽收单的时候，也不支持传两个店铺的采购单号去请求接口。

  


  


  


## 箱唛和货品标签的时效性

问题：全托管的箱唛和货品标签有时效吗？比如客户几个小时不发货的话会不会过期？

解答：几个小时内不发货，是不会过期的。

  


## 全托管仓库地址在哪里查看？

问题：全托管仓库，怎么查仓库名或者仓库code对应的那个仓库的具体地址呢？

解答：目前没有查具体的仓库地址的接口，但是web端面的菜单【JIT备货】上有仓库地址可以看：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_3_1691573579347__BJ2D.png)

  


## 全托管的包裹上具体要贴哪些面单？

问题：全托管的包裹上具体要贴哪些面单？

解答：分二种情况：

揽收面单：贴货品标签（每一件货物上都需要贴），入库面单（即箱唛、每个PON单上需要贴），揽收面单（多个PON单一起揽收的，贴在最外面）；

自送面单：贴货品标签，箱唛，自送面单（多个PON单一起自送到仓库的，贴在最外面）。

  


## 接口用不了

接口：aliexpress.ecowarehouse.inventory.change.get（库存变更获取）

接口：aliexpress.ecowarehouse.inventory.notify.get（库存售罄 & 恢复 & 预警同步）

问题：为什么这二个接口用不了？

解答：这二个接口是生态仓合作商用的，不是给全托管用的。

  


## 同个店铺同时存在Miravia业务和速卖通全托管业务

问题：同个店铺会同时存在Miravia业务跟速卖通全托管业务吗？若存在该情况，应如何区分两种业务？

解答：这个就是正常的csp店铺逻辑，可能存在。

一个商家账号下会存在多个渠道店铺，分别调全托管和miravia的接口就可以了。

可以通过这个接口区分店铺：global.seller.relation.query（获取商家账号列表）。

  


  


  


## 半托管仓发条码的编码格式是什么？

解答：code128。

  


  


  


  


## aliexpress.ascp.inventory.log.query接口的2个退货业务类型: RTV0 普通采购退货，RSO0 TOC销售退货，区别在哪里？

解答：

"普通采购退货"类型是指：在库存的视角，前提入仓了的货物，其实叫退供比较好理解。

“销售退货”是指消费者购买后,货物已经出库后,消费者申请的退货。

  


  


  


  


## aliexpress.ascp.pickup.queryPickupAvailableDate，看报错是超时，但是重试很多次，一直失败。

问题：接口一直重复报错：Remote service error query supplier failed, please try later。

解答：检查下biz_type是不是传错了，比如店铺下只有半托管，却传了全托的511000。

  


  


  


  


## aliexpress.ascp.po.createPickupOrder，接口报错："预估揽收时间不合法:开始时间片格式不正确"。

解答：检查下expected_pick_time_start和expected_pick_time_end格式是否正确，正确的时间格式为yyyy-MM-dd HH:mm:ss，需要到秒。

  


  


  


  


## aliexpress.ascp.po.createPickupOrder，情况: **仓发单** ，创建揽收单接口出参只有一个"success": true，其他没有任何回调信息。

举例："result":{"requestNo":"xxxxx","success":true}

解答：**仓发建单为异步生成** ，接口返回true表示接口调用成功，不代表创建揽收单成功，创建结果由消息推送。你接口调用成功后，要等一会再看看有没有异步生成揽收单成功的消息回告。

  


  


  


##   


## aliexpress.ascp.scitem.tagPrint，问题：返回的url有问题，下载不到货品标签。在速卖通后台可以正常打印。

问题：根据接口返回的url，下载不到货品标签**，** 只返回了这个标：

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1742180910685__E3vU.png)

解答：检查下，是不是入参的include_base_tag_info误传了false，include_base_tag_info得传true才行。

  


  


  


  


  


  


## com.aliexpress.aidc.settlement.facada.fcbill.query.order（跨店揽收费用分摊查询接口），问题：仓发单，接口揽收单费用查不出来，店铺后台可以。

解答：

可能1:让ISV确认下，这个揽收单是跨店铺组包，还是同一个店铺下的入库单组包？这个接口只能查到跨店组包的场景，其他的查不到。只有跨店组包才有子账单。

可能2：确实是跨店铺组包，仍返回{"result":{"data":{},"success":true},"request_id":"xxxx"}

菜鸟那边正常情况下是要到仓货品上架计费完后，这个接口才有计费返回。所以没有数据返回的时候，可能是菜鸟那边还没算完费用，还没传过来，此时建议等一会再重试。

  


  


  


## aliexpress.ascp.pickup.queryPickupAvailableDate ，接口报错："校验ISV授权状态参数不能为空"。

解答：检查下你入参传的这个IOCN单当前状态。如果co 单是取消状态，没反查到单据信息，就会报这个错。

  


  


  


  


  


  


## aliexpress.ascp.co.erp.pageQuery，问题：请问仓发备货单多款商品的情况下，是否任一款商品创建完发货单后，备货单状态都会从【待发货】转成【待上架】？

解答：是的，备货单会。备货单以最前面的那个发货单状态为准，但不会影响剩余的继续发货。

  


  


  


  


  


## aliexpress.logistics.order.modifyshipment，接口报错"系统异常，请稍候重试（物流政策接口返回空，或者失败）\"。

解答：检查下，是否是海外仓订单，误调用了跨境的修改声明发货接口，所以报错了。

  


  


  


  


## aliexpress.logistics.order.modifyshipment，已经声明发货的情况下，用户想修改更新物流单号。怎么做？

解答：方法：此时，可以用同一个交易单A，再次调用创建物流单接口，创建出一个物流单C，然后调用修改声明发货接口（aliexpress.logistics.order.modifyshipment），手动把旧运单号改成新运单号。

  


  


  


  


## aliexpress.ascp.scitem.collaborate.inbound.invitation.confirm，问题：为什么确认邀约接口传了箱规参数，但是查询采购单明细信息时，却没有箱规参数？

解答：确认下，确认邀约接口入参的is_standard_pcs_mgt 是否误传了1，正确是传 true。

  


  


  


  


  


## 海外托管是不是不支持消息推送？

解答：目前现状是：如果一个账号下有多店铺，比如有pop和海外托管，那就只会推送pop。如果只有海外托管的话，那海外托管会推送。

简单来说，目前只会返回global.seller.relation.query接口返回channel_seller_id 和seller_id 一致的那个店铺的订单（pop或者海外托管）。海外托管的推送messgeType和pop交易单的完全一样。

  


  


  


## **仓发-预约时间切片：** 如果创建揽收传入了时间切片信息，但是到点货物未准备好，司机会来二次揽收吗？

解答：首先商家可以修改揽收时间，特殊情况下可以取消揽收单，这样就可以避免司机二次揽收。如果确实来了没准备好，司机也还会来的。

  


  


  


  


## aliexpress.ascp.po.createPickupOrder，报错："subMsg": "无可选线路，请更换发货地或更换发货方式","subCode": "ROUTE_DECISION_NO_LINE_FOR_TOCODE"。

解答：报错提示说的是："无可选线路，请更换发货地或更换发货方式"。

就是说你当前传的入参的揽收地址有问题，导致搜不到可揽收线路。建议检查下省份、城市或者详细地址方面有没有问题。

可以尝试后台创建下揽收单，看看后台显示的正确地址格式和形式是怎么样的。和接口地址写法对比下。

但是如果后台也报相同错误的话，那应该不是地址格式和写法有问题，是真的当前地址没有揽收线路，只能换一个地址。

  


  


  


## 仓发订单打印箱唛，100_100尺寸的怎么才能只打印唛头？

解答：aliexpress.ascp.po.query.createShippingMarkPdf，仓发订单打印箱唛现已支持10*10仅打印唛头了。尺寸传SIZE_100_100_MARK就可以只打印唛头。

  


  


  


  


## 速卖通的JIT和仓发，平台那边收货仓是共用的吧？JIT和仓发是共用仓吗？

解答：没有共用，JIT和仓发是两套不同的仓网体系。

  


  


  


  


## 不同店铺后台维护的商家发货地址不同，跨店铺组包时，接口入参的发货地址填什么？是所有店铺中的任一地址都可以吗？还是有限制必须是下单店铺的地址？

解答：同一个揽收单的只能传一个发货地址，具体传哪个发货地址是根据商家实际从哪个地址发出去定的。揽收创建并不校验你是哪个店铺的发货地址，你只要传货所在地的有效地址就好了，只要地址本身有效，跟是哪个店铺的没关系，不会报错。

  


  


  


  


  


##  aliexpress.ascp.po.createPickupOrder，出参显示调用成功，但是什么也没有返回{\"result\":{\"success\":true,\"request_no\":\"xxxxxxxx\"},\"request_id\":\"xxxxxx\"}}

解答：检查下你传的这些单据状态，看下是否之前已经创建过或者收货完成了。导致再次创建揽收单无返回。

  


  


  


  


## 仓发的竞价单是不是只能独立创建揽收单，不能进行组包？

解答：不是，可以和其他单据一起。

  


  


  


  


## aliexpress.ascp.appoint.queryAppointDate（可预约日期查询（仅自寄场景使用））， 报错“业务单据类型不合法”。

解答：检查下biz_order_type字段入参的传值是大写还是小写。传值小写co会报错“业务单据类型不合法”。必须传大写“CO”。

  


  


  


## aliexpress.ascp.po.erp.pageQuery，问题：接口有时不返回这个订单的store_address_detail，但是有时候又会返回，是什么情况？

解答：这个一般是查仓库信息的接口限流导致的。

下次遇到这种情况，等一会重试就能返回了。

  


  


  


  


## 仓发备货的发货规则

解答：备货单没有发货次数限制，规则是每个品最多发两次。如果一个备货单有多个品，那么每个品都可以发两次。

  


  


  


  


﻿﻿﻿

## aliexpress.ascp.po.erp.pageQuery，问题：第一次请求的时候，出参没有返回备货单PON。后面过了会再请求的时候，发现正常返回了。

解答：没返回的这个单据是不是商家自主备货的单据？商家自主备货的单据要审批之后商家才可见。应该是你第一次请求的时候，审批还没通过，所以没有返回。下次建议等一会再调用接口。

  


  


  


  


## aliexpress.ascp.po.queryPickupOrder，大包单status的枚举：

解答：10, "待揽收",

20, "已派车",

30, "已揽收",

31, "开始派送",

40, "已送达",

41, "已到达揽收分拨",

50, "已交接",

-10, "已取消",

-20,"揽收失败"

  


  


  


  


  


## aliexpress.logistics.abnormalorder.query，问题：接口为什么没有返回domestic_logistic_tracking_no？

解答：只有自寄（SELF_POST）的订单有这个字段。检查下你这单是不是上门揽收的。

  


  


  


  


## aliexpress.ascp.po.erp.confirm，报错："sub_code\":\"ILLEGAL_ARGUMENT\",\"sub_msg\":\"商品竞价备货单，不可改量部分接单 e_trace:xxxxx\"。

解答：商品竞价单不允许商家改量。竞价备货单本身就限制了不能修改，商家只能以备货单上的数量来接单，如果商家尝试修改，就是报上面的错来阻断。

  


  


  


  


## aliexpress.ascp.po.pageQuery，问题：入参限定了查询单号purchase_order_no，出参没有采购单信息。

解答：先确认是不是JIT单，这个是专门查JIT的接口。另外，接口默认查90天内的JIT单据，超过90天，并且入参没有设置专门的时间范围的话，就会没有信息返回。

  


  


  


  


## aliexpress.ascp.pickup.queryPickupAvailableDate，报错："sub_code":"CO_QUERY_SIZE_ERROR","sub_msg":" co单查询数量有误"。

解答：检查下，是否你传的这些IOCN单中有被取消的单子，所以数量报错了。

  


  


  


  


## cainiao.global.handover.commit接口入参的order_code_list传了30个LP号。为什么cainiao.global.handover.pdf.get接口打印出来小包数量变成只有11个？

解答：检查下小包状态，看看是不是其中一些小包已经揽收成功或者被取消了，导致不能组包，然后打印出来的小包数量就少了。

  


  


  


  


  


## aliexpress.ascp.co.erp.create，报错："purchaseOrderList不能超过1。 e_trace:xxxxx\"

解答：purchaseOrderList不能超过1，意思是只能传一个purchase_order_no。本接口为单个创建CO单接口，需要创建多个CO单请调用多次。

  


  


  


  


  


## 请问全托管订单金额是在哪个接口可以查到？

解答：目前暂没有接口字段返回，可以查询po单信息拿到商品id和sku_id后取查询全托管商品信息获取下。

  


  


  


  


  


## aliexpress.ascp.warehouse.inventory.query，问题：同一个店铺，有一些后台可以查到的实仓库存数据，调用接口却不返回，为什么？

解答：检查下接口返回的那些货品的货主ID（userId）是多少，再查一下后台那些没有被接口返回的货品的货主ID（userId）是多少。一般这种情况，没有返回的那些货品库存，是另一个货主ID下的，所以不返回。

  


  


  


  


## aliexpress.ascp.co.erp.pageQuery，问题：后台显示的最晚到仓时间和接口返回的"gmt_expected_latest_arrival"时间不一致。

解答：页面上展示的是PO单的最晚到仓时间，接口CO单gmt_expected_latest_arrival返回的是预约到仓时间。

  


  


  


  


  


## 半托管单，aliexpress.ascp.po.pageQuery接口和后台都显示的是等待卖家发货。但是交易详情接口aliexpress.trade.new.redefining.findorderbyid返回状态是订单等待发货。状态怎么不一致？

解答：交易订单和PO单的状态并没有映射关系，从来就没说过以交易订单作为入口给商家做PO单发货。aliexpress.ascp.po.pageQuery接口返回状态就是和商家后台展示的状态保持一致的。

  


  


  


  


  


## aliexpress.ascp.po.createPickupOrder，问题：**仓发单** ，接口传的发件地址和后台显示的揽收单页面上的地址不一致。

解答：针对仓发单，后台显示揽收单上的发货联系地址对应的是contact_info_dto下的address字段内容，不是addressDetail。让商家按要求传参数。

  


  


  


  


## aliexpress.ascp.po.createPickupOrder，接口报错"sub_code\":\"PO_NO_PERMISSION\",\"sub_msg\":\"单据未授权, 单号:PONYxxxxxxx, appKey:xxxxxxx\"。这个单据所在店铺在绑定的商群里面。

解答：这个不是商群校验报错，是单据PONYxxx所属店铺没有购买ISV服务，不能调用该接口，只有入参所有单据所属店铺都买了ISV服务才行。
