# Maravia product external Image link check

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1459
- **Section**: All Announcements
- **docId**: 1459
- **Author**: WB01692671
- **Last modified**: 2023-12-06 12:08:20
- **Views**: 6899

---

This announcement is only applicable to Chinese develoers，Chinese developers please switch to Chinese to view，overseas developers please ignore this announcement.

---

## 中文原文

# 一、背景

  


目前Miravia的商品中有一部分使用的是外链图片，导致C端消费者的商品详情页渲染较慢，严重影响用户体验。为了提升消费者体验并满足合规的要求，我们提供了miravia的图片转存API，**请isv伙伴们按照流程接入。将外部图片转存为Maravia的图片后再发布商品。历史发布的商品也需要在截至日期前全部更新为Maraiva的图片。**

  


**从2023年12月31日起：Miravia的商品发布和编辑API会拦截商品主图、营销图、sku图片、详描中含有外链的请求。请将您预计改造完成的时间通过钉群反馈给我们。有风险请及时反馈，感谢。**

  


#  二、API列表

  


**[https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4dee4bd6lyRN9A#/api?cid=21402&path=global.mediacenter.image.channel.transfer&methodType=POST](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4dee4bd6lyRN9A#/api?cid=21402&path=global.mediacenter.image.channel.transfer&methodType=POST)**

  


## 2.1、Miravia图片银行API

  


API路径| 说明| API权限组| 对应渠道  
---|---|---|---  
global.mediacenter.image.listbypath| 根据path查询图片信息| 统一跨境商家工作台-媒体中心| global商品  
global.mediacenter.image.delete| 删除媒体中心的图片| 统一跨境商家工作台-媒体中心| global商品  
global.mediacenter.image.listpage| 分页查询文件夹下图片信息| 统一跨境商家工作台-媒体中心| global商品  
global.mediacenter.image.upload| 上传图片到媒体中心| 统一跨境商家工作台-媒体中心| global商品  
global.mediacenter.folder.query| 查询文件夹信息| 统一跨境商家工作台-媒体中心| global商品  
global.mediacenter.baseinfo.get| 查询媒体中心容量信息| 统一跨境商家工作台-媒体中心| global商品  
**[global.mediacenter.image.channel.transfer](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4dee4bd6lyRN9A#/api?cid=21402&path=global.mediacenter.image.channel.transfer&methodType=POST)**| **global图片转存为渠道图片**|  统一跨境商家工作台-媒体中心| 渠道商品：Miravia  
  
##   


## 2.2、Miravia商品API

  


API路径| 说明| API权限组| API类目  
---|---|---|---  
[arise.product.create](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4dee4bd6lyRN9A#/api?cid=21390&path=arise.product.create&methodType=POST)| 渠道商品发布| Arise-商品管理| MIRAVIA-商品  
[arise.product.update](https://open.aliexpress.com/doc/api.htm?spm=a2o9m.11193531.0.0.4dee4bd6lyRN9A#/api?cid=21390&path=arise.product.update&methodType=POST)| 渠道商品编辑| Arise-商品管理| MIRAVIA-商品  
  
  


# 三、Miravia图片管理与发品流程

  


## 3.1、图片管理：

  


![](https://intranetproxy.alipay.com/skylark/lark/__puml/a1ea5420c798a8b89be753d6e913b615.svg)

  


## 3.2、发品流程：

  


![](https://intranetproxy.alipay.com/skylark/lark/__puml/dcdf2d270bc510fa9e4b3827342e17e9.svg)
