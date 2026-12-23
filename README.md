# 趣智校园 6.5.28 去广告精简版 / QzxySlim

> 非官方逆向学习项目，与趣智校园开发方及深圳市凯路创新科技有限公司无关。  
> 本项目不分发官方原版 APK，不提供伪造充值、篡改余额或绕过服务端计费的功能。

[![Release](https://img.shields.io/badge/release-v1.0.0-blue.svg)](#下载)
[![Android](https://img.shields.io/badge/Android-7.0%2B-green.svg)](https://android.com)
[![ABI](https://img.shields.io/badge/ABI-arm64--v8a-orange.svg)](#已知限制与风险)

## 项目定位

本项目记录对 **趣智校园（`com.klcxkj.zqxy`）** 的逆向分析，并提供一个基于公开修复基座制作的 **6.5.28 去广告精简独立版 APK**。

需要先说明：

- 用户提供的原始样本是 **6.5.31（681）**，使用 **网易易盾** 加固，真实 DEX 在 native 保护下动态解密；
- 本轮**没有完成 6.5.31 的独立脱壳重打包**；
- 独立精简版基于公开的 **6.5.28 fix92 修复基座**，因此缺少 6.5.31 的新增功能；
- 如果需要保留 6.5.31 最新功能，请使用“官方原版 + LSPosed 去广告模块”的方式，详见下文。

## 预览

| 登录页 | 帮助中心 H5 |
|---|---|
| ![登录页](login.png) | ![帮助中心](help.png) |

## 成果

| 项目 | 结果 |
|---|---|
| 精简版体积 | **119.07 MB** |
| 6.5.28 修复原版体积 | 188.26 MB |
| 相对修复原版缩减 | **-36.75%** |
| 相对原始 6.5.31 样本 | **-39.49%** |
| 包名 | `com.klcxkj.zqxy` |
| 基础版本 | 6.5.28 / versionCode 678 |
| 支持 ABI | 仅 `arm64-v8a` |
| 签名 | APK Signature Scheme v2 / v3 |
| SHA-256 | `98A4F0D89E288CEC62E53692D0A005243E94D06BF77C87F6FD77DBD129531348` |

### 精简版改动

1. 关闭 TopOn / AnyThink 聚合广告 SDK 初始化；
2. 关闭穿山甲 / GroMore 直连广告 SDK 初始化；
3. 关闭京准服务广告 SDK 初始化，隐藏对应广告容器；
4. 删除全部 `armeabi-v7a` 原生库（88 个 `.so`）；
5. 删除 22 个广告相关 `arm64-v8a` 原生库；
6. 删除 51 个广告 / 易盾残留 assets；
7. 使用 `zipalign -p 4` 做 4 KB 页对齐后重新签名。

## 原始 6.5.31 架构速览

| 项目 | 值 |
|---|---|
| 包名 | `com.klcxkj.zqxy` |
| 版本 | 6.5.31 / 681 |
| minSdk / targetSdk / compileSdk | 24 / 31 / 34 |
| 入口 Activity | `com.klcxkj.zqxy.ui.splash.SplashActivity` |
| 原始大小 | 196,784,025 字节（187.67 MiB） |
| SHA-256 | `9ED7288AE8C5BC7A24013A73960B572BC5DE11728F87917501D800CA5D086803` |
| 清单组件 | 530 Activities / 77 Services / 27 Receivers / 48 Providers / 72 Permissions |
| 原始 ZIP | 7,853 项，解压约 202.9 MB |
| 原始 ABI | `armeabi-v7a` + `arm64-v8a`，各 98 个 `.so` |

加固特征：

- Manifest 的 `android:name` 为 `com.netease.nis.wrapper.MyApplication`；
- 主 `classes.dex` 是网易易盾壳，仅约 **30 个壳类**，尾部为加密载荷；
- 真实入口为 `com.klcxkj.zqxy.app.MyApp`，继承 `androidx.multidex.MultiDexApplication`；
- 运行时由 native 解密业务代码，并存在反调试 / 自定义可执行内存段；
- Frida spawn/attach 和早期内存扫描没有稳定拿到 6.5.31 完整真实 DEX。

## 6.5.28 修复基座

公开来源：[MT 论坛 thread-172614](https://bbs.binmt.cc/thread-172614-1-1.html) 的“网易易盾修复安装包指导文档和成品”。

- 包名：`com.klcxkj.zqxy`
- 版本：6.5.28 / 678
- 真实入口：`com.klcxkj.zqxy.app.MyApp`
- 11 个 DEX，共约 **90,172 个类**
- 清单组件：492 Activities / 75 Services / 27 Receivers / 42 Providers / 71 Permissions
- 已去网易易盾壳，无 `libnesec.so`
- fix92 修正了“4G 网控设备被误判为蓝牙设备”的问题
- 签名证书为 Android Debug 公钥，不是官方签名

### 6.5.28 修复基座的业务与 SDK 构成

- 业务：登录、绑定学校、扫码识别设备、蓝牙/4G 控设备、洗澡/饮水启停、余额、充值、退款、账单、报修、消息、任务中心、H5 帮助等。
- 基础：支付、推送、统计、客服、地图/定位、设备扫描、数据库加密、音视频。
- 主要第三方包：`com.alipay`、`com.alibaba`、`com.qiyukf`、`com.anythink`、`com.byazt`、`com.bytedance`、`com.kwad`、`com.beizi`、`com.tianmu`、`com.yfanads`、`com.meishu`、`com.octopus`、`com.sigmob`、`com.jd`、`com.baidu` 等。

### 广告生态

公开运行时研究 [QzxyAdBlock](https://github.com/chenzhengyuan2351/QzxyAdBlock) 与本轮静态分析表明：

- 聚合层为 **TopOn / AnyThink**，下挂约 15 家广告网络；
- 广告形态包括开屏、插屏、原生/信息流、横幅、激励视频、摇一摇跳转、洗澡页广告位、任务中心广告、直播/外卖卡片等；
- 直接按包名删除广告类会导致回调饥饿、页面卡死或误删正常业务，因此本项目采用“关闭初始化 + 删除广告库/资源”的保守方案。

## 去广告实现

主要修改以下 smali 入口：

| 文件 / 方法 | 处理 |
|---|---|
| `wh.g.D(Application, String)` | 仅保存上下文，不再调用 `ATSDK.init`、`TTATInitManager` |
| `xh.a.m(Application)` | 空方法，不再调用 `TTAdSdk.init/start` |
| `JGXFAdvManager.b(Context)` | 空方法，不再初始化 `JZAdSdk` |
| `JGXFAdvManager.c/d/e(...)` | 广告容器直接 `setVisibility(GONE)`，不创建 `JZServiceAd` |

补丁脚本：[`patch_slim_smali.py`](patch_slim_smali.py)。

原生库与 assets 裁剪清单见 [逆向分析与精简报告](逆向分析与精简报告.md)。

## 本机验证

环境：LDPlayer9 Android 9（x86_64，带 ARM 转译）。

已验证：

- `apksigner verify`：v2 / v3 签名通过；
- `zipalign -c -p 4`：通过；
- `adb install`：成功；
- `pm clear` 后冷启动：进入 `LoginCodeActivity`，显示手机号验证码登录页；
- 账号密码登录页：可打开；
- 帮助中心：打开 `H5Activity`，可见帮助中心列表；
- 未出现主进程 `FATAL EXCEPTION`；
- 冷启动后不再生成 `files/anythink`、`files/pangle_*`、`files/jgxf` 等广告目录。

### 未用真实账号验证

- 真实手机号登录与绑定学校；
- 扫码、蓝牙/4G 设备连接；
- 洗澡 / 饮水启停；
- 余额、充值、退款、账单、报修、消息、任务中心；
- 支付宝 / 微信支付；
- 6.5.31 新增的趣智币积分商城、新版首页、短剧等。

公开帖作者对 6.5.28 fix92 的记录可作为参考，但不能替代真实账号回归。

## 已知限制与风险

1. **版本不是 6.5.31。** 独立精简版缺少 6.5.28 → 6.5.31 之间的更新。
2. **签名变化。** 微信支付在公开修复记录中因签名校验失败；本精简版同样为新签名，微信支付大概率不可用。
3. **仅 arm64-v8a。** 32 位旧设备无法安装运行。
4. **登录后页面未全量实测。** 去广告后如某些页面仍硬编码加载广告，可能出现空白、超时或崩溃。
5. **不是理论最小包。** 为规避 `NoClassDefFoundError` 与回调死等，广告 SDK 的 DEX 类与大量资源仍然保留。
6. **服务端风控。** 重签包可能被部分接口做签名/渠道校验，以服务端行为为准。
7. **没有“无限使用”方案。** 客户端未发现 VIP / 会员 / 次数配额门禁；余额、充值、用水计费和趣智币奖励均由服务端/设备核算，本项目不提供绕过服务端计费的功能。
8. **安装前备份数据。** 签名与官方不同，卸载原版会清除应用数据。

## 6.5.31 用户的替代方案

如果必须保留 6.5.31 最新功能，可在 **Root + LSPosed** 环境下使用适配 6.5.31 的去广告模块：

1. 安装 6.5.31 原版 APK；
2. 安装 `QzxyAdfree-LSPosed-1.4-6.5.31.apk`；
3. 在 LSPosed 中启用模块，作用域勾选“趣智校园”；
4. 强行停止并重新打开趣智校园。

模块来源：[VAIMUSIC/quzhi-adfree](https://github.com/VAIMUSIC/quzhi-adfree)，其公开说明标注已验证 6.5.31。该方案仅去广告，不提供无限余额，且不是独立 APK。

## 下载

由于大文件经当前网页上传通道多次超时，Release 中把精简版 APK 以 **5 MiB 分卷**提供，共 23 个 `.part001`–`.part023`。全部下载到同一目录后合并即可，合并后校验值不变。

- `QzxySlim-6.5.28-arm64-noads.apk.part001` … `.part023`（推荐；合并后 119,074,160 字节）  
  合并后 SHA-256：`98A4F0D89E288CEC62E53692D0A005243E94D06BF77C87F6FD77DBD129531348`
- `QzxyAdfree-LSPosed-1.4-6.5.31.apk`（独立 LSPosed 去广告模块，125,965 字节）  
  SHA-256：`D1970EF597CF8E327CC1FD8474721E1C1B6BEC3A862A617EB1663F18C34A4BB5`
- 6.5.28 修复原版 `QzxyCampus-6.5.28-fix92-base.apk`（188,260,258 字节，SHA-256 `0077EF0E21A0AE9EBACCC70A3283DFC7E8013EED6E729096D6453A05FB1ABCC8`）不再重复上传；请从公开来源 [MT 论坛 thread-172614](https://bbs.binmt.cc/thread-172614-1-1.html) 获取。

### 合并分卷

将全部 `.part001`–`.part023` 放在同一目录，然后 PowerShell 执行：

```powershell
$base = Join-Path $PWD "QzxySlim-6.5.28-arm64-noads.apk"
$out = [IO.File]::Create($base)
Get-ChildItem "QzxySlim-6.5.28-arm64-noads.apk.part*" | Sort-Object Name | ForEach-Object {
    $in = [IO.File]::OpenRead($_.FullName)
    $in.CopyTo($out); $in.Close()
}
$out.Close()
Get-FileHash $base -Algorithm SHA256
```

Linux/macOS：`cat QzxySlim-6.5.28-arm64-noads.apk.part* > QzxySlim-6.5.28-arm64-noads.apk`

合并后 SHA-256 应为 `98A4F0D89E288CEC62E53692D0A005243E94D06BF77C87F6FD77DBD129531348`。完整校验和见 [SHA256SUMS.txt](SHA256SUMS.txt)。

## 仓库结构

```text
qzxy-slim/
├── README.md
├── RELEASE_NOTES.md
├── SHA256SUMS.txt
├── NOTICE.md
├── 逆向分析与精简报告.md
├── 网易易盾脱壳AI修补手册_原帖版.md
├── login.png
├── help.png
├── patch_slim_smali.py
├── verify_final.py
└── create-release.ps1
```

## 复现概要

```powershell
# 1. 用 apktool 解包 fix92 修复基座
java -Xmx6g '-Dfile.encoding=UTF-8' -jar apktool_3.0.3.jar d -f 趣智校园_6.5.28_fix92_signed.apk -o fixed_apktool

# 2. 复制为 slim_apktool，运行 smali 补丁（先修改脚本顶部 root 路径）
python patch_slim_smali.py

# 3. 删除 lib\armeabi-v7a、22 个广告 arm64 库和 51 个广告 assets

# 4. 重建、页对齐、签名
java -Xmx6g '-Dfile.encoding=UTF-8' -jar apktool_3.0.3.jar b slim_apktool -o slim_unsigned.apk
zipalign.exe -f -p 4 slim_unsigned.apk slim_aligned.apk
apksigner.jar sign --ks slim.keystore --ks-key-alias slimkey --ks-pass pass:android --key-pass pass:android --out slim_signed.apk slim_aligned.apk
```

详细步骤与踩坑记录见 [逆向分析与精简报告.md](逆向分析与精简报告.md)。

## 参考与致谢

- MT 论坛修复记录（6.5.28 fix92 基座与修复手册）：  
  https://bbs.binmt.cc/thread-172614-1-1.html
- QzxyAdBlock：趣智校园去广告与运行时分析：  
  https://github.com/chenzhengyuan2351/QzxyAdBlock
- VAIMUSIC/quzhi-adfree：适配 6.5.31 的 LSPosed 去广告模块：  
  https://github.com/VAIMUSIC/quzhi-adfree
- 公开修复版作者及手册作者、相关开源分析者。

## 免责声明

本项目仅供 Android 逆向、APK 结构分析与学习交流。

- 请支持并使用正版应用；
- 请勿将本项目用于商业分发、恶意用途或绕过服务端计费；
- 修复基座来自公开论坛分享，签名与官方不同，作者不对数据丢失、账号风控、支付失败或设备异常负责；
- 如相关权利方认为内容不当，请联系删除。
