# FVP 剧本 DSL 语法示范表

2026-12-13 · 主线为[分章构筑器](../test/new_hcb_build.py)和[变量与标签实现](../test/new_basic_vm.py)，默认[体验版配置](../test/Sakura_trial.json)。[单段版](../test/hcb_build.py)差异见末节。返回[成果分类](README.md)｜[中期总结](中期总结.md)。

## 两版构筑器的运行依赖与路径

以下路径均相对于 [`fvp_analysis/test/`](../test/)。两版只需要 Python 3 标准库和表中的本地文件，无需安装第三方包。表中每列前五行是启动前要准备的文件；复制时请保留子目录。

|用途|单段版（共 4 个必需文件）|分章版（共 5 个必需文件）|
|---|---|---|
|运行入口|[`hcb_build.py`](../test/hcb_build.py)|[`new_hcb_build.py`](../test/new_hcb_build.py)|
|同目录 VM 模块|[`basic_vm.py`](../test/basic_vm.py)|[`new_basic_vm.py`](../test/new_basic_vm.py)|
|默认基底|[`base/base.chb`](../test/base/base.chb)|[`new_base.chb`](../test/new_base.chb)|
|配置|无独立配置文件|[`Sakura_trial.json`](../test/Sakura_trial.json)（含基底名、编码与函数地址）|
|默认剧本|[`base/Script.txt`](../test/base/Script.txt)（单段首尾）|[`base/Script.txt`](../test/base/Script.txt)（按章组织）|
|可选输入|[`base/cg_loaded.txt`](../test/hcb_build.py#L664)（链接指向读取逻辑）|无此依赖|
|生成的脚本|[`.test.chb`](../test/hcb_build.py#L1870)|[`.new_output.chb`](../test/new_hcb_build.py#L1102)|
|其他生成物|无|[`base/sorted_script.txt`](../test/base/sorted_script.txt)（GBK 中间稿）、[`output_chapters.json`](../test/output_chapters.json)（章节清单）|

### 在 Windows 命令行运行

从工作区根目录进入构筑目录，然后根据剧本版本只选一条 Python 命令执行。两版默认读同一份剧本，不代表两种语法可以互换。输出同名时会覆盖，请先备份。

```bat
cd /d fvp_analysis/test
rem 单段版
python hcb_build.py
rem 或者使用分章版
python new_hcb_build.py
```

- **单段版要注意当前工作目录。** [VM 初始化](../test/basic_vm.py#L46)按模块位置找基底，而[主程序](../test/hcb_build.py#L1867)按当前工作目录读剧本和基底、写成品。请在上述目录运行，避免找不到文件或两次读到不同基底。手动 CG 清单按非空行两行一组：先写十六进制函数地址，下一行写 CG 名；缺失或解析异常时回退为空表。依赖预登记名称的剧本仍须提供清单或自行注册。
- **分章版默认路径以脚本目录为准。** [命令行入口](../test/new_hcb_build.py#L1099)允许指定配置、剧本、中间稿和输出。显式传入的相对路径按当前工作目录解析；[配置中的相对基底名](../test/new_hcb_build.py#L27)按配置文件所在目录解析。当前版本在处理命令行参数前已[读取默认基底](../test/new_basic_vm.py#L51)并加载默认配置，换用其他配置时也要保留这两个默认文件。章节清单固定写在成品旁，即使修改成品名也会覆盖同目录的旧清单。
- **不要混用同名副本。** 默认不读取 [`test/Script.txt`](../test/Script.txt) 或 [`test/base.chb`](../test/base.chb)。早期说明与表格不一致时，按当前入口和配置找文件。

分章版另存实验产物的例子（在上述构筑目录运行，使用新的输出目录）：

```bat
mkdir demo_out
python new_hcb_build.py --profile Sakura_trial.json --script base/Script.txt --sorted-script demo_out/sorted_script.txt --output demo_out/demo.chb
```

**验证范围：** 已分别在空临时目录只放入上表 4 个或 5 个必需文件，用单句剧本完成默认命令行构筑。反编译目录、验证报告、游戏程序及图像音频不参与这次构筑；成品在游戏内运行仍需要匹配的引擎和资源。

## 先写一个可汇合的分支

将以下内容单独保存为 UTF-8 剧本，在 test 目录用分章构筑器的 --script 指定输入。默认输入为 [base/Script.txt](../test/base/Script.txt)，不是上一级的同名文件。默认构建会更新中间稿、输出和同目录的章节清单；实验时应把 --sorted-script 与 --output 指向另建的空目录。

```text
@雨后
[msg,normal]
[dia,雨停了。]
[sel,start,接下来去哪里？]
[sel,op,去车站,::station]
[sel,op,留在这里,::stay]
[sel,end]
::station
[dia,沿着河走就到了。]
[jump,::join]
::stay
[dia,再等一会儿吧。]
::join
[dia,远处传来汽笛声。]
```

第一个分支必须主动跳到汇合点，否则会顺序执行第二段。章节之间由主控依次调用，不要跨章跳转。建议用独立行写注释（以 # 开头）。命令一行一条，使用半角方括号和英文逗号；参数不会统一去空格。正文用中文逗号，英文逗号即使加引号也会分列。源文件可用 UTF-8 或 GBK；中间稿需要能转成 GBK。下表示例彼此独立，编号只演示语法，不保证资源存在。

## 结构与定义

|写法|参数与用法|
|---|---|
|`@第一章`|单独一行，章名非空。原有 `[start]`、`[end]` 被清除后重建，每章另生成函数首尾。|
|`::again`、`[jump,::again]`|章内标签与无条件跳转。避免保留名 ::start、::end 及自动选项标签。|
|`[sel,start,去哪？]`、`[sel,op,回家,::home]`、`[sel,end]`|提问、逐项登记文字与目标、结束并分派。目标要另起一行定义。|
|`[bgload,500,ST_1_4,车站]`|新背景编号、资源名、可省的说明。先核对编号未占用。|
|`[cgload,000]`|注册 CG 名，保留前导零。|
|`[chaload,旅人,1:小林,2:店员]`|角色键及可选的编号:显示名列表，自动加入 -1:？？？。|

只有以上三类 load 自动前置。旧[分章说明](../test/new_hcb_build使用说明.md)所列 achieve_load 不在当前分章版的前置列表或命令分派中。

## 台词、音频与场景

|写法|参数与用法|
|---|---|
|`[cha,旅人]`、`[cha,旅人/小林,12]`|调用已登记角色，可指定显示名及语音编号；正文另写。|
|`[dia,你好。]`、`[dia,你好。,1,1]`|正文、可选字号档、附加标记。第三项按是否存在置位，写 0 也会置位。|
|`[msg,middle]`、`[msg,normal]`|居中或普通模式；框体操作还可用 boxin、boxout、effect_box、effect_boxout。|
|`[bgm,71]`、`[bgmstop]`、`[bgmstop,1000]`|按编号播放，停止时可给时长。|
|`[se,136]`、`[se,56,loop,85,8000]`、`[se,56,end,500]`|单次、循环（音量可省，末项为时间参数）、结束。|
|`[bg,500]`、`[bg,1,2]`|背景编号、可选变体参数；不要假定不同背景函数的变体含义相同。|
|`[cg,000]`、`[cg,000,0,0,2000,900]`|名称或名称、x、y、缩放参数、时间。当前实现用整数类型判断末项，文本传入的是字符串，不能依赖 900 生效，通常回落为 1000。|
|`[black]`、`[white]`、`[effect,0,1000]`|黑场、白场、转场。effect 只给时间则类型为 0。|
|`[wait,500]`、`[eyecatch,1]`、`[movie]`|等待、过场预设（1 至 6 或省略）、调用既定影片入口，不接受任意路径。|

## 立绘、镜头与特效

|写法|参数与用法|
|---|---|
|`[bs,1,1,1,1]`、`[bs,1,1,1,1,-10]`|角色、姿势、服装、表情。-10 为特殊短式。|
|`[bs,1,1,1,1,0,m,0,0,0,1]`|前四项后依次为构图参数、站位 l/m/r（左中右）、z、x、y、层参数。普通长式不要截断；层参数不等于最终遮挡次序。|
|`[bsfade]`、`[bs_fade,1,500]`|前者依赖最近一次 bs 记录，后者显式传角色号与可选参数。|
|`[bs_move,1,100,0,500]`|角色、dx、dy、时间；还可在时间前插入一个数值参数。|
|`[bs_color,1,255,200,180]`、`[bs_ani,1,2]`|角色与 RGB；动画传两个整数，效果依具体资源。|
|`[v3d,0,0,450]`、`[v3d,0,0,450,1000]`|镜头 x、y、z；省略时间走快速入口。|
|`[motion,0,0,0,500]`、`[shake,3,1,8]`|舞台 x、y、z、时间；震动次数、模式、幅度。|
|`[ef,08,8]`、`[ef,yoru,off]`|特效分支与参数，off 用于关闭。|
|`[snow,20010]`、`[fog]`、`[endback,1]`|雪效参数、雾效、收尾背景参数；按基底核对编号。|

## 状态与扩展

以下槽号仅为语法占位，未声明为空闲。实用前查全局变量扫描报告，表槽须有正确类型。

|写法|参数与用法|
|---|---|
|`[global_set,100,1]`、`[global_table_set,101,2,1]`|槽、值；表版在槽后加下标。|
|`[global_add,100,1]`、`[global_minus,100,1]`|槽、增减量。|
|`[global_table_add,101,2,1]`、`[global_table_minus,101,2,1]`|槽、下标、增减量。|
|`[global_eq,100,1,::other]`、`[global_comp,100,eq,1,::other]`|等价。比较为假才跳到 other，真则执行下一行。|
|`[global_table_comp,101,2,neq,0,::empty]`|表项不等于零则继续，否则跳转。比较符：eq、neq、larger、lesser。|
|`[jz,::other]`、`[ret]`|底层条件跳转需要栈上已有条件；直接返回会绕过后面的章节收尾。|
|`[ssel]`、`[achieve,1]`|调用章节选择、触发指定成就（当前方案 1 至 69）。|
|`[achievement_gallery]`、`[album]`|同一鉴赏页入口，依赖基底与配套图像。|
|`[test,pushint(1)]`|调试用，分章版限制表达式。会改变栈，不要当作无副作用的打印。|

## 单段版迁移

[原命令入口](../test/hcb_build.py#L1624)按顺序处理：先放资源定义，再用 `[start]` 和 `[end]` 包住单段剧情。章节名不生成主控。旧版 `[ssel]` 在 start 前生成、之后调用；`[achieve]` 用于前置生成，`[achieve_load,图名]` 是旧版资源入口。分章版改用基底已有函数，不要照搬这些生成指令。旧版未知命令可能被跳过，且 test 直接求值，勿运行不可信剧本。
