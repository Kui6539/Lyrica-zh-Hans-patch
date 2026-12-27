# Lyrica 简体中文补丁 v1.2.1

适用于 **Windows Steam 版 Lyrica 1.2.3（build 1013）**。这是非官方汉化补丁。

**[下载 v1.2.1 安装包](https://github.com/Kui6539/Lyrica-zh-Hans-patch/releases/download/v1.2.1/Lyrica-zh-Hans-patch-v1.2.1.zip)** · [查看发布说明](https://github.com/Kui6539/Lyrica-zh-Hans-patch/releases/tag/v1.2.1) · [旧版 1.1.0（build 1006）专用补丁](https://github.com/Kui6539/Lyrica-zh-Hans-patch/releases/tag/v1.1)

## 安装与更新

1. 退出 Lyrica。下载 `Lyrica-zh-Hans-patch-v1.2.1.zip` 并完整解压。GitHub 自动生成的 Source code 压缩包只提供源码。
2. 双击 `Lyrica_简体中文补丁_v1.2.1.exe`，确认安装目录、软件版本和构建号。建议预留 1.5 GB 可用磁盘空间。
3. 输入 `1` 安装，等待显示“安装完成”。如需检查当前状态，输入 `3`。
4. 启动 Lyrica。若显示其他语言，请在设置中将界面语言选为“简体中文”，退出并重新启动。

| 当前状态 | 操作 |
|---|---|
| build 1013 原版 | 直接安装。Steam 从旧版升级后，旧备份可以保留。 |
| build 1013 本地补丁 v1.2 | 可直接升级。安装器使用已校验的原版备份重新生成资源。 |
| build 1006 仍在使用 v1.1 | 继续使用 [v1.1](https://github.com/Kui6539/Lyrica-zh-Hans-patch/releases/tag/v1.1)。升级软件前请用对应版本的安装器还原。 |
| 其他构建或文件校验不匹配 | 安装和还原都会停止。请勿从其他版本手动复制资源或 DLL。 |

安装器会查找常见 Steam 库。若没有找到自定义安装目录，可将安装器复制到 `Lyrica.exe` 所在目录运行，或用 `--game-dir` 指定目录。

## 本次更新

按 build 1013 重新整理了 1,131 条界面文字和 505 条提示。与该构建自带的简体中文相比，修改了 705 条界面文字和 183 条提示。更新涵盖专业模式、轨道和标记、关键帧、场景特效、调色、透明素材导出、视频编码和项目打包。

- 区分“复制”和“创建副本”，区分片段的启用与禁用和音频静音。
- 统一“时间线”“素材入点”“锚点”“字符间距”“字偶间距”等术语，补全 CMYK 半调说明，分别说明淡入和淡出开关的效果。
- 保留时间格式、数值占位符、文件扩展名和署名。快捷键提示采用 Windows 键名。

**汉化范围**　只改动 `Lyrica_Data/data.unity3d` 内的 `strings.zh-Hans` 和 `tips.zh-Hans`。安装器核对原厂 `GameAssembly.dll`，保留其数字签名。不会修改项目、素材和用户设置。

**已知限制**　旧版 v1.1 的特效名称补丁仅适用于 build 1006。本版没有移植该 DLL 改动。部分特效下拉框、原生菜单、面板标题和字体字重可能仍为英文。特效名称可参考下表。

<details>
<summary>常见特效中英文对照</summary>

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

退出 Lyrica，再运行 v1.2.1 安装器，输入 `2` 即可还原 build 1013 的原版资源。

- 安装器在软件目录中创建 `Lyrica_Data/data.unity3d.zhpatch.1013.backup`。还原后继续保留。
- v1.1 留下的 `.zhpatch.backup` 文件不会被覆盖。旧安装记录会另存为 `Lyrica_zh-Hans_patch.previous-*.json`。
- Steam 更新或验证文件完整性可能覆盖补丁。重新安装前先检查构建号。若当前版本的备份缺失或损坏，请保留已有文件，先用 Steam 验证完整性，再将损坏的备份移出安装目录。

## 校验与源码

安装器为未签名的社区工具，在本机生成并校验资源。可对照 Release 中的 ZIP 校验值、包内的 `SHA256SUMS.txt` 或查阅源码。请保留系统安全防护。发行包不含 Lyrica 程序、完整资源或个人项目。

在 `source` 目录中用 Python 3.11 安装依赖并检查版本。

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

`verify.py` 会检查原版备份、汉化资源和原厂 DLL 比对结果，核对两张翻译表的键、占位符和换行，并确认其他 Unity 对象及二进制资源流未变。测试范围见 [installer_test_report.json](installer_test_report.json)。未逐一测试所有编辑、渲染和导出操作。

| 文件 | SHA-256 |
|---|---|
| build 1013 原版 data.unity3d | `d56b53aa78d3ed13b08d885a37b0329d9275e79ff65b89665c425010f6565cc6` |
| v1.2.1 汉化后 data.unity3d | `b4ee1ce9f0983cf381f1d0a99381b76c58091d2e2ed83c55a3d43589b1e4058d` |
| 原厂 GameAssembly.dll | `20f272d66afa4151eef3e5800f151aa449b03209e39e742380c676ff03457b34` |
