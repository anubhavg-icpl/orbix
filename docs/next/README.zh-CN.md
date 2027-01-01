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
- **编排智能体**——一个智能体带领其他智能体：指定模型启动工作进程、发送消息、向团队广播，或运行计划文件。参见[智能体编排](docs/next/website/src/content/docs/zh-cn/orchestration.mdx)。
- **mcp 与审批队列**——任何 mcp 客户端都能通过 `orbix mcp` 驱动 orbix；每个被阻塞的智能体都排在同一个队列里：`orbix approvals list`，再用 `answer` 发送它需要的按键或文本。参见[CLI 参考](docs/next/website/src/content/docs/cli-reference.mdx)。
- **可核查的安全** —— 每次启动、消息和关闭都写入哈希链审计日志（`orbix audit tail`、`orbix audit verify`），每个窗格和限定范围的 `orbix token` 只携带你授予的权限，socket 拒绝其余请求。参见[安全](docs/next/website/src/content/docs/zh-cn/security.mdx)。
- **有独立身份的智能体** —— `agent start --slot <name>` 给智能体一个私有的配置目录，白名单环境（`--env`、`[agents]`）让你的 shell 密钥远离它。参见[CLI 参考](docs/next/website/src/content/docs/zh-cn/cli-reference.mdx#agents)。
- **面向智能体的契约**——`orbix api describe <method>` 直接从二进制打印任意方法的契约，歧义的智能体名以退出码 3 返回 `candidates`，团队在服务器重启后保留，`orbix shim install` 让为 tmux 编写的工具直接驱动 orbix（`orbix tmux`）。参见[CLI 参考](docs/next/website/src/content/docs/zh-cn/cli-reference.mdx)。
- **审批收件箱**——`prefix+a` 列出所有机器上被阻塞的智能体，`y`/`n` 用该 kind 自身的按键回答，`[approvals.policy]` 自动回答已分类的对话框，每次回答记一行日志。参见[CLI 参考](docs/next/website/src/content/docs/zh-cn/cli-reference.mdx#agents)。
- **能送达忙碌智能体的邮件**——`agent send --mode hook|steer` 通过 Claude Code 接收方自己的 hook 以带围栏的不可信内容投递；`pane read --since <offset>` 按字节游标轮询原始输出，`orbix record` 把窗格录成 asciicast。参见[CLI 参考](docs/next/website/src/content/docs/zh-cn/cli-reference.mdx)。
- **结构化驱动器**——`agent spawn --driver auto|acp|native|pty` 通过协议驱动智能体（Claude Code、Codex、Gemini 的 ACP 适配器；Claude 的原生 stream-json），在窗格内的桥接进程上传递提示词、`agent interrupt`、以智能体自身选项回答的审批（`approvals answer --option`）以及会话恢复；终端界面始终是兜底。参见[智能体](docs/next/website/src/content/docs/zh-cn/agents.mdx)。
- **成本账本与预算**——智能体报告的每笔成本都写入一条哈希链账本（`orbix ledger list|summary|verify`）；`orchestrate run`、`agent spawn`、`fanout` 和 `night run` 上的 `--max-cost` 在超支后关闭该任务的窗格并记录 `budget.exceeded`；触发速率限制的智能体会停驻到 `reset_at`（`--park-max`）；OpenTelemetry 导出在设置 `[otel] endpoint` 前始终关闭（`orbix otel status`）。参见[CLI 参考](docs/next/website/src/content/docs/zh-cn/cli-reference.mdx)。
- **共享任务、预留与扇出**——`orbix task add|claim|done`、`orbix reserve <paths>`（报告冲突而从不阻塞），以及 `orbix fanout --count N --prompt TEXT` 用一个提示词启动 N 个工作进程，作为一个运行由 `orchestrate stop` 精确关闭。参见[智能体编排](docs/next/website/src/content/docs/zh-cn/orchestration.mdx)。
- **显式隔离**——每次智能体启动都带一个级别（`--isolation none|worktree|agent-sandbox|container|microvm`），不受信任的仓库强制其所需级别，主机无法提供某级别时拒绝而不是降级；容器随其窗格一起移除并记入日志。Orbix 本身不做沙箱。参见[隔离](docs/next/website/src/content/docs/zh-cn/isolation.mdx)。
- **通过你自己的 gh 处理拉取请求**——`orbix pr create|checks|diff|route|merge` 打开请求，把差异和失败的检查作为带围栏的网页内容发给拥有该分支的智能体，并在检查全绿且拥有者空闲后合并；GitHub 只通过用户自己的 `gh` 登录访问。参见[拉取请求](docs/next/website/src/content/docs/zh-cn/pull-requests.mdx)。
- **手机审批的中继**——`orbix relay serve|pair|link|status|revoke`：自托管、端到端加密的机群视图，手机只持有一把配对密钥、不带任何 Orbix 凭据即可批准/拒绝/中断，每次应答以 `relay` 行动者记入审计日志。参见[中继与手机审批](docs/next/website/src/content/docs/zh-cn/relay.mdx)。
- **可查的性能数据**——每次发布附带渲染扩展、api 延迟和空闲 cpu 的实测数据及其测量硬件：[性能](docs/next/website/src/content/docs/zh-cn/performance.mdx)。
- **键盘和鼠标都是一等公民**——tmux 风格的前缀键，*以及*点击、拖动、分割；默认值在 tmux 内同样可用，全屏程序退出后自动清理。按当下的场景选择，而不是被工具锁死。
- **插件**——扩展窗格和工作流。
- **单个 rust 二进制，没有 electron**——运行在你已经在用的任何终端里。

---

## 动态影片

观看完整的 Bloodhound Red 1080p 立体声配乐影片系列（含可编辑源码）：

- **开场影片（1080p60，Cinetic Studio v3）**：[`assets/orbix-intro.mp4`](assets/orbix-intro.mp4) — 源码位于 [`assets/intro-film/`](assets/intro-film/CREDITS.md)
- **桌面端、网格与 Blood 演示（1080p60，Cinetic Studio v3）**：[`assets/orbix-blood-showcase.mp4`](assets/orbix-blood-showcase.mp4) — 源码位于 [`assets/showcase-film/`](assets/showcase-film/CREDITS.md)
- **发布影片（1080p60，Cinetic Studio v3）**：[`assets/orbix-launch.mp4`](assets/orbix-launch.mp4) — 源码位于 [`assets/launch-film/`](assets/launch-film/CREDITS.md)
- **JSON 动态影片（1080p30，Nakkash v1.1.0）**：[`assets/orbix-motion.mp4`](assets/orbix-motion.mp4) — 可编辑 JSON 场景位于 [`assets/motion-film/`](assets/motion-film/README.md)
- **卡住的那一个（1080p60，无声，Nakkash v1.3.0）**：[`assets/orbix-stuck.mp4`](assets/orbix-stuck.mp4) — TypeScript 脚本、JSON 场景和图片位于 [`assets/stuck-film/`](assets/stuck-film/README.md)

## 安装

从 [GitHub releases](https://github.com/anubhavg-icpl/orbix/releases) 下载二进制文件，或者从源码构建（见[开发](#开发)）。运行下载的二进制文件之前，先[验证它](https://github.com/anubhavg-icpl/orbix/blob/master/docs/next/website/src/content/docs/release-integrity.mdx)。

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

## 夜间模式

`orbix night` 在你睡觉时把coding 智能体的剩余额度花在你自己的想法上：它从你的笔记、智能体会话和仓库中挖掘想法，然后让已安装的智能体以无头方式在其用量限制内并行构建，并在早晨生成一份报告。`orbix night status` 显示已安装的智能体及其剩余额度，`orbix night ideas` 显示候选想法，`orbix night run --until 07:30` 运行一晚。夜间流程、定时调度、配置项以及哪些约束是强制执行的，见 [夜间模式](https://github.com/anubhavg-icpl/orbix/blob/master/docs/next/website/src/content/docs/night.mdx)。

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
