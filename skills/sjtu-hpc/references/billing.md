# 用量、费用与充值

估算时用预计运行时长；核算时用 `sacct` 的 `Elapsed`、`AllocTRES` 和账号实际计费规则。分开统计 CPU、GPU 和存储。汇总时区分主作业与其 step，避免重复计入同一份分配。

- CPU 核时 = 计费核数 × 运行小时；GPU 卡时 = 计费卡数 × 运行小时。排队时间单列。
- 金额为各项用量乘对应单价后求和。核实 GPU 配套 CPU 是否另计、存储免费额度、计费周期与舍入方式。缺费率时先报用量与估算条件。
- 个人或课题组账单按账号实际记录核对。[平台看板](usage.md)汇总分配量与前十名；[容量配额](access.md)与免费额度分别查询。

校内缴费从[交我办](https://my.sjtu.edu.cn/)的「交我算 → 计算服务费缴纳」进入。按[账号页](https://docs.hpc.sjtu.edu.cn/accounts/index.html)的[缴费流程](https://hpc.sjtu.edu.cn/Item/docs/jiaowosuan_recharge_process2026.pdf)办理。费率咨询：`hpc@sjtu.edu.cn`。询价邮件、充值和财务提交按用户明确授权执行。
