# 网易易盾脱壳 APK 的 AI 修补工作手册

> **用途**:把本手册连同脱壳后的 APK 交给 AI(需具备 MT 管理器 APK MCP + adb 工具链),AI 按图索骥完成修补,直至 APK 完整可用。
> **来源**:趣智校园 6.5.28(包名 com.klcxkj.zqxy)实战总结,2026-09。脱壳工具:56.al;操作环境:MT 管理器 + MuMu 模拟器(Android 12 x86_64,houdini 转译 arm64)。
> **总原则**:不确定的行为先实测(抓日志/复现),不要凭空猜想;崩溃一个修一个,但每次都要挖系统性根因——一处模板修复往往惠及全 APK。

---

## 一、前置知识与初始状态

### 1.1 易盾加壳结构
- APK 的 `classes.dex` 是壳(`com.netease.nis.wrapper.*` 30 个类 + 解密器 `a.auu.a`),真代码在运行时解密。
- 真实 Application 类(如 `com.klcxkj.zqxy.app.MyApp`)被壳的 `MyApplication` 顶替。

### 1.2 脱壳操作(人工前置步骤,AI 接手前的状态)
1. MT 管理器对 APK **去除签名**(得到 kill_sign 版)。
2. 56.al 上传脱壳,产出脱壳 dex(本例 11 个:classes3~13,~89MB)。
3. 脱壳 dex **追加**放进原 APK(原 classes.dex/classes2.dex 保留,新 dex 重命名为 classes3.dex~classes13.dex——加载器顺序探测,编号必须连续)。
4. **替换入口**:manifest 的 `android:name` 从 `com.netease.nis.wrapper.MyApplication` 改为脱壳附带的 txt 里给的原入口(本例 `com.klcxkj.zqxy.app.MyApp`)。
5. 此时 APK **可以安装但无法运行**——开始 AI 修补。

### 1.3 工具链要求
- **MT 管理器 APK MCP**(在模拟器内跑 MT,PC 通过 MCP 控制):`mt_apk_open`(temporary=false 建持久工作区)→ `mt_apk_edit_open`(编辑会话)→ `mt_apk_read_text`(读 smali/manifest)→ `mt_apk_edit_text`(带 targetVersion 原子编辑)→ `mt_apk_build`(sign=true,V1/V2/V3)。
- **adb**(MuMu 网络 adb:`adb -s 127.0.0.1:16384`)。
- 本地 Python(dex 结构手术、zip 重打包)。
- 安装:`adb shell pm install -r /storage/emulated/0/MT2/mcp/xxx.apk`(PC 侧 adb install 不认设备路径)。

### 1.4 修复总路线(按序推进)
```
阶段1 dex 结构修复(不通这个 ART 直接拒载)
 → 阶段2 native 桩重建(易盾方法抽取,启动链崩溃)
 → 阶段3 泛型 Signature 丢失修复(网络回调/解析全崩)
 → 阶段4 运行时注解丢失修复(@Subscribe/@SerializedName 等)
 → 阶段5 JNI 签名校验 patch(so 内证书比对)
 → 阶段6 剥离易盾特征 + 按需去广告/去更新
 → 阶段7 全量回归 + 诊断日志清除出正式版
```

---

## 二、阶段 1:dex 结构修复(56.al 的系统性 bug)

### 2.1 四类损伤(11 个 dex 全有)
1. **map_list 重复 TYPE_LIST 条目**:相邻两个 type_list 区域被写成两个 map 条目。ART `CheckMap()` 用 bit mask 去重,遇重复拒载整个 zip 的所有 dex。
   修复:合并 count、删第二个条目(文件缩短 12 字节,同步改 header file_size/data_size,重算 SHA1+adler32)。前提校验两区域物理连续。
2. **encoded_catch_handler_list 塞入垃圾字节**:锚点(handler_off 指向的 handler)干净,锚点之间被塞碎片,顺序解析失步。
   修复:只保留被引用 handler 重排成紧凑流,用 dummy handler(`00 00`)**等长填充**原区域(不能缩短,否则偏移全错),重写所有 try_item 的 handler_off。
3. **annotation 四段(ANNOT_DIR/ANNOT_SET/ANNOT_ITEM/SET_REF_LIST)的 map 计数/偏移是编造的**(如"162 个 set 挤在 16 字节里")。
   修复:全部剥离——class_def 的 annotations_off 置 0 + 删 4 类 map 条目。运行时注解丢失由阶段 4 兜底。
4. **段间 padding 非零**:ART `CheckPadding()` 要求为 0。
   修复:整段清零死亡数据区。

### 2.2 关键规范(曾踩大坑,务必按此写解析器)
- **encoded_value 类型码表**(低 5 位 type,高 3 位 arg):
  `0x00 BYTE / 0x02 SHORT / 0x03 CHAR / 0x04 INT / 0x06 LONG / 0x10 FLOAT / 0x11 DOUBLE / 0x15 METHOD_TYPE / 0x16 METHOD_HANDLE / 0x17 STRING / 0x18 TYPE / 0x19 FIELD / 0x1a METHOD / 0x1b ENUM / 0x1c ARRAY / 0x1d ANNOTATION / 0x1e NULL / 0x1f BOOLEAN`
  **脱壳 dex 的 encoded_value 不需要动**——数据是对的,不要"转码"。
- **catch_handler 语义**(ART `CheckAndGetHandlerOffsets`):sleb `sz`——`sz>0` 读 sz 对 (type_idx, addr);`sz<=0` 读 |sz| 对 + 1 个 catch_all_addr。
- **对齐规则**:code_item/type_list 4 字节对齐(对齐 padding 必须为 0);string_data/class_data/encoded_array/annotation 1 字节对齐(**不要**手贱 align4);MUTF-8 按 NUL 扫(uleb 长度是 UTF-16 数≠字节数)。
- **性能坑**:Python 里 `uleb(bytes(data), pos)` 每次复制整个 9MB dex 会卡死——直接传 bytearray。

### 2.3 验证方法
- 双脚本交叉验证:map 结构体检 + 四大段(STRING_DATA/CLASS_DATA/CODE_ITEM/ENC_ARRAY)计数 vs 引用图。
- 装机后 `adb logcat -d | grep "Zip open failed"`——**dex 校验错误只在主缓冲区,不在 crash 缓冲区**。

---

## 三、阶段 2:native 桩重建(易盾方法抽取)

脱壳后约 2000+ 方法是 `public native`(真代码被抽走)。不可能全重建,策略:**启动链/点击链上逐个"去 native 化 + 最小实现",崩溃一个修一个**。

### 3.1 ViewBinding Activity 的 onCreate 模板(90% 页面适用)
```
1. mt_apk_dex_outline_class 读目标类:确认 super(找最近有 onCreate 的祖先——
   BaseDeviceActivity/BaseModelActivity 有自己的 onCreate,必须正确 invoke-super;
   BasePrepaidActivity/BaseNetActivity 没有→用 BaseActivity)、binding 字段、
   initView/initData 是否真存在(MT 编译不校验方法存在,写错运行时 NoSuchMethodError)
2. 模板:
   invoke-super {p0, p1}, <祖先>;->onCreate(Landroid/os/Bundle;)V
   v0 = XxxBinding.c(getLayoutInflater())          # 混淆后 inflate 统一叫 c(LayoutInflater)
   iput-object v0, p0, ->binding字段
   setContentView(v0.b())                          # getRoot 统一叫 b(),返回类型逐类核实
   [c1() 协议预勾选 / k4(intent) 读设备信息 ...按类补]
   initData()  →  initView()                       # 顺序:14/16 类是 initData 先建 adapter
3. 每类必查三类漏调(★ 最大的坑,桩只救骨架):
   - 数据加载方法全类无调用者 → onCreate 末尾补调(样例:Y1/s2/v1/z1/C1/b5)
   - 页面独立初始化(h2 扫码/k4 设备)→ 照抄该类自己的 onNewIntent 镜像
   - 静态字段初始值丢失(如 boolean 标志恒 false)→ onCreate 补赋值
```

### 3.2 非 ViewBinding 变体
- findViewById 型(如 MainActivity/Html5/ScanDeviceMac):`setContentView(<layout ID>)`。
- **布局 ID 定位法**:initView 里 findViewById 的 R$id → `mt_apk_resource_xref`(scope=axml)→ res/xxx.xml → `resource_table_file_paths` 反查资源 ID。
- 透明跳转页无 binding:super + 路由方法(如 PrepaidLogin 的 v1:token 检查分支)。
- super=Activity 的(WXPayEntry/CmbPayControl/TopOnSplash):invoke-super Landroid/app/Activity;。

### 3.3 寄存器坑(VerifyError 专业户,写 smali 必背)
1. **参数占帧尾**:`.registers 3` 的实例方法 p0=v1;`new-instance v0` 会覆盖 this → 用 `.registers 4+`。
   - 实战实例:`.registers 3` 的实例方法唯一空闲寄存器是 **v0**(p0=this=v1,p1=参数=v2)。想用它插 `const-string` 日志若误用 v1,把 this 覆盖成字符串 → 类级 `VerifyError: cannot access instance field ... from object of type String`。正确姿势:v0 先装 tag 打日志,再 `iget-object v0, p0` 复用同一寄存器,不用涨 `.registers`。
2. **invoke-X {寄存器列表} 长度 = 参数个数 + 1**(this/对象本身),多传一个运行时 VerifyError("expected 2 argument registers")。
3. **MT 方法级 locator 的 targetVersion 老校验失败** → 改用 `dex_class:` 类级 locator + replace_match。
4. **smali `if-eq` 是"相等则跳"、`if-ne` 是"不等则跳"**——写分支先想清楚方向,写反=整段逻辑失效且无报错。

---

## 四、阶段 3:泛型 Signature 全部丢失(最深的系统性损伤)

脱壳剥离了所有 class 的 Signature(泛型)attribute,连 Gson 自家 TypeToken 都没有。损伤分四层连锁:

| 层 | 症状 | 修复模板 |
|---|---|---|
| ① 网络回调基类拿不到泛型 | `LinkedTreeMap cannot be cast to XxxResponse` | 改回调基类(如 ti/b、gi/c)构造的 catch fallback:反射 `getDeclaredMethods()` 找非 synthetic 单参数方法(如 f/j),取其参数类型赋给泛型字段。**一处惠及全 APK 数百子类** |
| ② `new TypeToken<...>(){}` 匿名子类构造即崩 | `Class cannot be cast to ParameterizedType` | 替换为 `TypeToken.getParameterized(List.class, Bean.class).getType()` 静态工厂 |
| ③ 泛型类自身 `<T>` 声明也丢 | `IllegalArgumentException: requires 0 type arguments` | raw Class 直接解析(`const-class` 传给 Gson),data 字段按 raw List 解析 |
| ④ raw List 元素消费崩 | Adapter 里 LinkedTreeMap CCE | **惰性重绑**:改 Response 的 `getData()`——首元素 instanceof LinkedTreeMap 时 `li/c.e(data)` toJson 回串 → `getParameterized(List, Bean).getType()` 反解回写(需 `.registers 5→6`) |

**诊断指纹**:logcat System.err 的 `ClassCastException: Class cannot be cast to ParameterizedType`(catch 打印非崩溃)= 附近有 TypeToken 待修;某 SharedPreferences 键恒空 = 写入回调的 TypeToken 崩了。

---

## 五、阶段 4:运行时注解丢失(@SerializedName 家族)

注解和 Signature 一起被剥。三类影响:

1. **@SerializedName 丢失** → JSON 键≠字段名时 Gson 静默填 null。
   **修复(键名归一化)**:在 Gson 解析入口(如 `li/c.c(String, Class)`)按目标 Class 分支,解析前对 json 串做带引号键替换:
   ```smali
   const-string v0, "\"服务器键\""
   const-string v1, "\"bean字段名\""
   invoke-virtual {p0, v0, v1}, Ljava/lang/String;->replace(...)
   ```
   带引号模式不会误伤值内容。**强烈建议做成多类共享分支**(if-eq 链判 Class)+ 集中键表,后续新增类只加一行判断。
   实战键表(订单/推送类):`orderNo→timeIds`、`preDeductMoney→perMoney`、`deviceSnCode→deviceSncode`、`telephone→telPhone`、`consumeTime→fishTime`、`consumeDate→consumeDT`。
2. **@Subscribe 丢失** → EventBus 注册抛 EventBusException。
   修复:改 SubscriberMethodFinder(vw/n.b)空列表时返回空 List 静默注册(牺牲事件功能换可用性)。
3. **@JavascriptInterface 丢失** → WebView JS bridge 不可见,页面按钮死链。
   修复:给 bridge 方法补 `.annotation runtime Landroid/webkit/JavascriptInterface;`。

---

## 六、阶段 5:JNI 签名校验(so 逆向 patch)

重签名后 native 校验必挂。以 libklcxkjencry.so 为例:
- `checkSignature(Context)`:读 APK 签名(GET_SIGNATURES/GET_SIGNING_CERTIFICATES 两代 API)与 so 内置原版证书 DER 十六进制 + 包名比对,全过才写 .bss 标志=1。
- 标志为 0 时:`getSk()` 返假 salt、`signParams()` 直接返 "error_signature" 忽略输入。
- **注意**:Java 层没人调 checkSignature(调用点在被抽走的方法里)→ 标志初始恒 0。
- **修复(等长指令替换)**:把读标志的 `ldrb wN,[xN,off]` patch 成 `movz wN,#1`(arm64)/`movs rN,#1`(v7a Thumb)。每处 4 处(getSk/signParams×两架构)。等长替换零副作用。
- **诊断**:给签名函数插 `Log.d("DBGSIGN", 拼接串)`,logcat 看假 salt 实锤。

---

## 七、阶段 6:MQTT 长连接与消息键名(网控设备核心)

网控设备(4G 设备,非蓝牙)靠 MQTT 推送切换 UI 状态,损伤有两处:
1. **绑定方法无调用者**(原版 onCreate 被抽走,桩漏调):页面的 MQTT 绑定方法(如 s3():new service/a + 注册回调 + 订阅 `app_downRate_<tel>`/`app_shutdownOrder_<tel>`/`app_uploadData_<tel>` + bindService 拉起 MQTTService)全类无人调 → MQTTService 从不启动 → 状态切换全靠 5 秒倒计时 HTTP 轮询,体感极慢。**修复:onCreate 末尾补调 s3()**。验证:`dumpsys activity services` 见 paho MqttService + `netstat` 见 1883 ESTABLISHED。
2. **MQTT 消息键名失配**(@SerializedName 家族病):消息(DownRate/CloseOrder/Consume 推送)与 HTTP 响应用同一套服务器键名——统一在 `li/c.c` 键归一化收口即可同时覆盖两条路径(见阶段 4 的共享分支)。

---

### 7.3 网控(4G)设备识别与分发——先 4G、后蓝牙

网控设备(饮水/公寓洗澡等的 4G 控制板)与蓝牙设备共用同一入口,靠服务器字段区分。注解丢失后这些字段解析不出,设备会被当成 BLE 设备去连(真机表现:一直"蓝牙连接中请稍等"然后"蓝牙连接失败";原版则是"连接中"快连、免蓝牙)。三个要点:

1. **键映射必须覆盖全部枚举值**:服务器 `"communicationTypeId"`(4=纯网控/5=网控+蓝牙双模)+ `"onlineStatusId"` 是 @SerializedName 映射到客户端 `devTypeStatus`/`isOnline` 的。只映射 `:4` 会让 `:5` 设备(如公寓洗澡)devTypeStatus=0 误走 BLE——补 `"communicationTypeId":5→"devTypeStatus":5` + `"onlineStatusId":1→"isOnline":1`。
2. **分发逻辑**:`devTypeStatus==4` 或(`==5` 且 `isOnline==1`)→ 网控页(Net,显示"连接中");否则 → 蓝牙页(BLE)。原版设计是 4G 优先——Net 页网络不可用时弹"设备网络不可用,是否切换为蓝牙模式"。
3. **SN 型设备兜底**:旧接口兜底/本地缓存拿不到 communicationTypeId → devTypeStatus=0。SN 型网控设备的特征:snCode/devMac 以 `86` 开头(IMEI/SN,假 MAC 由 SN 拆分如 `86:60:61:36:76:84`)。在分发器加 `startsWith("86")` 强制进网控路径,一处兜底覆盖所有解析路径。

设备名右侧图标按 devTypeStatus 渲染(N3()/ImageSpan"图标"占位符):0→蓝牙图标、4→4G 徽标、5→4G+蓝牙双图标。

---
## 八、易盾特征剥离(收尾)

1. 删 6 个壳文件:classes.dex(壳)、classes2.dex(MT 去签辅助)、lib/*/libnesec*.so×4。
2. **删前四项验证**:manifest 无 netease/KillerApplication 组件;dex_names 搜 netease 零命中;smali 搜壳类引用全在壳内部;dex_strings 搜 nesec 零命中。
3. **★ dex 必须重编号连续**:删 classes.dex/classes2.dex 后,classes3→classes.dex、classes4→classes2...(加载器顺序探测,遇缺即停,不连续=全部不加载)。
4. MT MCP 删不了二进制条目 → 本地 Python zip 手术 → push 回 → MT open+edit_open+build(sign=true)。

---

## 九、通用工作流与技巧

### 9.1 单点修复循环
```
读 outline(类结构) → 读类全文(dex_class locator,别用 dex_method——targetVersion 老失配)
→ replace_match 编辑 → build(sign=true) → pm install -r → 点链路 → logcat 看下一个崩溃
```

### 9.2 诊断日志(用完立刻删!忘删会变成用户可见的 bug)
- 网络响应:回调基类的方法开头插 `const-string v0,"DBGJSON"; invoke-static {v0,p1}, Landroid/util/Log;->d(...)`(寄存器够不用改 .registers)。
- 自定义点同理(DBGSIGN/DBGCLICK/DBGSCAN/DBGH5/DBGMQTT)。`adb logcat -s <TAG>` 查看。
- 正式版前 smali 搜 `"DBG` 确认零残留(普通搜 DBG 会误命中广告 SDK base64)。

### 9.3 崩溃抓取时序(★重要)
用户手动操作后隔一段再查,crash 缓冲区常已空。正确姿势:`adb logcat -c` 清空 → 复现操作 → **立即** `adb logcat -d -b crash` + `adb logcat -d | grep FATAL`。

### 9.4 UI 自动化
- `uiautomator dump` 拿控件真实坐标(别信旧坐标);文本不可点的行找行尾 clickable ImageView。
- Toast 文本抓不到 → DBGJSON 看响应 JSON。
- ⚠ 判断"真机看不到应用日志"前先实测:本工程 Android 16(vivo)真机 `adb logcat -d` 能读到应用 tag 与 `Displayed ...Activity` 切换记录,曾被误判为 ROM 抑制。真机确实读不到时,退而抓系统级 crash 缓冲区。

### 9.5 配置/项目数据有版本缓存
修完解析逻辑后旧缓存可能不重拉(版本串没变):`am force-stop` + `rm shared_prefs/xxx.xml` + 重启。

---

## 十、收尾清单
- [ ] 全部 native onCreate 桩清零(编辑会话内搜 `.method public native onCreate` = 0 命中)
- [ ] DBG 日志全移除(smali 搜 `"DBG` 零命中)
- [ ] 冷启动 → 主页渲染 → 各主链路(登录/扫码/设备/充值/退款/账单)回归
- [ ] 真机装机复测(MQTT/蓝牙/BLE 真实链路)
- [ ] 更新工作笔记(活文档:每确认一次修复有效,必须回来更新修复表)
