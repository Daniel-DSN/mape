# Overview of Product Management

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1754
- **Section**: Open Platform / Overseas Developers / Business API guide(Important) / Product Management
- **docId**: 1754
- **Author**: 伊忱
- **Last modified**: 2025-09-01 16:54:43
- **Views**: 3403

---

##### **This document is an overall view of the scenarios related with product management, which the developers will probably needs to integrate with, inculding product posting/editing, price/stock updating, products online/offline, products query. Please read carefully about this document to choose the best scenario which matches yours.**

# **Prerequisites**

## **Developer Guide**

### **Initial Preparation****：**

  1. [Become a developer](https://openservice.aliexpress.com/doc/doc.htm?nodeId=27493&docId=118729#/?docId=1362)\- Register an account and sign up as a Aliexpress developer.
  2. [Register your application](https://openservice.aliexpress.com/doc/doc.htm?nodeId=27493&docId=118729#/?docId=1361)in one of the application categories - Submit the request and Aliexpress admins will review and approve your request.
  3. [Retrieve App Key and App Secret](https://openservice.aliexpress.com/doc/doc.htm?nodeId=27493&docId=118729#/?docId=1360)of your application - The unique identity of your application on the Aliexpress Open Platform.
  4. [Request API permission](https://openservice.aliexpress.com/doc/doc.htm?nodeId=27493&docId=118729#/?docId=1359)for your application, so that your application can initiate calls to Aliexpress APIs.



### **Integration Process 🌟:**

  1. [Seller authorization intruduction](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193487.0.0.372eee0cjDBT27&nodeId=27493&docId=118729#/?docId=1364)\- Get the authorization from sellers
  2. General Authorization flowchart



[![](https://intranetproxy.alipay.com/skylark/lark/0/2024/png/95956505/1734096406141-fccd099d-fabf-4f2d-aafe-3813cdc73a79.png)](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193487.0.0.372eee0cjDBT27&nodeId=27493&docId=118729#/?docId=1364)

  1. [Configure seller authorization](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193487.0.0.372eee0cjDBT27&nodeId=27493&docId=118729#/?docId=1365)\- Manage a list of sellers who can authorize your application to access their business data in Aliexpress marketplace
  2. [Call API with SDK](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193487.0.0.372eee0cjDBT27&nodeId=27493&docId=118729#/?docId=1371) \- Invoke Api endpoint with sdk provided by AliExpress Open Platform



  


# Product Management API

**PS: For all APIs, no matter what site their instructions are on, please keep using them on the AE open platform, and we will follow up by migrating the instructions over as soon as possible.**

**API Function**| **API Path**  
---|---  
**Query category tree**|  aliexpress.category.tree.list  
**Get child attributes by post category id (left category)**|  aliexpress.category.redefining.getchildattributesresultbypostcateidandpath  
**Upload images to photo bank**|  aliexpress.photobank.redefining.uploadimageforsdk  
**Query information of images in photobank by page**|  aliexpress.photobank.redefining.listimagepagination  
**Get size chart info by category id**|  aliexpress.postproduct.redefining.getsizechartinfobycategoryid  
**List all freight templates (shipping template)**|  aliexpress.freight.redefining.listfreighttemplate  
**Post product**|  aliexpress.solution.product.post  
**Get single product info**|  aliexpress.solution.product.info.get  
**Get product list**|  aliexpress.solution.product.list.get  
**Edit product**|  aliexpress.solution.product.edit  
**Batch product price update operation for oversea sellers**|  aliexpress.solution.batch.product.price.update  
**Batch product inventory update API for oversea sellers.**|  aliexpress.solution.batch.product.inventory.update  
**Online product**|  aliexpress.postproduct.redefining.onlineaeproduct  
**Offline product**|  aliexpress.postproduct.redefining.offlineaeproduct  
**Delete product**|  aliexpress.solution.batch.product.delete  
  
|   
  
  
  


## **1\. Post/Edit products**

[https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.723059b22339li&nodeId=27493&docId=118729#/?docId=1755](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.723059b22339li&nodeId=27493&docId=118729#/?docId=1755)

  


**2\. Online/Offline products**

[https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.723059b22339li&nodeId=27493&docId=118729#/?docId=1756](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.723059b22339li&nodeId=27493&docId=118729#/?docId=1756)

  


**3\. Operate products in batch action**

[https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.723059b22339li&nodeId=27493&docId=118729#/?docId=1757](https://openservice.aliexpress.com/doc/doc.htm?spm=a2o9m.11193535.0.0.723059b22339li&nodeId=27493&docId=118729#/?docId=1757)
