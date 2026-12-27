# Lyrica 简体中文补丁

适用于 **Windows Steam 版 Lyrica 1.2.3（build 1013）**。这是非官方简体中文补丁。v1.3 补全了编辑器面板标题，并将 61 个特效和外观名称译为中文。

**[下载 v1.3 安装包（ZIP）](https://github.com/Kui6539/Lyrica-zh-Hans-patch/releases/download/v1.3/Lyrica-zh-Hans-patch-v1.3.zip)** · [发布说明](https://github.com/Kui6539/Lyrica-zh-Hans-patch/releases/tag/v1.3) · [特效中英文对照](特效名称对照.md)

## 选择版本

打开 `Lyrica.exe` 同目录下的 `BUILD_INFO.txt`，查看 `version` 和 `buildNumber`。

| Lyrica 版本 | 适用补丁 |
| --- | --- |
| 1.2.3（build 1013） | **v1.3**，支持从原版、v1.2 或 v1.2.1 直接安装 |
| 1.2.3（build 1013），需要经常切换界面语言 | [v1.2.1](https://github.com/Kui6539/Lyrica-zh-Hans-patch/releases/tag/v1.2.1)，仅替换简体中文语言表 |
| 1.1.0（build 1006） | [v1.1](https://github.com/Kui6539/Lyrica-zh-Hans-patch/releases/tag/v1.1) |
| 其他构建 | 暂不支持，请勿跨版本替换文件或还原备份 |

**v1.3 会修改多种语言共用的文字。** 切换到英文等其他语言后，部分标题和特效名称仍会显示中文。需要恢复时，请先用 v1.3 卸载补丁。

## v1.3 更新内容

- **启动页和编辑区**　补译 15 处固定文字，包括“项目”“全局特效”（Master FX）、“片段编辑器”（Clip Editor）、“轨道”（Tracks）和“媒体库”（Library）。
- **面板切换**　补译“轨道设置”“文件管理器”“项目信息”“项目设置”“制作信息”等 7 个动态标题，以及新建文本的默认内容。
- **特效和外观**　补译“打字机”“色彩扫过”“像素排序”“线条抖动”“半调网点”“双色调”等 61 个名称。
- **菜单与提示**　沿用 v1.2.1 审校过的 1,131 条界面文字和 505 条操作提示，保留 Windows 快捷键提示。

`Scale`（缩放）、`Scatter`（散开）和 `Twist`（扭转）同时用于输入或渲染功能，因此保留英文。字体名、部分字重、原生对话框和已有项目内容也可能显示英文。

## 安装与更新

1. 完全退出 Lyrica。建议在安装盘预留 1.5 GB 可用空间。
2. 下载并解压 `Lyrica-zh-Hans-patch-v1.3.zip`。GitHub 自动生成的 `Source code` 压缩包只含源码。
3. 双击 `Lyrica_简体中文补丁_v1.3.exe`，核对安装目录和构建号，输入 `1` 并按回车，等待提示“安装完成”。
4. 打开 Lyrica。如果界面仍是英文，在 **Settings → App Language** 中选择“简体中文”，然后重启 Lyrica。

安装器会查找常见的 Steam 库。如果找不到 Lyrica，请按提示粘贴 `Lyrica.exe` 所在文件夹的路径。找到多个安装目录时，请先选择目标目录的编号。

## 检查、卸载与备份

重新运行 **v1.3** 安装器，输入 `3` 检查状态。要卸载，请退出 Lyrica 后输入 `2`，将两份数据文件恢复到 build 1013 的官方原版。若想回到 v1.2.1，请先用 v1.3 还原，再运行旧版安装器。

| 文件 | 修改范围 |
| --- | --- |
| `Lyrica_Data/data.unity3d` | 两张简体中文语言表、启动页和编辑区布局 |
| `Lyrica_Data/il2cpp_data/Metadata/global-metadata.dat` | 按原索引替换 69 条文字，包含 61 个特效和外观名称、7 个标题及新建文本的默认内容 |

安装器会在这两份文件旁保留后缀为 `.zhpatch.1013.backup` 的原版备份，并在安装目录中记录补丁版本、归档旧安装记录。原厂 `GameAssembly.dll` 仅用于校验。安装器不会修改个人项目、素材或用户设置。

**Steam 更新后汉化消失或提示版本不匹配？** 更新或验证文件完整性可能覆盖补丁。请先核对构建号。若安装意外中断导致文件不匹配，可通过 Steam 验证 Lyrica 的文件完整性，确认仍为 build 1013 后再安装。

**提示备份损坏？** 先通过 Steam 验证文件完整性。若仍提示备份损坏，请将提示中指定的备份移出安装目录，保留该副本，再检查版本并重新安装。

## 校验与源码

安装器是未签名的社区工具，请保留系统安全防护。安装包不含 Lyrica 程序、完整资源或个人项目。可在 PowerShell 中运行以下命令，与[发布页](https://github.com/Kui6539/Lyrica-zh-Hans-patch/releases/tag/v1.3)的 SHA-256 比对。解压后的文件可用包内的 `SHA256SUMS.txt` 核对。

```powershell
(Get-FileHash .\Lyrica-zh-Hans-patch-v1.3.zip -Algorithm SHA256).Hash
```

<details>
<summary>使用 Python 从源码安装、校验或还原</summary>

正常使用安装器无需安装 Python。开发者可在 [source](source) 目录中使用 Python 3.11，将下方路径替换为实际的 Lyrica 安装目录。

```powershell
python -m pip install -r requirements.txt
python installer.py --check --game-dir "D:\Steam\steamapps\common\Lyrica"
```

如需安装或更新补丁，执行以下命令。第二条命令只读校验已安装的 v1.3。

```powershell
python installer.py --install --game-dir "D:\Steam\steamapps\common\Lyrica"
python verify.py --game-dir "D:\Steam\steamapps\common\Lyrica"
```

仅在需要恢复官方原版时执行卸载命令。

```powershell
python installer.py --uninstall --game-dir "D:\Steam\steamapps\common\Lyrica"
```

`verify.py` 会核对原版备份、汉化文件和原厂 DLL，检查语言表的键、占位符和换行，确认布局、特效名称及其他资源的变更范围。

</details>

已测试安装、升级、还原和异常回滚，详见[测试报告](installer_test_report.json)。测试副本已进入启动页，尚未逐项实测所有菜单、编辑、渲染和导出操作。
