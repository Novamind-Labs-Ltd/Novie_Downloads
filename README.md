# Novie_Downloads

Novie 的公开下载仓库，用于分发安装包，以及 macOS 和 Windows 各自的签名更新清单。源码开发仓库保持私有。

## 环境目录

```text
dev/appcast.xml            DEV macOS 更新清单
uat/appcast.xml            UAT macOS 更新清单
uat/windows-appcast.xml    UAT Windows 更新清单
prod/appcast.xml           PROD macOS 更新清单
prod/windows-appcast.xml   PROD Windows 更新清单
```

各环境使用独立的签名更新清单，发布状态以对应的 `appcast.xml` 和版本 Release 为准。

## 仓库文件和客户端更新地址

Git 中的文件与 GitHub Release 附件是两份独立的内容。提交或推送 `dev/appcast.xml`，不会自动创建名为 `dev-updates` 的 Release，也不会自动上传它的附件。

客户端使用的固定地址规划如下；只有创建相应 Release 并上传 `appcast.xml` 附件后，这些地址才会生效：

| 环境 | 仓库中的源文件 | 托管清单的 Release Tag | 客户端固定地址 |
| --- | --- | --- | --- |
| DEV | [dev/appcast.xml](dev/appcast.xml) | `dev-updates` | [DEV 更新入口](https://github.com/Novamind-Labs-Ltd/Novie_Downloads/releases/download/dev-updates/appcast.xml) |
| UAT | [uat/appcast.xml](uat/appcast.xml) | `uat-updates` | [UAT 更新入口](https://github.com/Novamind-Labs-Ltd/Novie_Downloads/releases/download/uat-updates/appcast.xml) |
| PROD | [prod/appcast.xml](prod/appcast.xml) | `prod-updates` | [PROD 更新入口](https://github.com/Novamind-Labs-Ltd/Novie_Downloads/releases/download/prod-updates/appcast.xml) |

### Windows 更新清单

Windows 使用独立的签名清单，不与 macOS 共用（见 Novie_CP_daemon ADR 0147）。Windows 清单作为 `windows-appcast.xml` 上传到同一个通道 Release；安装包放在独立的 `<环境>-windows-v<版本>` Release，例如 `uat-windows-v0.1.4`，不与 macOS 和 Apple Business 的 `<环境>-v<版本>` 混用。

| 环境 | 仓库中的源文件 | 托管清单的 Release Tag | 客户端固定地址 |
| --- | --- | --- | --- |
| DEV | [dev/windows-appcast.xml](dev/windows-appcast.xml) | `dev-updates` | [DEV Windows 更新入口](https://github.com/Novamind-Labs-Ltd/Novie_Downloads/releases/download/dev-updates/windows-appcast.xml) |
| UAT | [uat/windows-appcast.xml](uat/windows-appcast.xml) | `uat-updates` | [UAT Windows 更新入口](https://github.com/Novamind-Labs-Ltd/Novie_Downloads/releases/download/uat-updates/windows-appcast.xml) |
| PROD | [prod/windows-appcast.xml](prod/windows-appcast.xml) | `prod-updates` | [PROD Windows 更新入口](https://github.com/Novamind-Labs-Ltd/Novie_Downloads/releases/download/prod-updates/windows-appcast.xml) |

Windows 清单由 Novie_CP_daemon `windows-public-signing` workflow 的 `appcast` job 在持有该环境签名私钥的 GitHub 环境中生成和签名；不要手工编辑已签名的清单。每个清单最多保留 20 个条目。

这些入口分别更新，不使用全仓库的 `latest` 为客户端选择环境。

## 安装包下载链接填在哪里

下载链接属于对应环境清单中版本条目的 `enclosure` 元素的 `url` 属性：

```xml
<!-- 字段示意，不是可直接发布的完整更新清单。 -->
<enclosure
  url="安装包在公开 Release 中的实际下载地址"
  length="安装包的实际字节数"
  type="application/octet-stream"
  sparkle:edSignature="发布工具生成的真实安装包签名"
/>
```

完整条目还需要真实的应用构建版本、显示版本、环境和平台约束等信息。使用客户端所信任密钥对应的发布工具生成安装包签名，并按客户端的签名清单要求签署整个 appcast；不要把上述占位值当作发布数据。

清单和它指向的安装包都需要允许最终用户访问。把公开清单指向私有源码仓库的 Release 附件，不能让无权限用户下载该附件。

## 当前 DEV 版本

Novie Desktop APP DEV 1.0.41 适用于 macOS 14 或更高版本的 Apple Silicon Mac，与 Windows DEV 1.0.41 由同一次 `desktop-release` 运行（51233035125）从 Novie_CP_daemon 的 `4a1b2bc` 构建，两个平台使用同一个版本号（ADR 0153）。`4a1b2bc` 是 DEV 1.0.40 的测试分支加上 NOV-7515 的又一处修复（保存在 `chenbinzhou/nov-7515-dev-1.0.41-build`），NOV-7515 本身仍在 PR #306 中评审。本版修复：通过 App 菜单卸载后重新安装，开机自启不会恢复；现在卸载时会连同登录项一起重置“已设置过”的记录，重装后首次从“应用程序”启动会重新开启登录项，并在系统日志 `com.novie.app`（类别 `LoginItem`）中记录每次判断（NOV-7515、ADR 0164 第 5 条）。其余与 1.0.40 相同：开机时后台更新用的副本以新实例打开正式 App 后退出；副本与正式 App 版本不一致时会被重新复制；每次登录时在菜单栏显示 Novie 图标（NOV-7515、ADR 0164），并包含 `dev` 上工具遥测中的 MCP 工具名和会话工作负载（NOV-7046、ADR 0162）。安装包已完成 Developer ID 签名、公证和 stapling；DEV 更新清单由 CI 在 `dev-macos-publish` 环境中用 DEV 私钥签名（ADR 0155）。安装包、校验和和来源记录在 [DEV 1.0.41 Release](https://github.com/Novamind-Labs-Ltd/Novie_Downloads/releases/tag/dev-v1.0.41) 下载，客户端从固定的 DEV 入口读取签名清单；已安装的 DEV 版本会通过后台更新收到此版本。

## 当前 Windows DEV 版本

Novie Desktop APP DEV 1.0.41 适用于 Windows 11 x64，与 macOS DEV 1.0.41 由同一次 `desktop-release` 运行（51233035125）从 `4a1b2bc` 构建，版本号由 Windows 签名 gate 在 DEV macOS 和 Windows 清单中取最高版本后递增（ADR 0148、ADR 0153）。本版的修复只涉及 macOS，Windows 应用除版本号外与 DEV 1.0.40 相同：安装程序会在每次登录 Windows 时启动应用并只在通知区域显示 Novie 图标、不弹出面板，安装确认页会说明这一点以及在“设置 > 应用 > 启动”中关闭的方法（NOV-7515、ADR 0164）；同时包含工具遥测中的 MCP 工具名和会话工作负载（NOV-7046）。安装后会自动启动应用和后台服务，并从固定的 DEV Windows 入口读取独立签名的清单；已安装的 DEV 版本会通过应用内更新收到此版本。安装包和校验和见 [DEV Windows 1.0.41 Release](https://github.com/Novamind-Labs-Ltd/Novie_Downloads/releases/tag/dev-windows-v1.0.41)。

## 当前 UAT 版本

Novie Desktop APP UAT 1.0.22 适用于 macOS 14 或更高版本的 Apple Silicon Mac，与 Windows UAT 1.0.22 由同一次 `desktop-release` 运行（50532662116）从 Novie_CP_daemon main 的 `1236b9e` 构建，两个平台使用同一个版本号（ADR 0153）。发送受控请求前拦截敏感内容并提示员工（NOV-7414）；新增 daemon Memory hooks（NOV-7461）；接受 projectId 为空的提示词策略，并逐项说明失败的检查（NOV-7313）；grpc 升级到 v1.83.1（NOV-7430）。UAT 1.0.20 和 1.0.21 已于 2026-12-18 从更新清单撤回（NOV-7455），本版取代它们；清单中仍保留这两个条目，仅用于版本号递增（NOV-7465），客户端只会更新到最高的 1.0.22。已安装 UAT 1.0.19、1.0.20 或 1.0.21 的电脑会通过后台更新收到此版本；已安装 2026-12-03 撤回的那个 1.0.19 的电脑，请手动安装一次。

安装包已完成 Developer ID 签名、公证和 stapling，同一安装包也发布在 `https://desktop.novamindlabs.ai/releases/uat/v1.0.22/Novie-1.0.22-arm64.dmg`。安装包、校验和和来源记录见 [UAT 1.0.22 Release](https://github.com/Novamind-Labs-Ltd/Novie_Downloads/releases/tag/uat-v1.0.22)。客户端继续从固定 UAT 更新入口读取独立签名的清单。如果旧 UAT 版本的定时检查已经停滞，请手动安装签名包一次，再使用现有后台更新计划。

## 当前 Windows UAT 版本

Novie Desktop APP UAT 1.0.22 适用于 Windows 11 x64，与 macOS UAT 1.0.22 由同一次 `desktop-release` 运行（50532662116）从 Novie_CP_daemon main 的 `1236b9e` 构建，版本号由 Windows 签名 gate 在 UAT macOS 和 Windows 清单中取最高版本后递增（ADR 0148、ADR 0153）。发送受控请求前拦截敏感内容（NOV-7414）、新增 daemon Memory hooks（NOV-7461）、接受 projectId 为空的提示词策略（NOV-7313）、grpc 升级到 v1.83.1（NOV-7430）。UAT 1.0.20 和 1.0.21 已从更新清单撤回（NOV-7455），本版取代它们。安装后会自动启动应用和后台服务，并从固定的 UAT Windows 入口读取独立签名的清单。已安装 0.1.3 至 0.1.12 或 1.0.19 至 1.0.21 的电脑会通过应用内更新收到此版本。安装包和校验和见 [UAT Windows 1.0.22 Release](https://github.com/Novamind-Labs-Ltd/Novie_Downloads/releases/tag/uat-windows-v1.0.22)。更早于 0.1.3 的 Windows UAT 包没有更新公钥，请手动安装一次此版本。

## 当前 Windows PROD 版本

Novie Desktop APP PROD 0.1.4 适用于 Windows 11 x64，是首个 Windows PROD 版本。它从 Novie_CP_daemon main 的 `bded3e8` 构建，使用评审版本号 0.1.4，由公开签名 workflow 完成 Authenticode 签名（运行 48436411857）。安装后会自动启动应用和后台服务，连接 PROD 服务，并从固定的 PROD Windows 入口读取独立签名的清单。安装程序会把每一步写入 `%TEMP%\novie-install.log`。安装包和校验和见 [PROD Windows 0.1.4 Release](https://github.com/Novamind-Labs-Ltd/Novie_Downloads/releases/tag/prod-windows-v0.1.4)。从 DEV 或 UAT 改装 PROD 需要重新配对。

## Claude Team 席位浏览器扩展（DEV）

[Novie Claude Team Seats 0.1.3](dev/browser-extensions/claude-team-seat-sync/0.1.3/novie-claude-seat-sync.zip) 修复 Claude 管理页面尚未就绪时的读取失败，并识别以 `aria-disabled` 标记的成员列表末页。来源为 `Novie_CP_web` 的 `fix/nov-6947-claude-team-sync` 分支、提交 `f25d2de0ccb9e361460007e3ead97b46eb12b553`（NOV-6947）；源码修复见 [Novie_CP_web #504](https://github.com/Novamind-Labs-Ltd/Novie_CP_web/pull/504)。

包的 [SHA256](dev/browser-extensions/claude-team-seat-sync/0.1.3/novie-claude-seat-sync.zip.sha256) 和 [来源及验证记录](dev/browser-extensions/claude-team-seat-sync/0.1.3/provenance.txt) 随版本保留。解压后替换现有扩展目录内的文件，在 Chrome 的扩展页面点击 Reload，再刷新 Novie；这是 DEV 的解压扩展归档。真实浏览器已成功预览 23 个购买席位和 23 位成员；此次验证未创建订阅或修改 Claude 配置。Desktop APP 的更新清单不变。

## 发布顺序

1. 构建并验证对应环境的安装包，完成代码签名、公证和更新签名。
2. 上传安装包到本仓库独立的版本 Release，例如 `dev-v1.2.0`；确认公开下载地址可用。
3. 为该环境生成包含真实下载地址、版本、大小和签名的完整清单，更新对应目录中的文件并提交。
4. 完成该环境的发布批准；PROD 保留人工批准。
5. 在对应的通道 Release（例如 `dev-updates`）上传文件名为 `appcast.xml` 的已签名清单，最后检查固定入口。Windows 发布上传 workflow 生成的 `windows-appcast.xml`，安装包使用 `<环境>-windows-v<版本>` Release；macOS 的 `appcast.xml` 保持不变。

首次托管时，在 GitHub 的 Releases 页面选择 **Draft a new release**，创建通道 Tag，并将 `appcast.xml` 上传至附件区域后发布。后续以同一附件名替换该通道的清单。不要仅将下载链接粘贴进 Release 的说明文本。

**固定通道附件必须允许更新。** 如果仓库对新 Release 启用了 Immutable releases，发布后的附件不能替换；不要发布会被锁定的通道清单。应先将清单托管改为 GitHub Pages 或其他支持更新的固定入口，并同步修改客户端配置。安装包的版本 Release 可以保持不可变。

参考：[Sparkle 发布文档](https://sparkle-project.org/documentation/publishing/)、[GitHub Release 管理](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository)、[GitHub 不可变 Release](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases)。

## 自动校验

每个 PR 和推送到 `main` 的提交都会运行 `Validate feeds` workflow（`.github/workflows/validate-feeds.yml`），检查以下内容：

- 每个 `appcast.xml` 和 `windows-appcast.xml` 都是合法的 XML，并声明了 Sparkle namespace。
- 每个清单最多 20 个条目，版本号不重复，`sparkle:channel` 与所在目录一致。
- 每个条目都有 `pubDate`、版本号和硬件要求：macOS 是 `arm64`，Windows 是 `x64`，Windows 条目还要带 `sparkle:os="windows"`。
- `enclosure` 的 `length` 是正整数，`sparkle:edSignature` 是 64 字节签名的 base64，下载地址只指向本仓库的 Release。macOS 的 Tag 是 `<环境>-v<版本>`，Windows 的 Tag 是 `<环境>-windows-v<版本>`。
- 浏览器扩展的每个 zip 都有 `.sha256`，且哈希一致。

提交前可以在本地运行：

```bash
python3 -m unittest discover -s scripts
python3 scripts/validate_feeds.py
```

校验不会下载安装包，也不会检查 Release 附件是否存在，这两项仍按「发布顺序」人工确认。
