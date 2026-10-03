# topUserKey的作用

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=822
- **Section**: 所有文章 / 物流相关
- **docId**: 822
- **Author**: 钱冯婷
- **Last modified**: 2022-04-18 17:32:45
- **Views**: 619

---

#### 作用：

topUserKey主要用于跨店铺组包使用(组包接口:cainiao.global.handover.commit)。

  


需要多个店铺组包的小包需要传入的topUserKey的值一样才可以一起组包。

  


例子:

比如某个商家有3个店铺A、B、C。

商家A、B、C三个店铺创建的物流单分别对应a1、a2、b1、b2、b3、c1。

传入的topUserKey如果是一样的话,那么a1,a2,b1,b2,b3,c1这6个包裹可以一起组包；

为空或者不一致则只能a1和a2组包，b1、b2和b3组包。

  


  


**PS:请勿为了方便起见将所有商家的topUserKey设置为一样.这样会导致组包接口变慢,可能会出现组包失败的情况;**
