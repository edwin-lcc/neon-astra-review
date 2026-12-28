# Neon + Astra Review

让 Antigravity 里的 Neon 写方案、改代码、跑测试，让 Codex CLI 中的 Astra 独立审查。每个阶段首审用 High，复审用 Medium。复审接回原会话，代码审查另开会话。

## 快速开始

适用于 macOS 本地项目，需要 Python 3.9+、Git、Antigravity 和已登录的 Codex CLI。确认账号可使用目标模型。无需安装第三方 Python 包或 Antigravity CLI。

下载并解压本仓库，检查脚本后在仓库根目录执行以下命令。

```sh
python3 scripts/review.py doctor
python3 scripts/demo.py
python3 install.py
```

前两条检查命令行参数并运行离线模拟，不调用模型。安装器将技能复制到 `~/.gemini/config/skills/neon-astra-review/`，遇到同名目录会停止。更新前请先将旧目录移到技能目录外备份。卸载时移走安装目录即可，历史会话和状态文件会保留。

在 Antigravity 中打开一个可分享的 Git 项目，选择 Neon，新建本地对话，发送以下需求。

> 使用 neon-astra-review 完整流程。实现运费函数，输入为非负整数，满 100 包邮，否则运费为 8。先审方案，再实现并测试 0、99、100、101，最后独立审核代码。不要提交或推送。

首次使用提供账号实际可用的 Astra 模型 ID。真实审查会消耗模型额度。

## 工作流程

```mermaid
flowchart TD
  A[Neon 整理需求和方案] --> B[Astra 方案首审 High · 会话 A]
  B -->|驳回| C[Neon 修订后 Astra 复审 Medium · 会话 A]
  B -->|通过| D[Neon 实现和测试]
  C -->|通过| D
  D --> E{项目验证通过？}
  E -->|否| F[Neon 修复并重新验证]
  F --> E
  E -->|是| G[Astra 代码首审 High · 会话 B]
  G -->|驳回| H[Neon 修复并重新验证通过后 Astra 复审 Medium · 会话 B]
  G -->|通过| I[汇总交付]
  H -->|通过| I
  C -->|仍未通过| J[暂停并报告]
  H -->|仍未通过| J
  F -->|连续两次失败| J
```

普通需求可跳过方案审查。脚本按仓库路径、任务号及阶段识别会话，每阶段最多复审一次。Neon 负责阶段顺序和验证范围。具体命令、参数与退出码见 [SKILL.md](SKILL.md)。

## 实测案例

在隔离仓库中，初稿故意将包邮条件写成 `n > 100`。Astra 找出金额恰为 100 时多收 8 的问题。改为 `n >= 100` 后，同一会话复审通过，并正确回忆了仅首轮提供的代号。四个测试均通过，代码审查使用独立会话。该次实测使用默认推理档位，后续 High 和 Medium 参数已用离线模拟验证。

## 数据和权限

- 仅在获准交给模型处理的仓库运行。审查材料通过标准输入传入，Codex 可读取源码并向服务商发送上下文。不要包含凭据、客户数据或生产日志原文。
- Codex 使用只读沙箱，关闭网页搜索。验证命令在本机直接执行，务必先检查项目脚本与 `--check` 参数。
- 复审依赖本地 Codex 会话。任务元数据保存在 `~/Library/Application Support/neon-astra-review/`。状态为 PENDING 时先核查是否已经派发，避免重复请求。
- 脚本依赖 Unix 文件锁，当前不支持原生 Windows。

## 致谢

跨模型任务交接思路参考 [XN-agent-link](https://github.com/xiangningzz/XN-agent-link)。本项目独立调用 Codex CLI。
