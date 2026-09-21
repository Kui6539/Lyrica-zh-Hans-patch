# Lyrica 简体中文补丁 v1.1

适用于 Windows Steam 版 **Lyrica 1.1.0（build 1006）**。非官方补丁，不能用于其他构建版本。

## 更新内容

包含 v1.0 的界面和提示语翻译；新增 21 个硬编码特效名称的显示汉化，包括下拉列表及当前选中项。

| 原文 | 中文 | 原文 | 中文 |
| --- | --- | --- | --- |
| Fade | 淡入淡出 | Slide | 滑动 |
| Stagger | 交错 | Scale | 缩放 |
| Spin | 旋转 | Flip | 翻转 |
| Skew | 倾斜 | Spread | 展开 |
| Blink | 闪烁 | Blur | 模糊 |
| Pixel Sort | 像素排序 | Dissolve | 溶解 |
| Liquid Warp | 液态扭曲 | RGB Split | RGB 分离 |
| Glow Burst | 爆发光晕 | Glitch | 故障 |
| Scramble | 乱码 | Frame | 边框 |
| Shape Trace | 形状描摹 | Pixelate | 像素化 |
| Shatter | 破碎 | | |

新增特效名称汉化仅在简体中文模式生效。只改变显示文字，不改特效枚举、项目序列化标识或效果算法。仍有其他硬编码英文（例如部分原生菜单、面板标题、字体字重）尚未处理；本版不声称全软件百分之百汉化。

## 安装 / 从 v1.0 升级

1. 完全退出 Lyrica。
2. 解压本包，双击 `Lyrica_简体中文补丁_v1.1.exe`。
3. 确认显示的游戏目录，输入 `1` 安装。
4. 启动 Lyrica，界面语言选择“简体中文”。

无需先安装 v1.0，已有 v1.0 可以直接升级。

安装器会自动查找以下位置：

- 补丁 EXE 所在目录及其上一级目录；
- Steam 默认安装目录；
- 各磁盘下常见的 `Steam` 和 `SteamLibrary` 游戏库目录。

大多数常规 Steam 安装可以自动定位。如果对方使用了名称或层级比较特殊的自定义 Steam 库，安装器可能找不到。此时请退出安装器，将补丁 EXE 复制到 `Lyrica.exe` 所在目录后重新运行。安装器还会校验游戏文件版本，不会仅凭目录或文件同名就直接修改。

安装通常需要数十秒，建议预留 1.5 GB 磁盘空间。

## 卸载与备份

再次运行 **v1.1** 安装器，输入 `2` 即可恢复原版。不要用 v1.0 安装器卸载 v1.1，因为旧版不处理 DLL。

原版备份保存在游戏目录：

- `Lyrica_Data/data.unity3d.zhpatch.backup`
- `GameAssembly.dll.zhpatch.backup`

卸载成功后仍保留这两份原版备份，方便核验和重复安装。补丁不会改动你的项目、素材和存档。重要项目仍建议自行备份。

## 版本保护与已完成测试

- 对资源包和 DLL 均执行完整 SHA-256 校验；未知或 Steam 更新后的文件会被拒绝，卸载也不会用旧备份覆盖未知新版本。
- 两个文件全部生成和校验成功后才替换；替换发生异常时尝试回滚，原版备份保留。
- 测试覆盖原版安装、重复安装、v1.0 升级、完整还原、未知版本拒绝，以及模拟第二个文件替换失败时回滚。
- 在隔离的完整程序副本中实际检查了入场动态菜单、当前选中项、切换到“滑动”和保存项目；保存的效果标识仍为 `FXInText002`。
- 机器码测试覆盖 21 个名称、非特效下拉框、英文模式和两个加载地址，共 880 个用例。未对所有编辑、渲染及导出功能进行穷尽测试。

## Steam 更新

更新或“验证游戏文件完整性”可能覆盖补丁。建议更新前用本安装器卸载。更新后若哈希不匹配，请等待对应补丁，不要强行覆盖 DLL 或手工恢复旧备份。

## 分发与源码

可将本 ZIP 整包分享；不需要附带你自己的游戏目录、项目或 `.zhpatch.backup`。安装器不联网、不上传文件，不包含完整游戏程序或完整资源包。由使用者本机的正版文件生成补丁结果。

`source` 内含安装器、显示补丁应用代码、版本专用补丁数据与翻译表；`third_party_licenses` 是随包运行组件的许可证。EXE 为未签名的社区工具；若系统拦截，请不要关闭安全防护，可选择审查源码后自行运行。

源码运行要求 Python 3.11 与 `UnityPy==1.25.3`，在 `source` 目录运行：

```powershell
python installer.py --check --game-dir "D:\Steam\steamapps\common\Lyrica"
python installer.py --install --game-dir "D:\Steam\steamapps\common\Lyrica"
python installer.py --uninstall --game-dir "D:\Steam\steamapps\common\Lyrica"
```

支持的官方资源哈希：

```text
data.unity3d   063d4a1538d3a3ab6ed7a670f93edbfbf646008bb74ae1fa8ec07506499e1201
GameAssembly  4f7d645c1ed1e8e10b47c8a2c84deff436af2758f02cf95d3538d6b290105dc8
```
