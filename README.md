# Lyrica 简体中文补丁

适用于 **Windows Steam 版 Lyrica 1.2.3（build 1013）**。这款非官方补丁将更多菜单、按钮和操作提示译为简体中文，并统一了剪辑、动画和调色术语。

**[下载 v1.2.1 安装包（ZIP）](https://github.com/Kui6539/Lyrica-zh-Hans-patch/releases/download/v1.2.1/Lyrica-zh-Hans-patch-v1.2.1.zip)** · [发布说明](https://github.com/Kui6539/Lyrica-zh-Hans-patch/releases/tag/v1.2.1) · [旧版补丁（build 1006）](https://github.com/Kui6539/Lyrica-zh-Hans-patch/releases/tag/v1.1)

## 安装与更新

不确定该下载哪个补丁？打开 `Lyrica.exe` 同目录下的 `BUILD_INFO.txt`，查看 `version` 和 `buildNumber`。

| Lyrica 版本 | 适用补丁 |
| --- | --- |
| 1.2.3（build 1013） | **v1.2.1**，支持从原版安装或从本地版 v1.2 直接升级 |
| 1.1.0（build 1006） | [v1.1](https://github.com/Kui6539/Lyrica-zh-Hans-patch/releases/tag/v1.1) |
| 其他构建 | 暂不支持，请勿跨版本替换文件或还原备份 |

1. **完全退出 Lyrica**。建议在安装盘预留 1.5 GB 可用空间。
2. 下载并解压 `Lyrica-zh-Hans-patch-v1.2.1.zip`。GitHub 自动生成的 `Source code` 压缩包只含源码。
3. 双击 `Lyrica_简体中文补丁_v1.2.1.exe`。核对安装目录和构建号，在主菜单输入 `1` 并按回车，等待提示“安装完成”。
4. 启动 Lyrica。如果界面仍是英文，请打开 **Settings**，在 **App Language** 中选择“简体中文”，然后重启 Lyrica。

安装器会自动查找常见的 Steam 库。如果找不到 Lyrica，请按提示粘贴 `Lyrica.exe` 所在的文件夹路径。找到多个安装目录时，先输入目标目录的编号。

## v1.2.1 更新内容

本次共审校 1,131 条界面文字和 505 条操作提示。与 build 1013 自带的简体中文相比，修订了 **705 条界面文字和 183 条提示**，快捷键提示采用 Windows 键名。

- **剪辑与动画**　统一“时间线”“素材入点”“锚点”等术语，区分“复制”和“创建副本”，明确禁用片段与音频静音的区别。
- **文字与特效**　区分“字符间距”和“字偶间距”，补全 CMYK 半调说明，明确淡入和淡出开关各自的作用。
- **导出与分享**　完善透明素材导出、视频编码和项目打包的操作提示。

补丁只替换资源文件 `Lyrica_Data/data.unity3d` 中的两张简体中文表。安装器仅校验原厂 `GameAssembly.dll`，保留其数字签名。你的项目、素材和用户设置不会被修改。

部分特效名称、原生菜单、面板标题和字体字重仍可能显示英文。v1.1 中用于翻译特效名称的 DLL 改动仅适用于 build 1006。

<details>
<summary>查看 21 个常见特效的中英文对照</summary>

| 特效 | 中文 | 特效 | 中文 | 特效 | 中文 |
|---|---|---|---|---|---|
| Fade | 淡入淡出 | Slide | 滑动 | Stagger | 交错 |
| Scale | 缩放 | Spin | 旋转 | Flip | 翻转 |
| Skew | 倾斜 | Spread | 展开 | Blink | 闪烁 |
| Blur | 模糊 | Pixel Sort | 像素排序 | Dissolve | 溶解 |
| Liquid Warp | 液态扭曲 | RGB Split | RGB 分离 | Glow Burst | 爆发光晕 |
| Glitch | 故障 | Scramble | 乱码 | Frame | 边框 |
| Shape Trace | 形状描摹 | Pixelate | 像素化 | Shatter | 破碎 |

</details>

## 卸载与备份

退出 Lyrica，重新运行 v1.2.1 安装器。输入 `2` 还原 build 1013 的原版资源。如需复查安装或还原结果，请重新运行安装器，在主菜单输入 `3` 查看状态。

首次安装时，安装器会在 Lyrica 目录下创建 `Lyrica_Data/data.unity3d.zhpatch.1013.backup`，卸载后仍会保留。旧版 v1.1 的 `.zhpatch.backup` 文件不会被覆盖，旧安装记录会另存为 `Lyrica_zh-Hans_patch.previous-*.json`。

**Steam 更新后汉化消失了？** 更新或验证文件完整性可能会覆盖补丁。请先检查构建号。如果仍是 build 1013，可重新运行安装器，按提示安装。

**提示备份缺失或损坏？** 先用 Steam 验证 Lyrica 的文件完整性。若安装器仍提示备份损坏，请将提示中指定的备份移出安装目录，再检查版本并重新安装。

## 文件校验与源码

安装器是未签名的社区工具，在本机生成并校验汉化资源。发行包不含 Lyrica 程序、完整资源或个人项目。请保留系统安全防护。

<details>
<summary>核对下载包和程序文件的 SHA-256</summary>

可在 PowerShell 中进入下载目录，运行以下命令，将结果与[发布页](https://github.com/Kui6539/Lyrica-zh-Hans-patch/releases/tag/v1.2.1)上的 SHA-256 比对。解压后的文件请使用同一压缩包内的 `SHA256SUMS.txt` 校验。

```powershell
(Get-FileHash .\Lyrica-zh-Hans-patch-v1.2.1.zip -Algorithm SHA256).Hash
```

| 文件 | SHA-256 |
|---|---|
| build 1013 原版 data.unity3d | `d56b53aa78d3ed13b08d885a37b0329d9275e79ff65b89665c425010f6565cc6` |
| v1.2.1 汉化后 data.unity3d | `b4ee1ce9f0983cf381f1d0a99381b76c58091d2e2ed83c55a3d43589b1e4058d` |
| 原厂 GameAssembly.dll | `20f272d66afa4151eef3e5800f151aa449b03209e39e742380c676ff03457b34` |

</details>

<details>
<summary>使用 Python 从源码安装、校验或还原</summary>

在 [source](source) 目录中使用 Python 3.11。将下方示例路径替换为你的 Lyrica 安装目录，先安装依赖并检查版本。

```powershell
python -m pip install -r requirements.txt
python installer.py --check --game-dir "D:\Steam\steamapps\common\Lyrica"
```

如需从源码安装并进行只读校验，可执行以下命令。

```powershell
python installer.py --install --game-dir "D:\Steam\steamapps\common\Lyrica"
python verify.py --game-dir "D:\Steam\steamapps\common\Lyrica"
```

仅在需要恢复原版时执行卸载命令。

```powershell
python installer.py --uninstall --game-dir "D:\Steam\steamapps\common\Lyrica"
```

`verify.py` 会核对原版备份、汉化资源和原厂 DLL，检查 `strings.zh-Hans` 与 `tips.zh-Hans` 中的键、占位符和换行，并确认其他 Unity 对象及二进制资源流未变。

</details>

已测试安装、升级、还原和失败回滚，详情见[测试报告](installer_test_report.json)。测试未覆盖所有编辑、渲染和导出操作。
