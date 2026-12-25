# orbix


<p align="center">
  <img src="assets/logo.png" alt="orbix" width="100" />
</p>

<p align="center">
  <a href="README.md">English</a> · 简体中文
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache--2.0-b1060f?labelColor=1a0306" alt="Apache 2.0 license" /></a>
  <a href="assets/orbix-intro.mp4"><img src="https://img.shields.io/badge/watch-intro%20film-ff1a2d?labelColor=1a0306" alt="观看 Orbix 开场影片" /></a>
  <a href="assets/orbix-blood-showcase.mp4"><img src="https://img.shields.io/badge/watch-blood%20showcase-d90429?labelColor=1a0306" alt="观看 Orbix Blood 与 GPUI 演示" /></a>
  <a href="assets/orbix-launch.mp4"><img src="https://img.shields.io/badge/watch-launch%20film-b1060f?labelColor=1a0306" alt="观看 Orbix 发布影片" /></a>
  <a href="assets/orbix-motion.mp4"><img src="https://img.shields.io/badge/watch-motion%20video-7a0210?labelColor=1a0306" alt="观看 Orbix 动态影片" /></a>
</p>

<p align="center">
  <a href="assets/orbix-intro.mp4">
    <img src="assets/orbix-intro.gif" alt="观看 Orbix v1.0.0 Bloodhound Red 开场影片" width="768" />
  </a>
</p>

---

**智能体复用器，住在你的终端里。**

- **每个智能体一目了然**——`blocked`、`working`、`done`。真实的终端视图，而不是包装过的转述。
- **分离后工作继续运行**——关闭客户端或 SSH 断线后，后台服务器仍会保持终端运行。服务器或机器重启后，Orbix 会恢复已保存的布局，并可恢复受支持的智能体会话；原有进程不会保留。
- **多台机器，一个窗口**——将本地工作和已保存的 SSH 机器放在一起，使用汇总的智能体列表，各连接独立重连。
- **智能体也能使用 orbix**——纯 socket api：智能体可以创建窗格、读取输出、互相等待。在开发智能体？参见[为你的智能体添加 orbix 支持](docs/next/website/src/content/docs/zh-cn/add-orbix-support.mdx)。
- **键盘和鼠标都是一等公民**——tmux 风格的前缀键，*以及*点击、拖动、分割。按当下的场景选择，而不是被工具锁死。
- **插件**——扩展窗格和工作流。
- **单个 rust 二进制，没有 electron**——运行在你已经在用的任何终端里。

---

## 动态影片

观看完整的 Bloodhound Red 1080p 立体声配乐影片系列（含可编辑源码）：

- **开场影片（1080p60，Cinetic Studio v3）**：[`assets/orbix-intro.mp4`](assets/orbix-intro.mp4) — 源码位于 [`assets/intro-film/`](assets/intro-film/CREDITS.md)
- **桌面端、网格与 Blood 演示（1080p60，Cinetic Studio v3）**：[`assets/orbix-blood-showcase.mp4`](assets/orbix-blood-showcase.mp4) — 源码位于 [`assets/showcase-film/`](assets/showcase-film/CREDITS.md)
- **发布影片（1080p60，Cinetic Studio v3）**：[`assets/orbix-launch.mp4`](assets/orbix-launch.mp4) — 源码位于 [`assets/launch-film/`](assets/launch-film/CREDITS.md)
- **JSON 动态影片（1080p30，Nakkash v1.1.0）**：[`assets/orbix-motion.mp4`](assets/orbix-motion.mp4) — 可编辑 JSON 场景位于 [`assets/motion-film/`](assets/motion-film/README.md)

## 安装

从 [GitHub releases](https://github.com/anubhavg-icpl/orbix/releases) 下载二进制文件，或者从源码构建（见[开发](#开发)）。

然后在工作所在的目录启动它：

```bash
orbix
```

运行你的智能体、分割窗格，然后安心离开。`ctrl+b q` 分离，`orbix` 重新连接。

## 文档

文档源文件位于 [`docs/next/website/src/content/docs/`](docs/next/website/src/content/docs/)。

## 仓库布局

三个相互独立的项目共用本仓库。每个项目都在自己的目录中构建，拥有各自的 `Cargo.toml` 和 `Cargo.lock`；它们互不属于对方的 cargo workspace。

| 路径 | 项目 | 构建 |
| --- | --- | --- |
| 仓库根目录 | **orbix**：终端工作区管理器（cli 与 server） | `cargo build --release` |
| [`orbix-core/`](orbix-core/README.md) | **orbix-core**：让程序持续运行的无界面终端运行时 | `cd orbix-core && cargo build --locked -p orbix-core` |
| [`orbix-app/`](orbix-app/README.md) | **orbix-app**：面向终端和编程智能体的桌面应用 | `cd orbix-app && just build` |
| [`blood/`](blood/README.md) | **blood**：形式化 BFS 验证器、SIMD CLI 工具、C-ABI 内核、HUD 客户端与 WebAssembly 模块 | `cd blood/<pkg> && blood test && blood check && blood lint` |
| [`plugins/orbix-blood/`](plugins/orbix-blood/orbix-plugin.toml) | **orbix.blood**：原生零 GC Orbix 工作流插件 | `cd plugins/orbix-blood && blood test && sh run.sh --build-only` |

修改哪个目录，就先阅读该目录下的 `AGENTS.md`；根目录的这份只描述主项目。

## 智能体须知

如果你是协助本仓库的 AI 智能体：在改动代码前阅读 [`AGENTS.md`](./AGENTS.md)，在创建 issue 或 PR 前阅读 [`CONTRIBUTING.md`](./CONTRIBUTING.md)。

## 开发

构建需要 [rust](https://rustup.rs) 1.96.1 和 [zig](https://ziglang.org/download/) 0.16.0。

```bash
git clone https://github.com/anubhavg-icpl/orbix
cd orbix
cargo build --release

just test        # 单元测试
just check       # 格式检查、测试和维护性检查
```

## 许可证

orbix 基于 [Apache License 2.0](LICENSE) 许可证发布。
