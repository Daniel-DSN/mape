# Announcement on the Deprecation of inactive APIs on the Open Platform

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1738
- **Section**: announcement
- **docId**: 1738
- **Author**: 伊忱
- **Last modified**: 2024-11-19 16:54:19
- **Views**: 9912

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
