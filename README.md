# Novie_Downloads

Novie 的公开下载仓库，用于分发安装包和 macOS Sparkle 更新清单。源码开发仓库保持私有。

## 环境目录

```text
dev/appcast.xml    DEV 更新清单
uat/appcast.xml    UAT 更新清单
prod/appcast.xml   PROD 更新清单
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

Novie Desktop APP DEV 1.0.30 适用于 macOS 14 或更高版本的 Apple Silicon Mac。此测试包从已合入最新 main 的 `feat/daemon-memory-hooks-zcb` 提交 `1ca4825` 构建，包含会话绑定的 Memory Workload 选择、设置和诊断、统一的 Observing 文案，以及主线的闲置事件更新恢复和 30 秒待更新回退检查。安装包、校验和和来源记录在 [DEV 1.0.30 Release](https://github.com/Novamind-Labs-Ltd/Novie_Downloads/releases/tag/dev-v1.0.30) 下载，客户端从固定的 DEV 入口读取签名清单。

## 当前 UAT 版本

Novie Desktop APP UAT 1.0.19 适用于 macOS 14 或更高版本的 Apple Silicon Mac。此包从已 rebase 到 main `0055f91` 的 `feat/daemon-memory-hooks-zcb` 提交 `79b8709` 构建，采用主线原生设计系统、品牌字体和颜色，并保留 Memory Hooks、会话 Workload 绑定和 `Stage : CODE` 诊断显示，例如 `Complete : OK`。

安装包已完成 Developer ID 签名、公证和 stapling。已用 1.0.18 的真实更新校验代码验证候选签名清单、版本选择、公开地址的真实下载、长度与签名，以及应用和 Service 的结构、版本和 UAT 信任配置，验证到可准备安装阶段；未执行实际应用替换。更新公钥、固定 UAT 清单地址和后台组件路径保持兼容。

安装包、校验和和来源记录见 [UAT 1.0.19 Release](https://github.com/Novamind-Labs-Ltd/Novie_Downloads/releases/tag/uat-v1.0.19)。现有 1.0.18 UAT 客户端继续通过原固定更新入口获取此版本。

## 发布顺序

1. 构建并验证对应环境的安装包，完成代码签名、公证和更新签名。
2. 上传安装包到本仓库独立的版本 Release，例如 `dev-v1.2.0`；确认公开下载地址可用。
3. 为该环境生成包含真实下载地址、版本、大小和签名的完整清单，更新对应目录中的文件并提交。
4. 完成该环境的发布批准；PROD 保留人工批准。
5. 在对应的通道 Release（例如 `dev-updates`）上传文件名为 `appcast.xml` 的已签名清单，最后检查固定入口。

首次托管时，在 GitHub 的 Releases 页面选择 **Draft a new release**，创建通道 Tag，并将 `appcast.xml` 上传至附件区域后发布。后续以同一附件名替换该通道的清单。不要仅将下载链接粘贴进 Release 的说明文本。

**固定通道附件必须允许更新。** 如果仓库对新 Release 启用了 Immutable releases，发布后的附件不能替换；不要发布会被锁定的通道清单。应先将清单托管改为 GitHub Pages 或其他支持更新的固定入口，并同步修改客户端配置。安装包的版本 Release 可以保持不可变。

参考：[Sparkle 发布文档](https://sparkle-project.org/documentation/publishing/)、[GitHub Release 管理](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository)、[GitHub 不可变 Release](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases)。
