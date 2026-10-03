# Announcement on the Deprecation of inactive APIs on the Open Platform

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1737
- **Section**: All Announcements
- **docId**: 1737
- **Author**: 伊忱
- **Last modified**: 2024-11-19 19:23:45
- **Views**: 6525

---

Dear ISV Partners,

To continuously optimize the platform's service structure and resource utilization efficiency, and to ensure that we provide you with a higher quality and more stable service experience, we have decided to clean up some unused API interfaces from the past three months. Based on this, we hereby notify you of the upcoming API interface deprecation. Please read carefully and make the necessary preparations.

  


**Background**

In the past three months, some API interfaces have had low usage frequency, occupying valuable server resources and affecting the overall system maintenance costs and operational efficiency. Therefore, we plan to close these inactive API interfaces to allocate more resources to support active features.

  


**Affected Scope**

  1. **Involved Interfaces:**



aliexpress.merchant.partner.alipayuserid.usedstatus.get

aliexpress.category.redefining.getPropValueFeature

aliexpress.category.redefining.getchildrenpostcategorybyidcopy1652321316494

aliexpress.category.redefining.getchildren

/v2/rest

/v2.0/profile

/v2.0/carriers

/v2.0/categories/{categoryId}/attributes

/v2.0/shippingTemplates

/v2.0/orders

/v2.0/orders/{orderId}

/v2.0/orders/{orderId}/recipient

/v2.0/categories/{categoryId}/attributescopy

/v2.0/productGroups

/v2.0//productGroups

/v2.0/feeds

/2.0/feeds/{feedId}

/v2.0/feeds/{feedId}

/v2.0/schemas/products

/v2.0/products

/v2.0/products/{productId}

/v2.0/products/{productId}/status

/products/{productId}/productgroup

/v2.0/products/{productId}/price

/v2.0/products/{productId}/inventory

/v2.0/images

/v2.0/products/{productId}/productgroup

/v2.0/merchant/profile

/v2.0/images/{imageId}

/v2.0/categories/suggestion

/v2.0/productGroup

/v2.0/products/groups

/v2.0/products/{productId}/group

aliexpress.solution.order.delivery.info.get

aliexpress.solution.feed.list.get

/v2.0/feedscopy1681177391180

aliexpress.solution.feed.invalidate

  


  1. **Execution Date: December 16th, 2024**



  


**Recommended Actions**

  1. If your project relies on the APIs that are about to be removed, please evaluate alternative solutions or update your existing code logic as soon as possible;
  2. No action is required for interfaces that are no longer in use; 
  3. We encourage everyone to actively participate in the development of new version APIs to jointly promote technological progress and development.
  4. Alternative solution for category recommendation interface: 



  


**Deprecated API**| **Recommended API**  
---|---  
**/v2.0/categories/suggestion**| **aliexpress.postproduct.redefining.categoryforecast**  
  
  


**Contact Us**

**If you have any questions about this adjustment or need further assistance, please contact us through the following methods:**

  1. Official Website: [https://openservice.aliexpress.com](https://openservice.aliexpress.com/)
  2. Technical Support: Please go Ticket & Punish part.



#### **Release Date: 2024/11/19**

---

## 中文原文

各位ISV伙伴：

为了持续优化平台的服务结构与资源利用效率，并确保为您提供更加优质、稳定的服务体验，我们决定对最近三个月内部分未被使用的API接口进行清理。基于此，特此通知各位有关本次API接口即将下线的相关事宜，请仔细阅读并做好相应准备。

  


### 一、下线背景

部分API接口近三个月以来使用频率较低，不仅占用了宝贵的服务器资源，也影响了整体系统的维护成本和运行效率。因此我们计划关闭这些不活跃的API接口，以便将更多资源投入到活跃功能的支持上。

  


### 二、受影响范围

  1. **涉及接口** ：



aliexpress.merchant.partner.alipayuserid.usedstatus.get

aliexpress.category.redefining.getPropValueFeature

aliexpress.category.redefining.getchildrenpostcategorybyidcopy1652321316494

aliexpress.category.redefining.getchildren

/v2/rest

/v2.0/profile

/v2.0/carriers

/v2.0/categories/{categoryId}/attributes

/v2.0/shippingTemplates

/v2.0/orders

/v2.0/orders/{orderId}

/v2.0/orders/{orderId}/recipient

/v2.0/categories/{categoryId}/attributescopy

/v2.0/productGroups

/v2.0//productGroups

/v2.0/feeds

/2.0/feeds/{feedId}

/v2.0/feeds/{feedId}

/v2.0/schemas/products

/v2.0/products

/v2.0/products/{productId}

/v2.0/products/{productId}/status

/products/{productId}/productgroup

/v2.0/products/{productId}/price

/v2.0/products/{productId}/inventory

/v2.0/images

/v2.0/products/{productId}/productgroup

/v2.0/merchant/profile

/v2.0/images/{imageId}

/v2.0/categories/suggestion

/v2.0/productGroup

/v2.0/products/groups

/v2.0/products/{productId}/group

aliexpress.solution.order.delivery.info.get

aliexpress.solution.feed.list.get

/v2.0/feedscopy1681177391180

aliexpress.solution.feed.invalidate

  1. **执行时间** ：12.16 执行



  


### 三、建议措施

  1. 如果您的项目仍然依赖于即将被移除的API，请尽快评估替代方案或更新现有代码逻辑；
  2. 对于不再使用的接口，无需采取任何行动；
  3. 鼓励大家积极参与到新版本API的研发过程中来，共同推动技术进步与发展。
  4. 类目推荐接口替代方案：



即将下线api| 推荐使用 api  
---|---  
/v2.0/categories/suggestion| aliexpress.postproduct.redefining.categoryforecast  
  
  


### 四、联系我们

如果您对此次调整有任何疑问或需要进一步的帮助，请随时通过平台工单的方式与我们取得联系

  


[发布日期] 2024/11/19
