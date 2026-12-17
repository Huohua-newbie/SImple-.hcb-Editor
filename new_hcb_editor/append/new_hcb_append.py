# 维护准则：每次更新必须同步 append使用手册.md（支持功能 → 声明方法 → 可用 DSL）。
from hashlib import sha256
from pathlib import Path
import new_basic_vm as vm
from new_basic_vm import call_function, function_def, pushnil, pushint, pushstr, ret

PACKAGES = {'vn_dia':'vn', 'achieve':'achieve', 'album':'achieve', 'achievement_gallery':'achieve'}
ACHIEVE_HASH = '6c8d46fc31fbe32dec7cba9fb6dace39e1d86eaab58711dc74d3ddefcf9f263a'

def declaration(args):
    if len(args)!=1 or args[0].strip() not in (set(PACKAGES.values()) | {'ssel','achieve'}):
        raise ValueError(f'未知 append 声明：{args}')
    return args[0].strip()

class Session:
    def __init__(self, encoding, normal, init, middle, prepare, advance):
        self.services = (middle, prepare, advance)
        self.encoding, self.normal, self.init = encoding, normal, init
        self.used = set()
        self.achievements = {}
        self.gallery = None

    def declare(self, args):
        if declaration(args)=='achieve':
            self.used.add('achieve')

    def emit(self, cmd, args):
        if cmd == 'append':
            self.declare(args)
            return b''
        if PACKAGES[cmd]=='achieve':
            if 'achieve' not in self.used:
                raise ValueError('请先在剧本开头声明 [append,achieve]，该功能会替换鉴赏并强制开放')
            if cmd=='achieve':
                if len(args)!=1 or int(args[0]) not in self.achievements:
                    raise ValueError('成就编号必须在 1 至 69 之间')
                return call_function(self.achievements[int(args[0])])
            if args: raise ValueError('成就鉴赏不接受参数')
            return call_function(self.gallery)
        self.used.add(PACKAGES[cmd])
        return vn_dia(args, self.encoding)

    def install_achieve(self, data):
        code = Path(__file__).with_name('achieve.bin').read_bytes()
        if sha256(code).hexdigest()!=ACHIEVE_HASH or len(code)!=0x127BC-0xC2CC:
            raise ValueError('成就模块版本不匹配')
        if self.gallery!=0xD23F or self.achievements!={i+1:0xC3B1+54*i for i in range(69)}:
            raise ValueError('成就地址与体验版配置不符')
        desc=int.from_bytes(data[:4],'little')
        # 两种构筑共享相同的存档布局；此处只验证，不改写区长。
        if data[desc+4:desc+8] != bytes.fromhex('dc07df03'):
            raise ValueError('成就需要第一全局区 2012、第二全局区 991 的新版基底')
        changes=[(0xC2CC,bytes(len(code)),code),
                 (0x7314D,call_function(0x74041),call_function(self.gallery))]
        for pos in (0x60335,0x6155C,0x61787,0x618E8):
            changes.append((pos,bytes.fromhex('0f0300'),bytes.fromhex('0c0000')))
        buf=bytearray(data)
        for pos,before,after in changes:
            if data[pos:pos+len(before)]!=before:
                raise ValueError(f'成就模块与基底冲突: {pos:#x}')
            buf[pos:pos+len(after)]=after
        return bytes(buf)

    def install(self, data):
        if 'achieve' in self.used: data=self.install_achieve(data)
        if 'vn' not in self.used: return data
        image = vn_function(self.normal, self.init, *self.services)
        lo, hi = VN_ENTRY, VN_ENTRY + VN_CAPACITY
        current = data[lo:hi]
        if len(image)>VN_CAPACITY or len(current)!=VN_CAPACITY: raise ValueError('VN 区长度不符')
        image = image.ljust(VN_CAPACITY, bytes(1))
        known = any(not any(current[i:]) and sha256(current[:i]).hexdigest()==h
                    for i,h in ((206,PREVIOUS_VN),(256,NATIVE_VN),(320,OLD_PAGE),(320,OLD_LINE),(320,OLD_REDRAW),(640,OLD_SPLIT),(640,OLD_GROUP),(1024,OLD_SWAP),(1024,OLD_Y356),(1024,OLD_VN_MENU)))
        if current not in (image, bytes(VN_CAPACITY)) and not known:
            raise ValueError('VN 预留区冲突，拒绝覆盖')
        # 只在引用 VN 的成品中替换三个原生重建调用。
        patched = bytearray(data)
        patched[lo:hi] = image
        for site in REBUILD_CALLS:
            original = call_function(REBUILD)
            if data[site:site+5] not in (original,call_function(RESTORE)):
                raise ValueError(f'显示组重建调用与配置不符: {site:#x}')
            patched[site:site+5] = call_function(RESTORE)
        # 仅在 VN 成品中扩充原生输入分派，保持原生下滚代码不变。
        install_enter(patched)
        install_vn_fade(patched)
        return bytes(patched)

OLD_GROUP = 'f96b6ac5ea690d7e6f195896082d8b1aa35c32ee9b472d77c430db9634c87c85'
VN_FRONT = 1875
OLD_SPLIT = 'a20695e232aa620dcfb8928f48341215efccb856a430b0313b5e0735138971e4'
OLD_LINE = 'e275fe13c1317a2a22facb89ec1e5508c19aee188bf786f69d50e5073d2900da'
OLD_REDRAW = '284c3505a3379cb8abe91fc950f0737e69848a8e4333d78fa7b3265aca48fcf3'
VN_TOP, VN_BOTTOM = 1895, 1896
OLD_PAGE = 'c17b790b5d32dc1f36aaa3ef234bd77f5967ade7df2bb6c135fa6549e81d7b94'
LOG_LIMIT = 510
NATIVE_VN = 'd00e570fc70566334c91bb0ce3f36a29b5e2bb5e6215890b99008aa7efd1fa31'
PREVIOUS_VN = '68d3efeea4de1e9f3592084524a5a4d8a6f95f872dadd44215ef769c37b922b7'
VN_ENTRY = 0x13000
VN_CAPACITY = 0x700
VN_BOTTOM_PAD = 5
VN_FADE_IN_MS, VN_FADE_OUT_MS = 240, 500
VN_PROMPT_Y = 13
VN_PROMPT_INSET = 40
VN_PROMPT_ORIGIN_Y = 675
SHADE_ENTER, SHADE_LEAVE, VN_CONFIRM = 0x13500, 0x13580, 0x13600
SHADE_SHOW, SHADE_REBUILD, SHADE_HIDE = 0x13400, 0x13480, 0x134A0
VN_SHADE = 559
VN_SHADE_ALPHA = 108
VN_VIEW_W, VN_VIEW_H = 1280, 720
VN_EM, VN_X_ADJUST = 33, 0
OLD_VN_MENU = '46b6864972ad0c5d2bf8393c675aa517590af2d385c2a95572bbe083aa545f79'
OLD_Y356 = 'af1b56571a46df9084c41e992a9403a4629a76d6b508504bd41b1f1940201601'
REBUILD, RESTORE = 0x2A4F4, VN_ENTRY + 0x300
REBUILD_CALLS = (0x2A4DE, 0x2A4ED, 0x2A708)
VN_ROWS, VN_TEXT = 1897, 1898
VN_COLS, VN_LINES = 24, 16
VN_TEXT_X = (VN_VIEW_W - VN_COLS * VN_EM) // 2 + VN_X_ADJUST
VN_LINE_PITCH = 42
VN_PANEL_STRIDE = (VN_LINES // 2) * VN_LINE_PITCH
OLD_SWAP = '5248ba2ff42f5f659e9511c634bb08d7674ade89a8f1cd3f4e85630e645dd43b'


def vn_function(normal, init, middle, prepare, advance, entry=VN_ENTRY):
    # 每次只传一行。首行携带段落行数；后续行为 0；第三参为段末标志，不再传入横坐标。
    c = vm.Labels(entry)
    emit = c.code.extend
    g, n, put = vm.pushglobal, vm.pushint, vm.popglobal
    def sys(name, *args):
        def val(i):
            return i if isinstance(i,bytes) else (pushnil() if i is None else n(i))
        return b''.join(val(i) for i in args)+vm.syscall(name)
    # 两组专用图元：554/555 与 556/557，文本槽 11/12 与 13/14。
    empty = pushnil()+put(VN_TOP)+pushnil()+put(VN_BOTTOM)+n(0)+put(VN_ROWS)
    emit(function_def(3, 1))
    line,count,last = (vm.push_stack(x) for x in ('a1','a2','a3'))
    i,store = vm.push_stack_offset(0),vm.pop_stack_offset(0)
    def offset(base, delta):
        return n(base)+delta+vm.add_vm()
    def loop_start(label):
        emit(n(0)+store)
        c.mark(label)
    def loop_end(label):
        emit(i+n(1)+vm.add_vm()+store+i+n(4)+vm.greater_eq_vm())
        c.branch(vm.jz,label)
    prim,buf = offset(554,i),offset(11,i)
    emit(count+n(0)+vm.lesser_vm())
    c.branch(vm.jz,'%body')
    emit(g(VN_ROWS)+pushnil()+vm.neq_vm())
    c.branch(vm.jz,'%done')
    emit(empty+pushnil()+put(VN_TEXT))
    loop_start('%release')
    emit(sys('PrimSetAlpha',prim,0))
    emit(count+n(-2)+vm.eq_vm())
    c.branch(vm.jz,'%keep')
    emit(sys('PrimGroupOut',prim)+sys('TextClear',buf))
    c.mark('%keep')
    loop_end('%release')
    emit(count+n(-2)+vm.eq_vm())
    c.branch(vm.jz,'%done')
    emit(call_function(SHADE_LEAVE)+pushnil()+put(VN_FRONT)+pushnil()+put(VN_ROWS)+normal+call_function(0x34FB5))
    c.mark('%done')
    emit(ret())
    c.mark('%body')
    emit(count+n(0)+vm.greater_vm())
    c.branch(vm.jz,'%more')
    emit(g(VN_ROWS)+pushnil()+vm.neq_vm())
    c.branch(vm.jz,'%first')
    emit(g(VN_ROWS)+count+vm.add_vm()+n(VN_LINES)+vm.greater_vm())
    c.branch(vm.jz,'%room')
    c.branch(vm.jump,'%fresh')
    c.mark('%first')
    emit(middle+call_function(SHADE_ENTER)+sys('TextClear',0)+n(0)+put(VN_FRONT))
    loop_start('%setup')
    y = n(20)+i+n(2)+vm.mod_vm()+n(VN_PANEL_STRIDE)+vm.times_vm()+vm.add_vm()
    emit(sys('PrimSetText',prim,buf,VN_TEXT_X,y)+sys('TextBuff',buf,1024,340+VN_BOTTOM_PAD))
    emit(sys('PrimSetAlpha',prim,0)+sys('PrimGroupIn',prim,767)+sys('PrimSetDraw',prim,1))
    emit(sys('TextFont',buf,-1,None)+sys('TextColor',buf,10,11,100))
    emit(sys('TextFunction',buf,0,2,2)+sys('TextSize',buf,VN_EM,16)+sys('TextOutSize',buf,5,4))
    emit(sys('TextShadowDist',buf,5)+sys('TextSpace',buf,0,0)+sys('TextFormat',buf,-5,-5,42,VN_LINE_PITCH,-2,-2))
    emit(sys('TextSpeed',buf,0))
    loop_end('%setup')
    c.mark('%fresh')
    emit(empty)
    c.mark('%room')
    emit(line+pushnil(2)+n(1)+call_function(prepare)+line+put(VN_TEXT))
    c.branch(vm.jump,'%cache')
    c.mark('%more')
    emit(g(VN_TEXT)+line+vm.add_vm()+put(VN_TEXT))
    c.mark('%cache')
    emit(g(VN_ROWS)+n(VN_LINES//2)+vm.lesser_vm())
    c.branch(vm.jz,'%bottom')
    for slot,label in ((VN_TOP,'%upper'),(VN_BOTTOM,'%bottom')):
        c.mark(label)
        emit(g(slot)+pushnil()+vm.neq_vm())
        c.branch(vm.jz,label+'0')
        emit(g(slot)+pushstr(chr(126))+vm.add_vm()+line+vm.add_vm()+put(slot))
        c.branch(vm.jump,'%added')
        c.mark(label+'0')
        emit(line+put(slot))
        if slot==VN_TOP:c.branch(vm.jump,'%added')
    c.mark('%added')
    emit(g(VN_ROWS)+n(1)+vm.add_vm()+put(VN_ROWS)+last)
    c.branch(vm.jz,'%done')
    # 在不可见组完整绘制；等一帧再切换，中间不清当前可见组。
    emit(n(2)+g(VN_FRONT)+vm.minus_vm()+store)
    emit(sys('TextClear',buf)+sys('TextPrint',buf,g(VN_TOP)))
    emit(g(VN_BOTTOM)+pushnil()+vm.neq_vm())
    c.branch(vm.jz,'%ready')
    lower = offset(12,i)
    emit(sys('TextClear',lower)+sys('TextPrint',lower,g(VN_BOTTOM)))
    c.mark('%ready')
    emit(sys('ThreadNext'))
    emit(sys('PrimSetAlpha',prim,255))
    emit(g(VN_BOTTOM)+pushnil()+vm.neq_vm())
    c.branch(vm.jz,'%swap')
    emit(sys('PrimSetAlpha',offset(555,i),255))
    c.mark('%swap')
    emit(sys('PrimSetAlpha',offset(554,g(VN_FRONT)),0))
    emit(sys('PrimSetAlpha',offset(555,g(VN_FRONT)),0)+i+put(VN_FRONT))
    for field, value in enumerate((g(234),g(VN_TEXT),g(293))):
        emit(n(field)+value+vm.syscall('HistorySet'))
    emit(g(VN_TEXT)+vm.syscall('TextTest')+vm.push_ret()+put(240))
    emit(pushnil()+put(118)+g(VN_TEXT)+put(232)+pushnil()+put(231))
    emit(call_function(VN_CONFIRM)+ret())
    body = c.finish()
    if entry != VN_ENTRY or len(body)>RESTORE-entry:
        raise ValueError('VN 主函数越界')
    if entry+len(body)>FADE_CODE: raise ValueError('VN 主体侵入收尾分派')
    image = body.ljust(RESTORE-entry, bytes(1)) + vn_rebuild()
    if entry+len(image)>ENTER_CODE: raise ValueError('VN 恢复区冲突')
    for address, code in vn_shade_blocks() + vn_transitions(advance):
        if entry+len(image)>address: raise ValueError('VN 遮罩区冲突')
        image = image.ljust(address-entry, bytes(1)) + code
    return image


def vn_shade_blocks():
    # 复用原作黑色色槽，不改共享色表。
    def op(name,*args):
        return b''.join(pushint(x) for x in args)+vm.syscall(name)
    if not 0 <= VN_SHADE_ALPHA <= 255: raise ValueError('遮罩透明度越界')
    show = function_def(0,0)
    show += op('PrimSetTile', VN_SHADE, 1, 0, 0, VN_VIEW_W, VN_VIEW_H)
    show += op('PrimSetAlpha', VN_SHADE, VN_SHADE_ALPHA)
    # 使遮罩排在原有 UI 之前，之后由调用者追加 VN 图元。
    for child in (VN_SHADE, 4, 3, 2, 551, 788, 1, 36):
        show += op('PrimGroupIn', child, 767)
    show += op('PrimSetDraw', VN_SHADE, 1) + ret()
    rebuild = function_def(0,0) + op('PrimGroupOut',VN_SHADE)
    rebuild += call_function(REBUILD) + call_function(SHADE_SHOW) + ret()
    hide = function_def(0,0) + op('PrimSetDraw',VN_SHADE,0)
    hide += op('PrimGroupOut',VN_SHADE) + op('PrimSetNull',VN_SHADE) + ret()
    return ((SHADE_SHOW,show),(SHADE_REBUILD,rebuild),(SHADE_HIDE,hide))


def vn_rebuild():
    # 原生重建会丢弃自定义子图元。只在 VN 活动期恢复，不推进、不改历史。
    c = vm.Labels(RESTORE)
    emit = c.code.extend
    n, g = vm.pushint, vm.pushglobal
    emit(function_def(0,0))
    emit(g(VN_FRONT)+pushnil()+vm.neq_vm())
    c.branch(vm.jz,'%plain')
    for prim in range(554,558):
        emit(n(prim)+vm.syscall('PrimGroupOut'))
    emit(call_function(SHADE_REBUILD))
    for prim in range(554,558):
        emit(n(prim)+n(767)+vm.syscall('PrimGroupIn'))
        emit(n(prim)+n(1)+vm.syscall('PrimSetDraw'))
        emit(n(prim)+n(0)+vm.syscall('PrimSetAlpha'))
    for slot,first in ((VN_TOP,554),(VN_BOTTOM,555)):
        emit(g(slot)+pushnil()+vm.neq_vm())
        c.branch(vm.jz,'%done')
        emit(n(first)+g(VN_FRONT)+vm.add_vm()+n(255)+vm.syscall('PrimSetAlpha'))
    c.mark('%done')
    emit(ret())
    c.mark('%plain')
    emit(call_function(REBUILD)+ret())
    return c.finish()


def vn_transitions(advance):
    n, g, call = vm.pushint, vm.pushglobal, vm.syscall
    def fade(address, start, target, duration):
        if not 0 <= duration <= 10000: raise ValueError('渐变时间需为 0 至 10000 毫秒')
        c = vm.Labels(address)
        emit = c.code.extend
        emit(function_def(0,0))
        if address == SHADE_ENTER:
            emit(call_function(SHADE_SHOW))
        else:
            # 恢复提示组原点，避免下一句普通对话继承 VN 坐标。
            emit(n(788)+n(0)+n(0)+call('PrimSetXY'))
        emit(n(VN_SHADE)+n(start)+call('PrimSetAlpha'))
        if duration and start != target:
            emit(n(VN_SHADE)+n(start)+n(target)+n(duration)+pushnil(2)+call('MotionAlpha'))
            c.mark('%frame')
            emit(call('ThreadNext'))
            emit(n(VN_SHADE)+call('MotionAlphaTest')+vm.push_ret()+vm.pushtrue()+vm.eq_vm())
            c.branch(vm.jz,'%finish')
            c.branch(vm.jump,'%frame')
            c.mark('%finish')
        emit(n(VN_SHADE)+n(target)+call('PrimSetAlpha'))
        if address == SHADE_LEAVE: emit(call_function(SHADE_HIDE))
        emit(ret())
        return c.finish()

    # 按名义文字栏右边界向内偏移，原图 X 为 1062。
    confirm = function_def(0,0)
    confirm += n(788)+n(VN_TEXT_X + VN_COLS*VN_EM - VN_PROMPT_INSET - 1062)
    confirm += g(VN_ROWS)+n(1)+vm.minus_vm()+n(VN_LINE_PITCH)+vm.times_vm()
    confirm += n(20+VN_PROMPT_Y-VN_PROMPT_ORIGIN_Y)+vm.add_vm()+call('PrimSetXY')
    confirm += pushnil()+vm.popglobal(VN_TEXT)+call_function(advance)+ret()
    return ((SHADE_ENTER,fade(SHADE_ENTER,0,VN_SHADE_ALPHA,VN_FADE_IN_MS)),
            (SHADE_LEAVE,fade(SHADE_LEAVE,VN_SHADE_ALPHA,0,VN_FADE_OUT_MS)),
            (VN_CONFIRM,confirm))


def vn_dia(args, str_code):
    if args in (['page'], ['end']):
        return pushnil()+pushint(-1 if args[0]=='page' else -2)+pushnil()+call_function(VN_ENTRY)
    text = ','.join(args)
    if not text.strip():
        raise ValueError('vn_dia 需要正文、page 或 end')
    lines, line, used = [], '', 0
    for ch in text:
        if ch == '~':
            lines.append(line)
            line, used = '', 0
            continue
        width = len(ch.encode(str_code))
        if used + width > 2*VN_COLS:
            lines.append(line)
            line, used = '', 0
        line += ch
        used += width
    lines.append(line)
    code = bytearray()
    for part, _ in vn_parts(lines, str_code):
        for i, row in enumerate(part):
            code.extend(pushstr(row or '　'))
            code.extend(pushint(len(part) if i==0 else 0))
            code.extend(vm.pushtrue() if i+1==len(part) else pushnil())
            code.extend(call_function(VN_ENTRY))
    return bytes(code)


def vn_parts(lines, encoding):
    part, total = [], 0
    for line in lines:
        size = len((line or chr(12288)).encode(encoding))
        if part and (len(part)>=VN_LINES or total+size>LOG_LIMIT):
            yield part, total
            part, total = [], 0
        total += size
        part.append(line)
    yield part, total


# 单段版历史构筑算法。由原构筑会话提供地址、标签、跳转及 VM 操作，绝不覆盖分章版内置函数。
class LegacyBuilders:
    def __init__(self, context):
        self.context = context
    def ssel(self):
        off_num = int(self.context.base_off) + self.context.length_now
        self.context.ssel_offset += off_num
        return_bytes = b''
        return_bytes += self.context.function_def(0, 0)
        return_bytes += self.context.pushint(2500)
        return_bytes += self.context.pushstr('graph/ssel_bg')
        return_bytes += self.context.syscall('GraphLoad')
        return_bytes += self.context.pushint(2501)
        return_bytes += self.context.pushstr('graph/ssel_route1')
        return_bytes += self.context.syscall('GraphLoad')
        return_bytes += self.context.pushint(2502)
        return_bytes += self.context.pushstr('graph/ssel_route1_hover')
        return_bytes += self.context.syscall('GraphLoad')
        return_bytes += self.context.pushint(2503)
        return_bytes += self.context.pushstr('graph/ssel_route2')
        return_bytes += self.context.syscall('GraphLoad')
        return_bytes += self.context.pushint(2504)
        return_bytes += self.context.pushstr('graph/ssel_route2_hover')
        return_bytes += self.context.syscall('GraphLoad')
        return_bytes += self.context.pushint(2505)
        return_bytes += self.context.pushstr('graph/ssel_route3')
        return_bytes += self.context.syscall('GraphLoad')
        return_bytes += self.context.pushint(2506)
        return_bytes += self.context.pushstr('graph/ssel_route3_hover')
        return_bytes += self.context.syscall('GraphLoad')
        return_bytes += self.context.pushint(2507)
        return_bytes += self.context.pushstr('graph/ssel_ps1')
        return_bytes += self.context.syscall('GraphLoad')
        return_bytes += self.context.pushint(2508)
        return_bytes += self.context.pushstr('graph/ssel_ps1_hover')
        return_bytes += self.context.syscall('GraphLoad')
        return_bytes += self.context.pushint(2507)
        return_bytes += self.context.pushint(2500)
        return_bytes += self.context.pushint(0)
        return_bytes += self.context.pushint(0)
        return_bytes += self.context.syscall('PrimSetSprt')
        return_bytes += self.context.pushint(2508)
        return_bytes += self.context.pushint(2501)
        return_bytes += self.context.pushint(75)
        return_bytes += self.context.pushint(260)
        return_bytes += self.context.syscall('PrimSetSprt')
        return_bytes += self.context.pushint(2509)
        return_bytes += self.context.pushint(2502)
        return_bytes += self.context.pushint(75)
        return_bytes += self.context.pushint(260)
        return_bytes += self.context.syscall('PrimSetSprt')
        return_bytes += self.context.pushint(2510)
        return_bytes += self.context.pushint(2503)
        return_bytes += self.context.pushint(468)
        return_bytes += self.context.pushint(260)
        return_bytes += self.context.syscall('PrimSetSprt')
        return_bytes += self.context.pushint(2511)
        return_bytes += self.context.pushint(2504)
        return_bytes += self.context.pushint(468)
        return_bytes += self.context.pushint(260)
        return_bytes += self.context.syscall('PrimSetSprt')
        return_bytes += self.context.pushint(2512)
        return_bytes += self.context.pushint(2505)
        return_bytes += self.context.pushint(861)
        return_bytes += self.context.pushint(260)
        return_bytes += self.context.syscall('PrimSetSprt')
        return_bytes += self.context.pushint(2513)
        return_bytes += self.context.pushint(2506)
        return_bytes += self.context.pushint(861)
        return_bytes += self.context.pushint(260)
        return_bytes += self.context.syscall('PrimSetSprt')
        return_bytes += self.context.pushint(2514)
        return_bytes += self.context.pushint(2507)
        return_bytes += self.context.pushint(75)
        return_bytes += self.context.pushint(40)
        return_bytes += self.context.syscall('PrimSetSprt')
        return_bytes += self.context.pushint(2515)
        return_bytes += self.context.pushint(2508)
        return_bytes += self.context.pushint(75)
        return_bytes += self.context.pushint(40)
        return_bytes += self.context.syscall('PrimSetSprt')
        return_bytes += self.context.pushint(2507)
        return_bytes += self.context.pushint(2500)
        return_bytes += self.context.syscall('PrimGroupIn')
        return_bytes += self.context.pushint(2508)
        return_bytes += self.context.pushint(2500)
        return_bytes += self.context.syscall('PrimGroupIn')
        return_bytes += self.context.pushint(2509)
        return_bytes += self.context.pushint(2500)
        return_bytes += self.context.syscall('PrimGroupIn')
        return_bytes += self.context.pushint(2510)
        return_bytes += self.context.pushint(2500)
        return_bytes += self.context.syscall('PrimGroupIn')
        return_bytes += self.context.pushint(2511)
        return_bytes += self.context.pushint(2500)
        return_bytes += self.context.syscall('PrimGroupIn')
        return_bytes += self.context.pushint(2512)
        return_bytes += self.context.pushint(2500)
        return_bytes += self.context.syscall('PrimGroupIn')
        return_bytes += self.context.pushint(2513)
        return_bytes += self.context.pushint(2500)
        return_bytes += self.context.syscall('PrimGroupIn')
        return_bytes += self.context.pushint(2514)
        return_bytes += self.context.pushint(2500)
        return_bytes += self.context.syscall('PrimGroupIn')
        return_bytes += self.context.pushint(2515)
        return_bytes += self.context.pushint(2500)
        return_bytes += self.context.syscall('PrimGroupIn')
        return_bytes += self.context.pushint(2500)
        return_bytes += self.context.pushint(21)
        return_bytes += self.context.syscall('PrimGroupIn')
        return_bytes += self.context.pushint(2508)
        return_bytes += self.context.pushint(1)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.pushint(2509)
        return_bytes += self.context.pushint(0)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.pushint(2510)
        return_bytes += self.context.pushint(1)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.pushint(2511)
        return_bytes += self.context.pushint(0)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.pushint(2512)
        return_bytes += self.context.pushint(1)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.pushint(2513)
        return_bytes += self.context.pushint(0)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.pushint(2514)
        return_bytes += self.context.pushint(1)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.pushint(2515)
        return_bytes += self.context.pushint(0)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.global_set(1807, 'nil')
        return_bytes += self.context.global_set(1808, 'nil')
        return_bytes += self.context.global_set(3000, 'nil')
        return_bytes += self.context.syscall('InputFlash')
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%ssel_ROUTE_LOOP', tar_num)
        return_bytes += self.context.global_set(3000, 'nil')
        return_bytes += self.context.pushint(2514)
        return_bytes += self.context.pushtrue()
        return_bytes += self.context.syscall('PrimHit')
        return_bytes += self.context.push_ret()
        return_bytes += self.context.pushtrue()
        return_bytes += self.context.eq_vm()
        return_bytes += self.context.jmpset(['jz', '%ssel_CHECK_R1'])
        return_bytes += self.context.global_set(3000, 0)
        return_bytes += self.context.jmpset(['jump', '%ssel_REFRESH'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%ssel_CHECK_R1', tar_num)
        return_bytes += self.context.pushint(2508)
        return_bytes += self.context.pushtrue()
        return_bytes += self.context.syscall('PrimHit')
        return_bytes += self.context.push_ret()
        return_bytes += self.context.pushtrue()
        return_bytes += self.context.eq_vm()
        return_bytes += self.context.jmpset(['jz', '%ssel_CHECK_R2'])
        return_bytes += self.context.global_set(3000, 1)
        return_bytes += self.context.jmpset(['jump', '%ssel_REFRESH'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%ssel_CHECK_R2', tar_num)
        return_bytes += self.context.global_set(3000, 'nil')
        return_bytes += self.context.pushint(2510)
        return_bytes += self.context.pushtrue()
        return_bytes += self.context.syscall('PrimHit')
        return_bytes += self.context.push_ret()
        return_bytes += self.context.pushtrue()
        return_bytes += self.context.eq_vm()
        return_bytes += self.context.jmpset(['jz', '%ssel_CHECK_R3'])
        return_bytes += self.context.global_set(3000, 2)
        return_bytes += self.context.jmpset(['jump', '%ssel_REFRESH'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%ssel_CHECK_R3', tar_num)
        return_bytes += self.context.global_set(3000, 'nil')
        return_bytes += self.context.pushint(2512)
        return_bytes += self.context.pushtrue()
        return_bytes += self.context.syscall('PrimHit')
        return_bytes += self.context.push_ret()
        return_bytes += self.context.pushtrue()
        return_bytes += self.context.eq_vm()
        return_bytes += self.context.jmpset(['jz', '%ssel_REFRESH'])
        return_bytes += self.context.global_set(3000, 3)
        return_bytes += self.context.jmpset(['jump', '%ssel_REFRESH'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%ssel_REFRESH', tar_num)
        return_bytes += self.context.pushint(2508)
        return_bytes += self.context.pushint(1)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.pushint(2509)
        return_bytes += self.context.pushint(0)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.pushint(2510)
        return_bytes += self.context.pushint(1)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.pushint(2511)
        return_bytes += self.context.pushint(0)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.pushint(2512)
        return_bytes += self.context.pushint(1)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.pushint(2513)
        return_bytes += self.context.pushint(0)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.pushint(2514)
        return_bytes += self.context.pushint(1)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.pushint(2515)
        return_bytes += self.context.pushint(0)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.global_eq(3000, 0, '%ssel_CHECK_SELECTED_1')
        return_bytes += self.context.pushint(2514)
        return_bytes += self.context.pushint(0)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.pushint(2515)
        return_bytes += self.context.pushint(1)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.jmpset(['jump', '%ssel_READ_INPUT'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%ssel_CHECK_SELECTED_1', tar_num)
        return_bytes += self.context.global_eq(3000, 1, '%ssel_CHECK_SELECTED_2')
        return_bytes += self.context.pushint(2508)
        return_bytes += self.context.pushint(0)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.pushint(2509)
        return_bytes += self.context.pushint(1)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.jmpset(['jump', '%ssel_READ_INPUT'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%ssel_CHECK_SELECTED_2', tar_num)
        return_bytes += self.context.global_eq(3000, 2, '%ssel_CHECK_SELECTED_3')
        return_bytes += self.context.pushint(2510)
        return_bytes += self.context.pushint(0)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.pushint(2511)
        return_bytes += self.context.pushint(1)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.jmpset(['jump', '%ssel_READ_INPUT'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%ssel_CHECK_SELECTED_3', tar_num)
        return_bytes += self.context.global_eq(3000, 3, '%ssel_READ_INPUT')
        return_bytes += self.context.pushint(2512)
        return_bytes += self.context.pushint(0)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.pushint(2513)
        return_bytes += self.context.pushint(1)
        return_bytes += self.context.syscall('PrimSetDraw')
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%ssel_READ_INPUT', tar_num)
        return_bytes += self.context.syscall('InputGetDown')
        return_bytes += self.context.push_ret()
        return_bytes += self.context.popglobal(3001)
        return_bytes += self.context.pushglobal(3001)
        return_bytes += self.context.bittest(3)
        return_bytes += self.context.jmpset(['jz', '%ssel_CHECK_CONFIRM'])
        return_bytes += self.context.jmpset(['jump', '%ssel_CANCEL'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%ssel_CHECK_CONFIRM', tar_num)
        return_bytes += self.context.pushglobal(3001)
        return_bytes += self.context.bittest(4)
        return_bytes += self.context.jmpset(['jz', '%ssel_WAIT_NEXT'])
        return_bytes += self.context.global_eq(3000, 0, '%ssel_CHECK_CONFIRM_1')
        return_bytes += self.context.jmpset(['jump', '%ssel_RETURN_NEWGAME'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%ssel_CHECK_CONFIRM_1', tar_num)
        return_bytes += self.context.global_eq(3000, 1, '%ssel_CHECK_CONFIRM_2')
        return_bytes += self.context.jmpset(['jump', '%ssel_RETURN_1'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%ssel_CHECK_CONFIRM_2', tar_num)
        return_bytes += self.context.global_eq(3000, 2, '%ssel_CHECK_CONFIRM_3')
        return_bytes += self.context.jmpset(['jump', '%ssel_RETURN_2'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%ssel_CHECK_CONFIRM_3', tar_num)
        return_bytes += self.context.global_eq(3000, 3, '%ssel_WAIT_NEXT')
        return_bytes += self.context.jmpset(['jump', '%ssel_RETURN_3'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%ssel_WAIT_NEXT', tar_num)
        return_bytes += self.context.syscall('ThreadNext')
        return_bytes += self.context.jmpset(['jump', '%ssel_ROUTE_LOOP'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%ssel_CANCEL', tar_num)
        return_bytes += self.context.global_set(1808, 65535)
        return_bytes += self.context.global_set(1807, 'true')
        return_bytes += self.context.jmpset(['jump', '%ssel_CLEANUP'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%ssel_RETURN_NEWGAME', tar_num)
        return_bytes += self.context.global_set(1808, 100)
        return_bytes += self.context.global_set(1807, 'true')
        return_bytes += self.context.jmpset(['jump', '%ssel_CLEANUP'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%ssel_RETURN_1', tar_num)
        return_bytes += self.context.global_set(1808, 101)
        return_bytes += self.context.global_set(1807, 'true')
        return_bytes += self.context.jmpset(['jump', '%ssel_CLEANUP'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%ssel_RETURN_2', tar_num)
        return_bytes += self.context.global_set(1808, 102)
        return_bytes += self.context.global_set(1807, 'true')
        return_bytes += self.context.jmpset(['jump', '%ssel_CLEANUP'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%ssel_RETURN_3', tar_num)
        return_bytes += self.context.global_set(1808, 103)
        return_bytes += self.context.global_set(1807, 'true')
        return_bytes += self.context.jmpset(['jump', '%ssel_CLEANUP'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%ssel_CLEANUP', tar_num)
        return_bytes += self.context.pushint(2515)
        return_bytes += self.context.syscall('PrimGroupOut')
        return_bytes += self.context.pushint(2514)
        return_bytes += self.context.syscall('PrimGroupOut')
        return_bytes += self.context.pushint(2513)
        return_bytes += self.context.syscall('PrimGroupOut')
        return_bytes += self.context.pushint(2512)
        return_bytes += self.context.syscall('PrimGroupOut')
        return_bytes += self.context.pushint(2511)
        return_bytes += self.context.syscall('PrimGroupOut')
        return_bytes += self.context.pushint(2510)
        return_bytes += self.context.syscall('PrimGroupOut')
        return_bytes += self.context.pushint(2509)
        return_bytes += self.context.syscall('PrimGroupOut')
        return_bytes += self.context.pushint(2508)
        return_bytes += self.context.syscall('PrimGroupOut')
        return_bytes += self.context.pushint(2507)
        return_bytes += self.context.syscall('PrimGroupOut')
        return_bytes += self.context.pushint(2500)
        return_bytes += self.context.syscall('PrimGroupOut')
        return_bytes += self.context.pushint(2513)
        return_bytes += self.context.syscall('PrimSetNull')
        return_bytes += self.context.pushint(2512)
        return_bytes += self.context.syscall('PrimSetNull')
        return_bytes += self.context.pushint(2511)
        return_bytes += self.context.syscall('PrimSetNull')
        return_bytes += self.context.pushint(2510)
        return_bytes += self.context.syscall('PrimSetNull')
        return_bytes += self.context.pushint(2509)
        return_bytes += self.context.syscall('PrimSetNull')
        return_bytes += self.context.pushint(2508)
        return_bytes += self.context.syscall('PrimSetNull')
        return_bytes += self.context.pushint(2507)
        return_bytes += self.context.syscall('PrimSetNull')
        return_bytes += self.context.pushint(2500)
        return_bytes += self.context.syscall('PrimSetNull')
        return_bytes += self.context.pushint(2500)
        return_bytes += self.context.pushnil()
        return_bytes += self.context.syscall('GraphLoad')
        return_bytes += self.context.pushint(2501)
        return_bytes += self.context.pushnil()
        return_bytes += self.context.syscall('GraphLoad')
        return_bytes += self.context.pushint(2502)
        return_bytes += self.context.pushnil()
        return_bytes += self.context.syscall('GraphLoad')
        return_bytes += self.context.pushint(2503)
        return_bytes += self.context.pushnil()
        return_bytes += self.context.syscall('GraphLoad')
        return_bytes += self.context.pushint(2504)
        return_bytes += self.context.pushnil()
        return_bytes += self.context.syscall('GraphLoad')
        return_bytes += self.context.pushint(2505)
        return_bytes += self.context.pushnil()
        return_bytes += self.context.syscall('GraphLoad')
        return_bytes += self.context.pushint(2506)
        return_bytes += self.context.pushnil()
        return_bytes += self.context.syscall('GraphLoad')
        return_bytes += self.context.pushint(2507)
        return_bytes += self.context.pushnil()
        return_bytes += self.context.syscall('GraphLoad')
        return_bytes += self.context.pushint(2508)
        return_bytes += self.context.pushnil()
        return_bytes += self.context.syscall('GraphLoad')
        return_bytes += self.context.pushglobal(1808)
        return_bytes += self.context.ret_v()
        return return_bytes

    def achieve_main(self):
        off_num = int(self.context.base_off) + self.context.length_now
        self.context.achieve_main_offset += off_num
        return_bytes = b''
        return_bytes += self.context.function_def(1, 0)
        return_bytes += self.context.pushint(480)
        return_bytes += self.context.syscall('PrimSetNull')
        return_bytes += self.context.pushint(480)
        return_bytes += self.context.push_stack_offset(-2)
        return_bytes += self.context.syscall('GraphLoad')
        return_bytes += self.context.pushint(480)
        return_bytes += self.context.pushint(480)
        return_bytes += self.context.pushnil(2)
        return_bytes += self.context.syscall('PrimSetSprt')
        return_bytes += self.context.pushint(480)
        return_bytes += self.context.pushint(640)
        return_bytes += self.context.pushint(400)
        return_bytes += self.context.syscall('PrimSetXY')
        return_bytes += self.context.pushint(480)
        return_bytes += self.context.pushint(6)
        return_bytes += self.context.syscall('PrimGroupIn')
        return_bytes += self.context.pushint(480)
        return_bytes += self.context.pushint(0)
        return_bytes += self.context.syscall('PrimSetAlpha')
        return_bytes += self.context.pushint(480)
        return_bytes += self.context.pushint(1)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.pushint(480)
        return_bytes += self.context.pushint(640)
        return_bytes += self.context.pushint(400)
        return_bytes += self.context.push_i16(0)
        return_bytes += self.context.push_i16(0)
        return_bytes += self.context.pushint(450)
        return_bytes += self.context.pushint(3)
        return_bytes += self.context.pushnil()
        return_bytes += self.context.syscall('MotionMove')
        return_bytes += self.context.pushint(480)
        return_bytes += self.context.pushint(0)
        return_bytes += self.context.pushint(255)
        return_bytes += self.context.pushint(450)
        return_bytes += self.context.pushnil(2)
        return_bytes += self.context.syscall('MotionAlpha')
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%achieve_WAIT_IN', tar_num)
        return_bytes += self.context.pushint(480)
        return_bytes += self.context.syscall('MotionAlphaTest')
        return_bytes += self.context.push_ret()
        return_bytes += self.context.pushtrue()
        return_bytes += self.context.eq_vm()
        return_bytes += self.context.jmpset(['jz', '%achieve_CHECK_MOVE'])
        return_bytes += self.context.syscall('ThreadNext')
        return_bytes += self.context.jmpset(['jump', '%achieve_WAIT_IN'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%achieve_CHECK_MOVE', tar_num)
        return_bytes += self.context.pushint(480)
        return_bytes += self.context.syscall('MotionMoveTest')
        return_bytes += self.context.push_ret()
        return_bytes += self.context.pushtrue()
        return_bytes += self.context.eq_vm()
        return_bytes += self.context.jmpset(['jz', '%achieve_STAY'])
        return_bytes += self.context.syscall('ThreadNext')
        return_bytes += self.context.jmpset(['jump', '%achieve_WAIT_IN'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%achieve_STAY', tar_num)
        return_bytes += self.context.syscall('InputGetState')
        return_bytes += self.context.push_ret()
        return_bytes += self.context.bittest(1)
        return_bytes += self.context.jmpset(['jz', '%achieve_Ctrltest'])
        return_bytes += self.context.pushint(1500)
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%achieve_Ctrltest', tar_num)
        return_bytes += self.context.pushint(480)
        return_bytes += self.context.pushint(255)
        return_bytes += self.context.pushint(0)
        return_bytes += self.context.pushint(400)
        return_bytes += self.context.pushnil(2)
        return_bytes += self.context.syscall('MotionAlpha')
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%achieve_WAIT_OUT', tar_num)
        return_bytes += self.context.pushint(480)
        return_bytes += self.context.syscall('MotionAlphaTest')
        return_bytes += self.context.push_ret()
        return_bytes += self.context.pushtrue()
        return_bytes += self.context.eq_vm()
        return_bytes += self.context.jmpset(['jz', '%achieve_CLEANUP'])
        return_bytes += self.context.syscall('ThreadNext')
        return_bytes += self.context.jmpset(['jump', '%achieve_WAIT_OUT'])
        tar_num = off_num + len(return_bytes)
        self.context.label_load('%achieve_CLEANUP', tar_num)
        return_bytes += self.context.pushint(480)
        return_bytes += self.context.pushint(0)
        return_bytes += self.context.syscall('PrimSetDraw')
        return_bytes += self.context.pushint(480)
        return_bytes += self.context.syscall('PrimGroupOut')
        return_bytes += self.context.pushint(480)
        return_bytes += self.context.syscall('PrimSetNull')
        return_bytes += self.context.pushint(480)
        return_bytes += self.context.pushnil()
        return_bytes += self.context.syscall('GraphLoad')
        return_bytes += self.context.ret()
        return return_bytes

    def achieve_load(self, graphname):
        off_num = int(self.context.base_off) + self.context.length_now
        self.context.achieve_list[achieve_num] = off_num
        return_bytes = self.context.function_def(0, 0)
        achieve_global = 2027 + achieve_num
        return_bytes += self.context.global_eq(achieve_global, 0, f'%achieve_{achieve_num}_end')
        return_bytes += self.context.pushstr('graph/')
        return_bytes += self.context.pushstr(graphname)
        return_bytes += self.context.add_vm()
        return_bytes += self.context.call_function(self.context.achieve_main_offset)
        return_bytes += self.context.global_set(achieve_global, 1)
        tar_num = off_num + len(return_bytes)
        self.context.label_load(f'%achieve_{achieve_num}_end', tar_num)
        return_bytes += self.context.ret()
        return_bytes += self.context.ret()
        achieve_num += 1
        return return_bytes

    def achieve_set(self, n):
        if n in self.context.achieve_list:
            return_bytes = self.context.call_function(self.context.achieve_list[n])
        else:
            return_bytes = b''
            print('成就数没这么大')
        return return_bytes


# 原生 0x38BF0 已检查菜单/日志并将本帧按下位写入局部 0。
# 同一帧内跳转，不建立新栈帧，不改写按键状态或模拟第二次输入。
ENTER_SITE, ENTER_CODE = 0x38F26, 0x133C8
WHEEL_ACTION = 0x3911E
ENTER_ORIGINAL = bytes.fromhex('031f00140c011f')


def enter_dispatch():
    c = vm.Labels(ENTER_CODE)
    emit = c.code.extend
    g = vm.pushglobal
    emit(g(VN_FRONT) + pushnil() + vm.neq_vm())
    emit(vm.push_stack_offset(0) + vm.bittest(7) + vm.and_vm())
    # 隐藏对话、交互按钮占用时仍由原流程处理。
    emit(g(126) + vm.pushtrue() + vm.neq_vm() + vm.and_vm())
    emit(g(122) + pushnil() + vm.neq_vm() + vm.and_vm())
    emit(g(125) + pushnil() + vm.eq_vm() + vm.and_vm())
    c.branch(vm.jz, '%original')
    emit(vm.jump(WHEEL_ACTION))
    c.mark('%original')
    emit(ENTER_ORIGINAL + vm.jump(ENTER_SITE + len(ENTER_ORIGINAL)))
    return c.finish()


def install_enter(data):
    # 校验局部槽、原有检查、后继指令和下滚分支，避免套用其他基底。
    expected = {0x38BF0: '010014', 0x38F1A: '031f00141600032200141601',
                0x38F2D: '0f7e00092320', 0x39112: '032400140c00260733910300',
                WHEEL_ACTION: '0915a2000f4c00092207339103000c00027d500300'}
    for start, signature in expected.items():
        code = bytes.fromhex(signature)
        if data[start:start+len(code)] != code:
            raise ValueError(f'VN 输入分派版本不匹配：{start:#x}')
    site = slice(ENTER_SITE, ENTER_SITE+len(ENTER_ORIGINAL))
    redirect = vm.jump(ENTER_CODE).ljust(len(ENTER_ORIGINAL), bytes(1))
    body = enter_dispatch()
    if data[site] not in (ENTER_ORIGINAL, redirect):
        raise ValueError('输入分派入口已占用')
    if ENTER_CODE+len(body)>VN_ENTRY+1024 or any(data[ENTER_CODE:VN_ENTRY+1024]):
        raise ValueError('VN 输入分派区域冲突')
    data[site] = redirect
    data[ENTER_CODE:ENTER_CODE+len(body)] = body


# 在普通文本收尾的 G[255] 检查之后、淡出 551 之前分流。
FADE_SITE, FADE_CODE, FADE_CLEANUP = 0x38917, 0x132E0, 0x389E9
FADE_TEST = bytes.fromhex('0fa9040922')


def install_vn_fade(data):
    # VN_FRONT 的两个有效值是 0 和 2，不能用数值零判断是否启用。
    c = vm.Labels(FADE_CODE)
    c.code.extend(vm.pushglobal(VN_FRONT) + pushnil() + vm.neq_vm())
    c.branch(vm.jz, '%native')
    c.code.extend(vm.jump(FADE_CLEANUP))
    c.mark('%native')
    # 非 VN 要把原作首个比较结果留在栈上，交还后续的 OR 判断。
    c.code.extend(FADE_TEST + vm.jump(FADE_SITE + len(FADE_TEST)))
    body = c.finish()
    if FADE_CODE+len(body)>RESTORE or any(data[FADE_CODE:RESTORE]):
        raise ValueError('VN 淡出分派区域冲突')
    clear = pushint(0) + vm.syscall('TextClear') + pushnil(2) + vm.syscall('HistorySet')
    if data[FADE_SITE:FADE_SITE+5]!=FADE_TEST or data[FADE_CLEANUP:FADE_CLEANUP+len(clear)]!=clear:
        raise ValueError('当前基底的正文收尾与配置不符')
    data[FADE_SITE:FADE_SITE+5] = vm.jump(FADE_CODE)
    data[FADE_CODE:FADE_CODE+len(body)] = body
