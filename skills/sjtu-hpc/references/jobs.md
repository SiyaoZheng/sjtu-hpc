# Slurm 作业

## 查状态

查「我的作业」在本机技能目录执行 `python3 scripts/slurm_status.py jobs`。只知道编号时用 `python3 scripts/slurm_status.py job JOBID` 查本人记账记录。返回的 `entries` 表示查询入口，`groups` 按分区归类。两个入口可能看到同一调度器；用调度器名、JobID（含数组下标）去重，按分区和工作路径确定归属。不同调度器的同号作业分开核实。

已知归属时在对应[登录入口](access.md)执行以下命令，`JOBID` 换成目标作业或数组元素 ID。

```bash
squeue -j JOBID -o "%.18i %.12P %.12T %.12M %.12l %R"
squeue --start -j JOBID
scontrol show job JOBID
sacct -j JOBID -P \
  --format=JobID,JobName,State,ExitCode,Submit,Start,End,Elapsed,AllocTRES,MaxRSS,NodeList
```

`squeue` 查活动作业，`--start` 给出可能变化的预计开始时间；没有估计时保留未知。队列中消失的作业用 `sacct` 查主作业、batch 和相关 step，记账可能有延迟。`seff JOBID` 可辅助看资源效率。

## 写脚本与提交

沿用项目脚本，或选一个模板改资源、时限、模块和入口参数：

- Python：[CPU](../assets/slurm-python-cpu.slurm)、[GPU](../assets/slurm-python-gpu.slurm)、[独立任务数组](../assets/slurm-array.slurm)、[大内存](../assets/slurm-large-memory.slurm)。
- R：[单进程](../assets/slurm-r-cpu.slurm)、[单节点进程池](../assets/slurm-r-parallel.slurm)。

单进程多线程用 `--ntasks=1` 和 `--cpus-per-task`。按[并行方式](environments.md)分配线程，保留 Slurm 的 `CUDA_VISIBLE_DEVICES`。模板需要传入脚本文件，并在提交环境中设置已核实的 `HPC_PYTHON_MODULE` 或 `HPC_R_MODULE`。让程序失败传到作业退出码（如 `exec`、管道 `pipefail`、逐个检查后台进程的 `wait`）。

登录入口可以共享调度器，实际运行位置由分区决定。交付脚本前把模板中的 `SELECT_PARTITION` 换成[选定分区](queues.md)，GPU 作业按该分区设置 CPU 和主机内存。`#SBATCH` 不展开 shell 变量；动态指定分区时用命令行参数覆盖模板。建好日志目录后，在项目目录提交：

```bash
sbatch --parsable --partition="${partition:?}" --chdir="$PWD" job.slurm
```

成功输出为 `JobID` 或 `JobID;cluster`。保留集群、JobID、脚本、输入版本和输出目录，随即查状态。若 SSH 断开或回执不明，先用 `squeue -u "$USER"` 和相应时段的 `sacct` 按作业名、提交时间、工作目录核对，确认未提交才重试。已结束的短作业也要查。

模型下载、包安装可用 CPU 准备作业。共用调度器且目标可读取准备结果时，拿到有效上游数字 ID 后可用 `sbatch --partition="${gpu_partition:?}" --dependency="afterok:${prep_id:?}" gpu.slurm` 衔接。作业依赖不会搬运文件；跨存储池时确认目标数据、路径和环境。

## 排队与迁移

受托完成计算时，按任务时长和状态安排复查。短作业及时确认启动，预计等待数小时或数天时立即比较其他队列。长作业可降低复查频率。未限定平台时，每次选队列都同时评估 π 和思源一号。

| 状态或原因 | 下一步 |
|---|---|
| `PENDING`：`Priority` / `Resources` | 立即[比较可用生产队列](queues.md)，检查核数、内存、卡数和时限是否超出实际需求。 |
| `PENDING`：`Dependency` / `DependencyNeverSatisfied` | 查上游。正常准备中继续跟进；上游失败时先修复，再处理失效的依赖并重建必要的下游作业。 |
| 账号、QOS 或资源上限 | 对照当前限制和该账号已有分配，区分申请本身超限与暂时占满。 |
| `RUNNING` | 从日志、检查点和产物判断进度。日志增长但进度不变时，查下载、锁、编译、CPU 同步和设备利用率。 |

**替换排队作业**：授权范围内有更早完成的方案时主动调整，同一计算只留一份作业。若各队列均拥堵，保留原作业，等待过久或状态变化时重新比较。

1. 在目标集群准备[数据](storage.md)和[环境](environments.md)，保持输入、模型 revision 和数值要求一致。
2. 重查原集群、属主、JobID 和状态。已启动就保留进度，按检查点和已有中断授权处理；已结束则核实结果。只替换仍为 `PENDING` 的目标。
3. 支持控制器端状态过滤时用 `scancel --ctld --state=PENDING JOBID`。若不支持，对尚未挂起的单个作业可用 `scontrol hold JOBID`，确认仍是 `PENDING` 且为 `JobHeldUser` 后才取消。若已启动或放弃替换，用 `scontrol release JOBID` 解除本次加的 hold。不要无条件取消可能已启动的作业。
4. 从原集群确认取消成功后才提交替代作业。`squeue` 空表不足以确认取消。记录新旧集群和 JobID，更新依赖、输出位置与 watcher。

用户直接要求取消时，核准目标后用 `scancel JOBID` 并复查终态。数组主 ID 会影响整个数组，只取消单项时用 `ARRAYID_TASKID`。用户已取消或暂停的任务不自动重启。

## 失败与验收

- `FAILED` 或非零退出码：找首个应用错误和失败 step。`OUT_OF_MEMORY` 区分主机 RAM 与显存；`TIMEOUT` 从检查点估算剩余时间；`NODE_FAIL` 保留节点和 JobID 并核实平台状态。修正原因后优先续跑缺失部分，避免原样反复提交。
- `COMPLETED`：核对 `sacct`、退出码和本次实际产物。取回结果、配置、必要日志和记账记录，打开结果，按任务核实完整性（例如数组输出是否覆盖输入清单）。缺件时查写出路径、配额与错误日志。
- 交付核验过的结果和文件位置。部分完成时标明已覆盖的范围和缺项。需要接手或追查时附上集群、分区和 JobID。
- 释放本任务不再需要的交互 allocation，结束临时进程，取消失效依赖；临时文件只按已授权路径清理。后续通知沿用用户指定的方式。

[交我算 Slurm 文档](https://docs.hpc.sjtu.edu.cn/job/slurm.html) · [scancel 状态过滤与数组范围](https://slurm.schedmd.com/scancel.html) · [scontrol hold / release](https://slurm.schedmd.com/scontrol.html)
