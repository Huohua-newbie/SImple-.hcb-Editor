# FVP 分章构筑器 · 便携测试包

我们已经将绝大部分正常游戏中会使用到的指令纳入 DSL 语言。体验版三章 14,666 次剧情函数调用中，14,045 次使用正式指令（约 95.77%）。这是按调用次数统计，不是全引擎指令覆盖率。

[编辑入口](new_hcb_editor.py)：直接运行用记事本编辑默认剧本，--manual 打开手册，--notes 打印结项结论。[体验版配置](base/Sakura_trial.json) 与 [基底](base/new_base.chb) 同放 base/，不要用输出文件替换基底。

复制整个目录，保留子目录结构。安装 Python 3.11 或更高版本，进入本目录执行 `python new_hcb_build.py`。无第三方 Python 包依赖。

默认编辑 [剧本](base/Script.txt)，运行后生成 `.new_output.chb`、`base/sorted_script.txt` 和 `output_chapters.json`，同名文件会覆盖。保留原始基底和配置，实机测试请使用生成的成品及对应引擎、游戏资源，包内不含引擎和游戏资源。

章节选择默认可用；成就需在剧本开头声明 [append,achieve]，并携带 [可选成就模块](append/achieve.bin)，否则保留原鉴赏和开放条件。见 [扩展手册](append/append使用手册.md)。另附 [VN 测试剧本](append/vn_dia/demo.txt)，可在本目录执行 `python new_hcb_build.py --script append/vn_dia/demo.txt --output vn_test.chb`；中间稿与清单仍会覆盖。

## 更新约定

所有新功能、修复、示例和手册统一同步至本目录，不另建测试包。保留使用者的 base/Script.txt。交付前运行本目录的 1.bat，并核对 .new_output.chb。

[基础 DSL](basic/基础DSL指令一览.md) · [基础更新](basic/更新日志.md) · [VM 字节码](basic_vm/字节码写法一览.md) · [VM 更新](basic_vm/更新日志.md)
