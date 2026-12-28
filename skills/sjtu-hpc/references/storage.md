# 数据传输与存储

| 路径 | 用途 | 传输入口 |
|---|---|---|
| `/lustre` | π2.0 / AI / ARM 工作数据 | `pi-data`（data） |
| `/dssg` | 思源一号工作数据 | `sy-data`（sydata），跨存储池可用 `pi-data` |
| `/scratch` | π 高速临时数据，定期清理 | 看节点挂载与 `$SCRATCH` |
| `/union` | `/archive`、`/vault` 冷存储的统一视图 | 用传输节点写入；登录、计算节点按只读使用 |

未指定存储池时，找工作文件同时查 π 与思源；查冷存储用 `$UNION` 统一视图。跨池定位时只替换挂载前缀，保留 `/home/acct-GROUP/USER` 后缀，核实实际路径和软链接目标。同名文件按任务、版本和时间分辨。大批写入前核对目标池[个人及课题组的容量和文件数](access.md)。遇到配额不足时暂停写入，按授权归档、清理或扩容，复查余量后再继续。

## 本机与集群

批量传输走[数据节点](access.md)，从本机发起 rsync、SFTP 或 scp。用已配置的对应 SSH 别名，或将下例中的用户名、组名与路径换为实际值。登录节点用于管理作业；`data` 和 `sydata` 不运行计算、编译或 Slurm 命令。

```bash
# entry 与 root 按目标成对设置：pi-data 和 /lustre，或 sy-data 和 /dssg
rsync -avP ./inputs/ "${entry:?}:${root:?}/home/acct-GROUP/USER/project/inputs/"
rsync -avP "${entry:?}:${root:?}/home/acct-GROUP/USER/project/results/" ./results/
```

源目录尾部 `/` 表示复制目录内容。断点续传保持路径与源文件版本一致；代码和结果分开同步，默认保留目标端独有的文件。只有明确要求精确镜像时才同步删除，先用 `rsync --dry-run --itemize-changes --delete` 核对源目录、目标目录和受影响的文件，排除其他项目和共享数据。需要图形界面时可用[数据传输平台](https://docs.hpc.sjtu.edu.cn/transport/hpc_harbour.html)。

## 跨集群

`pi-data` 同时挂载两套工作存储，支持双向复制。按实际源和目标设置路径，避开还在写入的结果：

```bash
rsync -avP "${source_dir:?}/" "${destination_dir:?}/"
```

长传输可用该节点专用 tmux 会话。检查传输退出码与文件清单；对模型和环境包核对版本、大小及校验信息。解包、运算与[兼容性验证](environments.md)放在计算节点。

## 归档与恢复

π 从 `pi-data` 归档，思源从 `sy-data` 归档。写入前核实 `$ARCHIVE` 和 `$VAULT` 的余量；需要自行选后端时，选配额足够、可写且余量较大的目标。对停止写入的源目录，复制后检查内容差异：

```bash
rsync -avP "${TASK_SOURCE:?}/" "${UNION:?}/project-archive/"
rsync -anrc --itemize-changes "${TASK_SOURCE:?}/" "${UNION:?}/project-archive/"
```

核对相对路径与内容，检查是否仍有软链接指向工作存储。确需归档授权范围内的外部链接目标时可用 `--copy-unsafe-links`，保留硬链接用 `-H`。确认归档能独立读取、没有作业再依赖原目录后，才按授权清理具体源目录。

正式作业使用冷存储数据时，先经传输节点将所需输入放到目标工作存储。`$SCRATCH` 使用任务子目录，检查点和结果及时写回持久存储。误删时保留原路径和时间；Lustre/GPFS 恢复能力有限，冷存储可查快照。技术支持：`hpc@sjtu.edu.cn`。

[文件系统与挂载关系](https://docs.hpc.sjtu.edu.cn/transport/) · [数据节点域名与用途](https://docs.hpc.sjtu.edu.cn/login/sshlogin.html)
