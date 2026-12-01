---
name: textbook-digitizer
description: "OpenClaw adapter for the multi-agent-platform textbook-digitizer skill. For the canonical pipeline definition see skills/textbook-digitizer/SKILL.md (platform-neutral six-phase pipeline). Triggers: 'digitize this textbook', 'extract notes from PDF', 'reproduce example from book', 'build study materials from PDF', 'OCR and clean scanned book chapter', 'convert textbook to structured notes with code and figures'."
---

# Textbook Digitizer — OpenClaw Adapter

> **2026-12 起本 skill 已平台中立化。** 本目录保留 OpenClaw 部署适配；规范定义（六阶段流水线、代码模板、质量标准）统一维护在 [`skills/textbook-digitizer/SKILL.md`](../skills/textbook-digitizer/SKILL.md)，供 OpenClaw / Claude Code / 飞书 Aily / 其它支持 SKILL.md 或 MCP 的 agent 平台共用。
>
> 历史：本 skill 最初为 OpenClaw 开发；经多轮迭代后，流水线本身与 OpenClaw 框架无耦合，故升级为多平台版本，OpenClaw 入口保留以向后兼容。

## 在 OpenClaw 中使用

1. 触发配置见 [`textbook-digitizer.skill`](textbook-digitizer.skill)（保持不变）；
2. 执行时按规范版六阶段流水线操作（Phase 0–6）；
3. 参考资料与本目录 `references/` 一致（OCR / Python 模板 / 质量审计）。

## 与其它平台的对应关系

| 平台 | 使用方式 |
|------|----------|
| OpenClaw | 本目录（adapter + trigger） |
| Claude Code 等 SKILL.md 系 | 直接安装 `skills/textbook-digitizer/SKILL.md` |
| 飞书 Aily（skillhub） | 以规范版内容注册为 skill |
| 其它 MCP-capable agent | 将规范版文档作为任务指令加载 |
