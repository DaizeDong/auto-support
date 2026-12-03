# auto-support

<!-- generated:languages -->
[English](README.md) | **简体中文**
<!-- /generated:languages -->

根据产品的公开文档起草带引用的回答。路径和内容的检查都放在模型之外，文档撑不住的问题就转成升级请求。

<!-- generated:badges -->
[![Claude Code: Skill](https://img.shields.io/badge/Claude%20Code-Skill-D97757)](https://docs.claude.com/en/docs/claude-code/skills)
[![Version: v2.0.2](https://img.shields.io/badge/Version-v2.0.2-blue)](CHANGELOG.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Config Schema: v1](https://img.shields.io/badge/Config%20Schema-v1-informational)](CONFIG.md)
[![Built with: skill-smith](https://img.shields.io/badge/Built%20with-skill--smith-blueviolet)](https://github.com/DaizeDong/skill-smith)
<!-- /generated:badges -->

## 这是什么

一个 Claude Code 插件，用产品自己的公开文档回答 Discord 上用户的提问。选中的文档就是知识边界，走白名单：检索和 `PreToolUse` 钩子在模型之外核对每一个路径，草稿必须带原样摘录和对得上的引用，展示之前还要过一道出口检查，扫密钥、PII 和 canary 字段。任何一项没过，都只返回一句中性的拒答，外加一条给创始人的升级请求。为什么这样设计写在 [PHILOSOPHY.md](PHILOSOPHY.md)（英文），各道检查的细节在 [security-model.md](skills/auto-support/reference/security-model.md)（英文）。

它不是通用聊天机器人，也不负责讲解代码，更不会凭记忆回答。随附的 CLI 只在本地返回草稿，不会发帖回复，也不跑 Discord 监听。

## 安装

<!-- generated:install -->
```text
/plugin install github:DaizeDong/auto-support
```
<!-- /generated:install -->

伴生仓的定位靠 `fleet_guards` 包：先克隆 [fleet-guards](https://github.com/DaizeDong/fleet-guards)，用 `git config --global fleet.guards <checkout>` 记下位置，再运行 `pip install -e "$(git config --get fleet.guards)"`。如果用的是源码检出，还要运行 `git config core.hooksPath .githooks`。

所有配置项、默认值和初始化命令都在 [CONFIG.md](CONFIG.md)（英文），这份文档由 [config.schema.json](config.schema.json) 生成。配置需要 `jsonschema>=4.17`。拿一个空的 PRIVATE 克隆当伴生仓，最简流程如下：

```bash
python skills/auto-support/scripts/config_cli.py init --config-dir ../auto-support-config
python skills/auto-support/scripts/config_cli.py set products:example /product_root /srv/acmecorp/public-docs --config-dir ../auto-support-config
python skills/auto-support/scripts/verify_config.py --config-dir ../auto-support-config
python skills/auto-support/scripts/answer_pipeline.py --config-dir ../auto-support-config --query "How do I install the SDK?"
```

通过的一轮会返回引用出处的草稿，比如 `usage.md:1`；被拦下或拿不准的一轮返回一句中性回复和一条升级请求，这条请求不代表已经送达。

## 局限

- 回答就是检索到的原文摘录。要改写措辞，得另接一套单独验证过的集成。
- 大段文字章节的切分依赖本机装的 `llmcall` 判定模型。精确的源范围只能证明出处，证明不了解读是对的，详见 [source-scope.md](skills/auto-support/reference/source-scope.md)（英文）。
- 钩子在宿主上的覆盖范围、Discord 监听、密钥下发和真实的转发送达，都要在实际部署上核实，包括跑一遍[红队检查](skills/auto-support/reference/redteam.md)（英文），然后才能打开草稿以外的模式。本插件不安装操作系统级沙箱。
- 配置和运行记录只放在 PRIVATE 的 `auto-support-config` 伴生仓里，目录结构由 [storage.contract.json](storage.contract.json) 规定，保留期和恢复方法见 [DATA.md](DATA.md)（英文）。目标路径不在 Git 工作树里，或者落在本仓库之内，写入一律拒绝，也没有退回仓内的后备路径。这些只是路径检查，没有任何东西核对可见性，所以放数据之前，先把伴生仓的 GitHub 远端建成 PRIVATE。
- 要持久化每一轮对话，需要装 `schedule-reminder`，并显式初始化数据库。

## 文档

<!-- generated:docs -->
- [CONFIG.md](CONFIG.md)（英文）
- [DATA.md](DATA.md)（英文）
- [PHILOSOPHY.md](PHILOSOPHY.md)（英文）
<!-- /generated:docs -->

[初始设计记录](docs/decisions/2026-06-25-initial-design.md)（英文）保存了 PHILOSOPHY.md 引用的调研和被否掉的几种检查设计。改动记录见 [CHANGELOG.md](CHANGELOG.md)（英文）。

## 致谢与引用

本仓库用 [skill-smith](https://github.com/DaizeDong/skill-smith)（MIT）构建，auto-support 使用自己的 [LICENSE](LICENSE)。引用 auto-support 请用 [CITATION.cff](CITATION.cff)（GitHub 上的 "Cite this repository"）。

## 许可

MIT，见 [LICENSE](LICENSE)。
