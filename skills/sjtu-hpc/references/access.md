# 账号、配额与 SSH

## 查配额或管理账号

账号 API 根地址：`https://api.hpc.sjtu.edu.cn`。账号、配额与签发走 API；作业用 Slurm，文件走传输节点。已有 SSH 证书时，查作业或传文件无需先申请或刷新 API token。

| 需求 | 请求 | 认证 |
|---|---|---|
| 个人用量 | `GET /quota?quota_type=user&name=USERNAME` | 无需 token |
| 课题组用量与配额 | `GET /quota?quota_type=account&name=acct-GROUP` | 无需 token |
| 账号与 home | `GET /user?name=USERNAME&domain=pi` | Bearer token |
| 密码、jAccount / 邮箱绑定、通知渠道 | `PATCH /user` | token 和动态授权 |

`name` 必填。用户名取实际超算账号，课题组取 home 父目录名；例如 API 返回 `%H/home/acct-GROUP/USERNAME`，组名为 `acct-GROUP`。缺少名称时从 SSH 配置、home 或 `GET /user` 取得。

查剩余空间时，同时核对个人和课题组的容量与文件数上限。未指定存储池时并列给出 π 的 Lustre 和思源一号的 GPFS 余量，涉及归档时加上冷存储。排查写入失败时指出哪项配额限制了写入。缺失项不填零。

修改账号时按[当前 API 文档](https://api.hpc.sjtu.edu.cn/doc/index.html#/)（需登录）核对字段，只提交指定变更，完成后读回相关状态。

## SSH 入口

| 用途 | π 2.0 / AI（`pi`） | 思源一号（`sy`） |
|---|---|---|
| 作业 | `pi` → `pilogin.hpc.sjtu.edu.cn` | `sy` → `sylogin.hpc.sjtu.edu.cn` |
| 传输 | `pi-data` → `data.hpc.sjtu.edu.cn` | `sy-data` → `sydata.hpc.sjtu.edu.cn` |

鲲鹏 ARM（`kp`）作业用 `armlogin.hpc.sjtu.edu.cn`，传输与 π 共用 `pi-data`。两套工作存储互传也用 `pi-data`。认证接口的身份域均为 `pi`，与作业入口无关。

使用已有 SSH 密钥或 SSH agent 和匹配的有效签名证书。联查脚本要求 `pi`、`sy` 分别解析到表中两个登录主机。已有其他别名时，可在对应的 `Host` 行追加别名，或直接使用原别名运行 Slurm 命令。

以下是 `~/.ssh/config` 的配置示例。将 `USERNAME` 和文件路径替换为实际值，保留已有的密钥配置。首次连接每个入口时，按平台提供的信息核对主机指纹；联查脚本只连接已验证的主机。

```sshconfig
Host pi
    HostName pilogin.hpc.sjtu.edu.cn
Host sy
    HostName sylogin.hpc.sjtu.edu.cn
Host pi-data
    HostName data.hpc.sjtu.edu.cn
Host sy-data
    HostName sydata.hpc.sjtu.edu.cn

Host pi sy pi-data sy-data
    User USERNAME
    IdentityFile ~/.ssh/sjtu-hpc/id_ed25519
    CertificateFile ~/.ssh/sjtu-hpc/id_ed25519-cert.pub
```

核对本地解析结果和证书：

```bash
for entry in pi sy; do
  ssh -G "$entry" | awk '$1 ~ /^(hostname|user|identityagent|identityfile|certificatefile)$/'
done
# cert_file 取所选别名的 CertificateFile，展开为本机路径
ssh-keygen -L -f "${cert_file:?}"
```

检查证书期限、主体及公钥是否匹配。`IdentityFile` 指向 `.pub` 时，私钥可由 agent 持有；续签用该公钥和原 `CertificateFile` 路径，保留 agent 里的密钥。两个入口共用同一公钥和证书时只续签一次。平台以签名证书认证，写入 `authorized_keys` 无法替代签发。

## 续签与 token

需要续签时，用[账号管理平台](https://my.hpc.sjtu.edu.cn/)或下列标准库脚本。在本技能根目录执行，`hpc_user`、`public_key` 和 `cert_file` 取自目标 SSH 配置。现有 token 有效时可直接签发：

```bash
python3 scripts/req_certificate.py "${hpc_user:?}" \
  --public-key "${public_key:?}" --certificate-file "${cert_file:?}" --valid-time 3600
```

- [签发脚本](../scripts/req_certificate.py)的 `--valid-time` 单位为秒，按任务和平台允许的期限填写。省略 `--certificate-file` 时写到公钥旁的 `*-cert.pub`。**省略 `--public-key` 会改用凭据目录的 `id_ed25519`，密钥对不存在时会申请新密钥**，仅在确需此行为时使用。
- [刷新已有 token](../scripts/refresh_token.py)：`python3 scripts/refresh_token.py`。缺失或已无法刷新时，用[获取脚本](../scripts/req_token.py) `python3 scripts/req_token.py "$hpc_user" --password-stdin`，由既有凭据来源直接送入标准输入；交互终端可省略此选项隐藏输入。口令、token、私钥正文不进参数、日志或对话。
- 脚本默认在 `~/.ssh/sjtu-hpc` 读写 `hpc_token`。可用 `--credentials-dir DIR` 指定目录。凭据位于 `DIR/credentials` 时也可用 `--workspace DIR`，与 `--credentials-dir` 互斥。刷新后使用新 token。新建目录 `0700`、文件 `0600`，放在技能和项目之外。

需要动态授权时，告知用户待确认的操作和通知渠道（交我办或绑定邮箱）。签发接口超时 600 秒，保持进程运行，等待同一次授权。签发后核实实际期限和主体，再继续原任务。用户要求导出时先核实现有证书能否覆盖所需期限，只通过指定安全渠道交付所请求的文件。

## 连接失败

- **拒绝认证**：核对用户名、agent 中的公钥与证书。连续拒绝时停止重复尝试，错误认证可导致临时封禁。校内用户密码登录用超算用户名和 jAccount 密码；老账号可能保留原用户名。校外个人密码登录需动态授权，教学账号限校内。客户端卡在认证时查看通知，确认支持 keyboard-interactive。
- **超时或拒绝连接**：查入口、网络及[维护公告](services.md)。主机指纹变化先通过可信来源核实再修复该主机记录。
- **账号 API 错误**：检查退出码和脱敏后的错误原因。未绑定邮箱或 jAccount 时按[账号安全说明](https://docs.hpc.sjtu.edu.cn/accounts/security.html)处理。HTTP 500 时保留 session ID 供 `hpc@sjtu.edu.cn` 排查，避免将服务故障误判为 token 过期。

[SSH 登录](https://docs.hpc.sjtu.edu.cn/login/sshlogin.html) · [本地认证脚本的上游实现](https://github.com/SJTU-HPC/SJTU-SLURM-Skill/tree/facbe03c0f6f5daae495031170c5efb97b5d45d1)
