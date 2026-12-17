from pathlib import Path
import argparse
import subprocess

ROOT = Path(__file__).resolve().parent
SCRIPT = ROOT / 'base' / 'Script.txt'
MANUAL = ROOT / 'basic' / '基础DSL指令一览.md'
NOTES = '我们已经将绝大部分正常游戏中会使用到的指令纳入 DSL 语言。体验版三章 14,666 次剧情函数调用中，14,045 次使用正式指令（约 95.77%）。这是按调用次数统计，不是全引擎指令覆盖率。 按编号停止只停指定音效；全停同时停止两路普通音效。两种操作本轮听感均为立即停止，不保证传入时间等于实际淡出时长。开启语音不中止后，推进有声台词再停止可截断语音；350 毫秒是测试稿主动等待。界面图元 291、293 在对照中无可见差异，保留原调用，不单独封装。'


def main():
    parser = argparse.ArgumentParser(description='编辑默认剧本或查看 DSL 手册', epilog=NOTES)
    parser.add_argument('--manual', action='store_true', help='打开基础指令手册')
    parser.add_argument('--notes', action='store_true', help='打印三轮复核结论')
    args = parser.parse_args()
    if args.notes:
        print(NOTES)
        return
    target = MANUAL if args.manual else SCRIPT
    if not target.is_file():
        parser.error(f'找不到文件：{target}')
    subprocess.Popen(['notepad.exe', str(target)])


if __name__ == '__main__':
    main()
