# 队列与资源选择

## 比较哪些资源

| 需求 | π 2.0 / AI（`pi`） | 思源一号（`sy`） |
|---|---|---|
| x86 CPU | `cpu`；大内存加看 `huge`、`192c6t` | `64c512g` |
| CUDA | `dgx2`（V100） | `a100`、`a800` |
| 短调试 | `debug` | `debug64c512g`、`debuga100` |
| 工作存储 | `/lustre` | `/dssg` |

未指定平台时，对两边同时检查账号权限、CPU、内存、单卡显存、卡数、dtype 与 kernel 支持。对可运行的方案，估算从[传输](storage.md)、[环境准备](environments.md)到排队、运行和取回结果所需的总时间，扣除可重叠的部分。优先选能更早交付的队列，时间接近时比较费用和复用现有数据、环境的便利性。

ARM 兼容任务可加看鲲鹏 `arm128c256g`，调试用 `debugarm`，共享 π 的 Lustre。昇腾 NPU 见[致远一号](services.md)。

## 查当前可用资源

本机在技能目录执行 `python3 scripts/slurm_status.py queues`，查 GPU 详情用 `python3 scripts/slurm_status.py gpu`。两入口并发查询，按调度器、分区和节点去重。CPU 与节点数的 `A/I/O/T` 分别为已分配、空闲、其他、总计。GPU 看逐节点的 `gres`、`gres_used` 和状态，排除不可调度节点；保留、约束和 QOS 仍会影响启动。

旧脚本出现 `small` 时，两边核对节点和工作路径后再归属。其他补充队列可按 `scnet_arm` → 鲲鹏、`win32` / `el9` → 思源查证。`debug100` 与文档的 `debuga100` 拼写不同，核实分区名后再用。未识别的分区单列 `other`。

已知目标或需进一步诊断，在对应[登录入口](access.md)查询。若联查脚本不可用，分别对 `pi`、`sy` 并行执行相同的只读查询。

```bash
sinfo -o "%P %a %l %D %G"
scontrol show partition QUEUE
sinfo -N -p QUEUE -o "%N %t %c %m %G"
scontrol show node NODE
```

`%G` 描述节点配置。判断余量时看节点状态、`CfgTRES` 和 `AllocTRES` 中同类型 GPU 的总数与分配数，以及 CPU 和主机内存余量。可调度性还受预留、账号、QOS 和 `MaxTime` 限制。已提交作业的原因和预计开始时间见[作业状态](jobs.md)。

## 选型基线

[队列介绍](https://docs.hpc.sjtu.edu.cn/job/partition.html)和 [GPU 节点说明](https://docs.hpc.sjtu.edu.cn/job/dgx.html)给出的常规配置如下。实际限制按目标集群当前信息确定。

| 入口 | 生产队列 | 单节点 CPU / 内存 | GPU 或每核内存 | 默认最长 |
|---|---|---|---|---|
| `pilogin` | `cpu` | 40 核 / 192 GB | 4 GB/核 | 7 天 |
| `sylogin` | `64c512g` | 64 核 / 512 GB | 8 GB/核 | 7 天 |
| `pilogin` | `dgx2` | 96 核 / 1.45 TB | 16 × V100 32 GB，最多 6 核/卡，15 GB/核 | 3 天 |
| `sylogin` | `a100` | 64 核 / 512 GB | 4 × A100 40 GB，推荐 16 核/卡 | 3 天 |
| `sylogin` | `a800` | 查当前节点 | 按节点与账号核实 | 查 `MaxTime` |
| `pilogin` | `huge` | 80 核 / 3 TB | 35 GB/核 | 2 天 |
| `pilogin` | `192c6t` | 192 核 / 6 TB | 31 GB/核 | 2 天 |
| `armlogin` | `arm128c256g` | 128 核 / 256 GB | 2 GB/核 | 7 天 |

[SSH 登录页](https://docs.hpc.sjtu.edu.cn/login/sshlogin.html)将 `a800` 列在思源入口，规格与开放情况在该集群核实。增加主机内存不会增加单卡显存。需延长时限时，按队列页准备账号、JobID 与预计时长，按用户授权联系平台。

## 调试限制

`debug64c512g`（最多 2 节点、60 分钟）与 π `debug`（最多 2 节点、20 分钟）仅供短测。`debuga100` 单节点分为 28 个 5 GB 分片，多片需要程序支持多设备。队列页列 20 分钟，GPU 页列 2 小时且要求 `--qos=debug`；按当前 partition 和 QOS 核实。正式任务使用生产队列。

[平台概况](https://docs.hpc.sjtu.edu.cn/) · [登录节点负载与宿主机权限规定](https://docs.hpc.sjtu.edu.cn/faq/)
