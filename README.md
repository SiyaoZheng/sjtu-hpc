# 上海交通大学「交我算」助手（非官方）

`sjtu-hpc` 帮助 AI 编程助手在上海交通大学交我算平台上准备、提交和跟踪 Slurm 作业，配置 Python、R 和 CUDA 环境，管理存储配额和文件传输。

在 π 2.0（派）和思源一号之间选择队列时，助手会同时检查两边的资源，结合数据位置、环境兼容性、排队时间和运行时间估算何时能拿到结果。指定集群时，助手直接使用该集群。

## 安装

```bash
npx skills add SiyaoZheng/sjtu-hpc
```

## 使用示例

- “看看交我算上哪些 GPU 节点能跑这个模型，比较一下预计完成时间。”
- “把这个 R 脚本改成 8 核并行作业，先给我看提交脚本。”
- “检查我的作业为什么还在排队。”
- “帮我查一下课题组的存储配额，看看能否再放下 300 GB 数据。”

## 连接交我算

编写脚本和查阅指南可以离线进行。查询实时资源或提交作业需要交我算账号和可用的 SSH 连接。附带的查询工具使用 Python 3.9+ 标准库和 OpenSSH，默认使用 `pi`、`sy` 两个登录别名。参见[登录与证书配置](skills/sjtu-hpc/references/access.md#ssh-入口)。

[技能指南](skills/sjtu-hpc/SKILL.md) · [Slurm 模板](skills/sjtu-hpc/assets/) · [交我算用户手册](https://docs.hpc.sjtu.edu.cn/)

## 来源

本项目由个人维护。账号与证书脚本改编自 [SJTU-HPC/SJTU-SLURM-Skill](https://github.com/SJTU-HPC/SJTU-SLURM-Skill/tree/facbe03c0f6f5daae495031170c5efb97b5d45d1)（[ClawHub 0.2.3，MIT-0](https://clawhub.ai/taleintervenor/sjtu-slurm-skill)）。
