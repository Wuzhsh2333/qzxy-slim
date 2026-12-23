# QzxySlim v1.0.0 — 趣智校园 6.5.28 去广告精简版

> 非官方逆向学习项目。不是 6.5.31 的独立重打包版。

## 本次发布

- 独立去广告精简版基于公开的 **6.5.28 fix92** 修复基座制作，包名 `com.klcxkj.zqxy`，版本 6.5.28（678）。
- 体积：**119,074,160 字节（约 113.56 MiB）**，比修复原版 188.26 MB 缩小 **36.75%**。
- 仅保留 `arm64-v8a`：移除全部 88 个 `armeabi-v7a` `.so`。
- 关闭 TopOn/AnyThink、穿山甲/GroMore、京准服务广告的初始化；隐藏京准广告容器。
- 删除 22 个广告相关 arm64 `.so` 和 51 个广告 / 易盾残留 assets。
- 使用 APK Signature Scheme v2/v3 重新签名，`zipalign -p 4` 验证通过。

## 本机验证范围

已在 LDPlayer9 Android 9（x86_64 + ARM 转译）验证：

- 签名与页对齐通过；
- 安装、清空数据后冷启动成功；
- 进入手机号登录页，密码登录页可打开；
- 帮助中心 H5 可打开；
- 无主进程 FATAL，冷启动后不再生成 `files/anythink`、`files/pangle_*` 等广告目录。

未用真实账号验证：登录、扫码、蓝牙/4G 设备连接、洗浴/饮水启停、余额、充值、退款、账单、消息、任务中心及支付。

## 已知限制

1. 独立版为 **6.5.28**，缺少 6.5.31 的积分商城、新版首页、短剧等更新。
2. 新签名与官方不同，微信支付大概率因签名校验失败；支付宝需自行实测。
3. 仅支持 arm64-v8a。
4. 广告 SDK 的 DEX 类与大量资源仍保留，避免直接删类导致业务崩溃；因此不是理论最小包。
5. 未发现可可靠利用的客户端“无限余额 / 无限热水”漏洞；本项目不提供服务端计费绕过。
6. 6.5.31 可采用“官方原版 + LSPosed 去广告模块”的方案，需要 Root + LSPosed。

## Release 资产

由于当前网络环境上传大文件多次超时，精简版 APK 被切成 **23 个 5 MiB 分卷**（最后一片略小），全部放在本 Release：

| 文件 | 大小（字节） | SHA-256 |
|---|---:|---|
| `QzxySlim-6.5.28-arm64-noads.apk.part001` … `.part023` | 合并后 119,074,160 | 合并后 `98A4F0D89E288CEC62E53692D0A005243E94D06BF77C87F6FD77DBD129531348` |
| `QzxyAdfree-LSPosed-1.4-6.5.31.apk` | 125,965 | `D1970EF597CF8E327CC1FD8474721E1C1B6BEC3A862A617EB1663F18C34A4BB5` |

6.5.28 修复原版（188,260,258 字节，SHA-256 `0077EF0E21A0AE9EBACCC70A3283DFC7E8013EED6E729096D6453A05FB1ABCC8`）不再重复上传；请从公开来源 https://bbs.binmt.cc/thread-172614-1-1.html 获取。

## 合并分卷与安装提示

先备份数据；由于签名不同，需要卸载官方版或其他修复版后再安装。卸载会清除应用数据。

将全部 `.part001`–`.part023` 下载到同一目录，PowerShell 执行：

```powershell
$out = [IO.File]::Create("$PWD\QzxySlim-6.5.28-arm64-noads.apk")
Get-ChildItem "QzxySlim-6.5.28-arm64-noads.apk.part*" | Sort-Object Name | ForEach-Object {
    $in = [IO.File]::OpenRead($_.FullName)
    $in.CopyTo($out); $in.Close()
}
$out.Close()
Get-FileHash ".\QzxySlim-6.5.28-arm64-noads.apk" -Algorithm SHA256
```

Linux/macOS 用 `cat QzxySlim-6.5.28-arm64-noads.apk.part* > QzxySlim-6.5.28-arm64-noads.apk`。合并后 SHA-256 必须为 `98A4F0D89E288CEC62E53692D0A005243E94D06BF77C87F6FD77DBD129531348`，然后：

```powershell
adb uninstall com.klcxkj.zqxy
adb install "QzxySlim-6.5.28-arm64-noads.apk"
```

## 来源与声明

- 修复基座：https://bbs.binmt.cc/thread-172614-1-1.html （fix92）
- 6.5.31 LSPosed 去广告模块：https://github.com/VAIMUSIC/quzhi-adfree （v1.4）
- 运行时分析参考：https://github.com/chenzhengyuan2351/QzxyAdBlock

本项目仅供逆向学习交流，请支持正版。详见仓库 `NOTICE.md` 和 `README.md`。
