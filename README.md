<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/header-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/header-light.svg" />
  <img alt="VanXQ — Tinkering Lab & Systems Notes" src="./assets/header-light.svg" width="100%" />
</picture>

<br />

### Selected Projects · 开源作品

| Project | Overview | Stack |
| :--- | :--- | :--- |
| **[SnapSeal](https://github.com/VanXQ/SnapSeal)** | 100% 离线原生 macOS 三进程无头截图、贴图（支持双指捏合/滚轮平滑缩放）、全矢量标注与本地 Apple Vision 智能脱敏工具（`~2.3 MB` 包体 · 纯后台宿主 `~12 MB` 空载 / `0.0%` CPU · 闲置 45s 自动回收 · 脱敏 fail-closed 零泄露） | `Swift 6` · `AppKit` · `Vision` |

### Latest Releases · 近期发版

<!-- recent_releases:start -->
- [**SnapSeal** `v1.1.0`](https://github.com/VanXQ/SnapSeal/releases/tag/v1.1.0) · `2026-12-25`
- [**SnapSeal** `v1.0.0`](https://github.com/VanXQ/SnapSeal/releases/tag/v1.0.0) · `2026-12-25`
<!-- recent_releases:end -->

### What I Tinker With · 平时在折腾

| 领域 · Area | 折腾记录 · Highlights |
| :--- | :--- |
| **macOS Native Apps**<br><sub>Swift · AppKit · Metal</sub> | 自研极简原生工具矩阵：纯 AppKit 轻量化启动器（`~1.9 MB` 包体 / `~16 MB` 空载，零 SwiftUI/WebKit，集成剪贴板、窗口管理与本地零外发词典）、三进程无头截图脱敏工具（`SnapSeal`）、薄守护 + 短命 Worker 离线双引擎语音输入（`whisper.cpp` Metal，短句 `~350 ms` 解码、空闲完全交还显存）。 |
| **macOS Daemons & CLIs**<br><sub>Swift · C · libproc</sub> | 零 AppKit / 极低能耗系统工具链：`libproc` 内核级活跃句柄感知清理、零残留卸载与 APFS 并发空间审计 CLI、`EventKit` iCloud 倒数日（配 iOS Scriptable 小组件）、Space UUID 多屏窗口物理绑定、三屏 `~0.05%` CPU 顶栏监控、外设五合一上下文自适应守护、通用控制/WebKit 内存零常驻自愈，以及本地证书签名零掉 TCC。 |
| **Home NAS & Storage**<br><sub>DIY NAS · Docker · Media</sub> | 自组家庭 NAS 与多盘位 I/O 分层存储、Docker 全栈自托管、影视自动订阅整理与双源字幕闭环、4K60 硬件转码归档规范，以及原生 Touch ID 远端提权封装。 |
| **Backup & Zero-Trust**<br><sub>Btrfs WORM · Mesh · Hardening</sub> | 内核原生 Btrfs 7 天不可变快照防勒索、定时加密应用灾备（隔离内存卷流式解包 + SHA-256 / SQLite 完整性校验）、异地分卷冷备，以及多节点单向零信任访问控制与全链路加固。 |
| **Networking & Ops**<br><sub>Rules · Self-Healing · CLI</sub> | 编译期优化的模块化代理分流与净化规则体系、纯 C 零子进程隧道自旋自愈守护、多节点终端联邦与 `~250 ms` 全栈只读巡检工具链。 |

### Toolbox · 常用工具栈

`Swift 6` · `C` · `Python` · `Shell` · `AppKit` · `Metal` · `Docker` · `Linux / NAS` · `Btrfs` · `macOS Internals` · `Networking`

---

<p align="right">
  <sub>Less noise, more shipping. &nbsp;·&nbsp; Contact: <a href="mailto:van_xq@outlook.com">van_xq@outlook.com</a></sub>
</p>
