# 商品域（  全托管，POP，半托管，海外托管）-发布拦截-ISV技术手册

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=1715
- **Section**: All Announcements
- **docId**: 1715
- **Author**: WB855413
- **Last modified**: 2024-10-18 15:03:37
- **Views**: 6061

---

商品域（ 全托管，POP，半托管，海外托管）-发布拦截-ISV技术手册

---

## 中文原文

# 一、业务背景

  


  1. 背景介绍：
  2. 为规范平台商品发布标准，提升消费者浏览商品体验，解决当前因商品发布未规范导致的前台图片无法展示或展示异常等问题；基于此背景平台会新增商品图片发布管控、新增图片规则明细，且在发布端进行校验源头解决。
  3. 当前商家发布ISV渠道占比较大，需协调ISV侧进行整体改造。
  4. 项目范围：
  5. **全托管，POP，半托管，海外托管**
  6. 注意事项：
  7. 本次调整仅针对新发布商品/新品编辑生效，存量商品不受影响，存量商品二次编辑不受影响。
  8. 时间节奏：
  9. 从10月14日开始，平台会陆续对商家进行灰测，10月25日对全量商家生效。



#   


#   


二、API改动点

  


  1. 变更内容：



**商品图片字段**| **规则类型**| **详细规则明细**  
---|---|---  
**商品主图和分国家图片**| (1)-图片类型后缀校验| 商品主图后缀校验，允许后缀列表「"jpg", "png", "jpeg"」。非允许后缀图片发布拦截。  
(2)-图片最小宽高校验| 商品主图增加最小宽高100x100校验  
(3)-URL不合法校验| 商品主图校验URL不合法校验，图片链接不符合标准URL规范例如：new URL(xxx) 解析异常，拼接错误，非标准URL格式。  
**商品详描 (APP)**| (1)-图片类型后缀校验| APP详情图片后缀校验，允许后缀为 "jpg", "png", "jpeg", "webp"。非允许后缀图片发布拦截。  
(2)-图片最小宽高校验| APP详情图片最小宽>100校验  
(3)-URL不合法校验| APP详情图片校验URL不合法校验，图片链接不符合标准URL规范例如：new URL(xxx) 解析异常，拼接错误，非标准URL格式。  
(4)-图片数量限制| 单个商品APP详情最大图片数量50张限制。  
(5)-非AE域名图片转存| 非AE域名图片转存到AE图片空间，替换原图片链接AE图片域名白名单「"ae01.alicdn.com",ae-"pic-a1.aliexpress-media.com"」  
**商品详描 (PC)**|  /| 本次无变更  
  
  1.   

  2.   

  3. 新增图片校验规则中文文案如下：![](https://ae-open-platform-public.oss-ap-southeast-1.aliyuncs.com/online/oss_1_1729235009969__Z8EI.png)



  


2、API相关

  1. 商品发布
  2. aliexpress.postproduct.redefining.postaeproduct
  3. aliexpress.offer.product.post
  4. aliexpress.offer.pop.choice.draft.post
  5. aliexpress.pop.choice.product.post
  6. aliexpress.local.service.product.post
  7. aliexpress.choice.product.post
  8. 商品编辑
  9. aliexpress.postproduct.redefining.editaeproduct
  10. aliexpress.offer.product.edit
  11. aliexpress.draft.product.edit
  12. aliexpress.local.service.product.edit
  13. aliexpress.choice.product.edit



  


  


3、注意事项

  1. 商品无线详情图片如果是外链，系统转存到AE图片空间后会替换原始图片地址，请ISV同学关注下
