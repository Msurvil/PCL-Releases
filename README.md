# PCL-Releases

PCL2（Plain Craft Launcher 2）个人安装包与版本存档仓库，附带发布包校验脚本。

## 目录结构

- `README.md`：仓库说明与使用指引
- `CHANGELOG.md`：已归档版本记录
- `scripts/verify_release.py`：零依赖发布包完整性校验脚本（计算 SHA-256 与列出 ZIP 目录结构）
- `scripts/test_verify_release.py`：校验脚本单元测试

## 已归档版本

| Tag | 文件名 | 说明 |
| :--- | :--- | :--- |
| `v2.14.0.0` | `PCL-2.14.0.0.zip` | PCL 2.14.0.0 个人存档包（见 GitHub Releases） |

## 校验下载包

无需安装第三方依赖（Python 3.9+）：

```bash
# 计算 SHA-256 并预览压缩包内文件列表
python scripts/verify_release.py PCL-2.14.0.0.zip --list

# 对比预期 SHA-256
python scripts/verify_release.py PCL-2.14.0.0.zip --expect <sha256>
```

运行单元测试：

```bash
python -m unittest discover -s scripts -v
```

## 说明

本仓库仅用于个人版本备份与校验工具存放，启动器本体版权归原项目作者所有。

## Verification Workflow

![Verification Workflow](docs/workflow.png)

