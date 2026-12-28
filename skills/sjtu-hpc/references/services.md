# 交我算服务与公告

| 需求 | 入口 |
|---|---|
| 自有 Python/R、CUDA、固定权重、隐藏状态或梯度 | 选择合适的 [Slurm 集群](queues.md) |
| Jupyter、RStudio、远程桌面、浏览器文件管理 | [HPC Studio](https://studio.hpc.sjtu.edu.cn/) |
| 昇腾 910B NPU、云 CPU、Notebook、训练、部署 | 致远一号云平台与 ModelArts |
| 调用校内托管模型 | [本地大模型 API 文档](https://claw.sjtu.edu.cn/guide/sjtu-api/) |
| 课程算力与联合授课 | [交我办](https://my.sjtu.edu.cn/)的交我算教学支撑流程 |
| 平台使用问答 | [交我算 AI 助手](https://chat.hpc.sjtu.edu.cn/) |

## 可视化与云计算

HPC Studio 可视化应用占用计算资源，按项目选解释器、资源及时限，用完后释放本任务的 allocation。网页 shell 仍受所在节点限制，大文件和批量数据走[传输节点](storage.md)。

致远一号按项目管理成员、配额与成本。按所需框架、昇腾适配情况与可用资源选镜像和规格；独占或跨节点训练按裸金属申请流程核实期限和配额。确认小规模适配后再扩大，结束时释放不再需要的资源。

## 模型 API

已开通时沿用授权，核实有效期和限额。申请入口：交我办「“致远一号”AI模型API申请（测试）」，开通信息通过申请邮箱和交我办消息送达。

- 校园网访问，校外用学校 VPN。使用获批的 base URL，文档示例为 `https://models.sjtu.edu.cn/api/v1`。API Key 由调用进程读取，避免进入日志。
- 用 `GET /models` 返回的 `id` 选模型。OpenAI 兼容接口为 `/chat/completions`，Anthropic 格式接口为 `/messages`，均相对上述 base URL。
- 模型别名可能更新，研究任务记录查询日期、调用 ID 和返回的版本信息。用量查[Token 查询](https://aic.sjtu.edu.cn/top)。

## 公告和技术支持

入口、政策和维护安排以[交我算官网](https://hpc.sjtu.edu.cn/)、[用户手册](https://docs.hpc.sjtu.edu.cn/)和「交我算」微信公众号的最新通知为准。转述公告时写清受影响的服务、时间和需要采取的操作。

向 `hpc@sjtu.edu.cn` 报障时，说明故障现象、时间和需要协助的事项。作业问题附集群、分区和 JobID，接口问题附 session ID。日志只摘录有助于定位的脱敏片段。仅在用户授权发送时发出。
