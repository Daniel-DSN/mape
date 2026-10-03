# 错误信息：App Call Limited

- **Source**: https://openservice.aliexpress.com/doc/doc.htm#/?docId=801
- **Section**: 所有问题 / AE-其他问题
- **docId**: 801
- **Author**: 钱冯婷
- **Last modified**: 2022-04-15 16:19:57
- **Views**: 685

---

# **错误码：7**

# **错误信息：App Call Limited**

  


  


错误码 7 的产生由于是开放平台做的流控限制。

  


目前平台有这么几种流控限制：

1.对每个appkey(应用)调用流量的限制，子错误码：accesscontrol.limited-by-app-access-count 。

  


2.对每个api（接口）调用总频率的限制，子错误码：accesscontrol.limited-by-api-access-count。该限制是针对所有应用调用总量的每分钟或每秒钟

的限制。

这种错误一般还有“This ban will last for ** more seconds” 的信息，意思是说等过完**秒钟以后就可以调用了。

  


3.针对未上线的应用，限制appkey调用某个接口的频率，子错误码：accesscontrol.limited-by-app-api-access-count。

  


针对第3种情况，

解决办法如下

解决办法：流控限制是接口业务方为了控制每个appkey资源合理分配，等“This ban will last for ** more seconds” 流控限制时间结束就可以调用了。

另外，应用上线后会自动解除限制。
