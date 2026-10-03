# 全托管sku仓发转JIT-ISV技术对接文档

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1586
- **Section**: All Announcements
- **docId**: 1586
- **Author**: WB855413
- **Last modified**: 2024-04-03 10:41:06
- **Views**: 6632

---

**全托管sku仓发转JIT-ISV技术对接文档**

---

## 中文原文

# 一、业务背景及价值

  


**1、点此跳转至[卖家工作台公告](https://csp.aliexpress.com/apps/message/detail/fbae?spm=a2g3i.newhomechoice.news.1.4a674edfKHXnR8&msgId=12747&language=zh_CN&gmtCreate=1711366694648&categoryId=9996&subCategoryId=9996&title=%E5%85%A8%E6%89%98%E7%AE%A1%E4%BB%93%E5%8F%91%2FJIT%E4%BA%92%E8%BD%AC%E8%83%BD%E5%8A%9B%E5%8D%87%E7%BA%A7%E5%85%AC%E5%91%8A&time=1711366694648&channelId=41001)**

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1711528224907__nJFq.png)

  


**2、核心改动点**

  1. 新发处理逻辑 : 新发默认JIT模式，商品及sku维度均打JIT相关标识
  2. 存量处理逻辑：存量sku按照商品维度补标，后续货品进行sku 颗粒度切标



  


**3、期望4月2日上线**

卖家工作台4月2日开始灰测，ISV伙伴们暂时先不要发布相关功能，预计在节后8号左右可以发布，具体时间等开放平台公告及平台小二苏宁通知，感谢您的支持和配合！

#   


# 二、API改动点（技术侧评估）

###   


### 【注意】：

1、当前逻辑：全托管商品备货类型， 仓发：0 ； 即时补货（JIT）：1 ； 海外备仓：2 。

字段：product_type

  


2、改造点：

  1. 新发：
  2. 删除仓发：0这个字段；
  3. 修改 "即时补货（JIT）" 备货名称叫 "国内履约"，字段：1；
  4. 海外备仓：保留不变，字段：2。
  5. 查询：
  6. 增量商品：备货类型均按照改造点展示
  7. 存量商品：原来仓发和即时补货的商品，商家再次看到均称作国内履约。
  8. 编辑：与新发一致
  9. 兼容：
  10. 若isv侧没改动，保留的还是源备货类型，系统侧会兜底处理：仓发及国内履约底层均认为是国内履约，但均走新的业务模式（新增均JIT）。也即isv侧新发及编辑看到的是国内备仓及JIT，实际上走的是新的类型国内履约。



#   


# 三、

序号| API名称| path| url| 改动点  
---|---|---|---|---  
1| 全托管商品查询| aliexpress.choice.product.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.query&methodType=GET/POST)| 备货类型只有（JIT）备货名称叫做：国内履约（待业务最终确认文案名称）：1 ； 海外备仓：2 。  
2| 全托管商品发布| aliexpress.choice.product.post| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.post&methodType=GET/POST)| 支持备货类型：国内履约（待业务最终确认文案名称）：1 ； 海外备仓：2 。国内履约默认走的均是JIT的模式  
3| 全托管商品编辑| aliexpress.choice.product.edit| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.edit&methodType=GET/POST)| 支持备货类型：国内履约（待业务最终确认文案名称）：1 ； 海外备仓：2 。国内履约默认走的均是JIT的模式  
4| JIT商品库存编辑| aliexpress.choice.product.stocks.update| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.stocks.update&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.stocks.update&methodType=GET/POST)| 保持不变  
5| JIT商品库存查询| aliexpress.choice.product.stocks.query| [https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.stocks.query&methodType=GET/POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.566a4bd6KQqmnu#/api?cid=21403&path=aliexpress.choice.product.stocks.query&methodType=GET/POST)| 保持不变  
  
###   


###   


全托管店铺-查询单个商品详情字段截图：

  


改造点如上述

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1711528252138__TYhW.png)

###   


###   


商品发布、编辑相关字段位置截图：

  


﻿改造点如上述

![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1711528272635__kML7.png)
