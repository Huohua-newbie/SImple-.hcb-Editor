from append import new_hcb_append as extensions
import argparse
import ast
import json
from pathlib import Path
import new_basic_vm as vm
from new_basic_vm import (pushint, pushstr, pushnil, pushtrue, popglobal, pushglobal,
    call_function, function_def, push_stack_offset, pop_stack_offset, push_ret,
    eq_vm, ret, add_vm, syscall, global_set, global_comp, global_table_comp,
    global_table_set, global_add, global_minus, global_table_add, global_table_minus)

ROOT = Path(__file__).resolve().parent
BASE_DIR = ROOT / 'base'
DEFAULT_PROFILE = BASE_DIR / 'Sakura_trial.json'

def _addr(value):
    if value is None:
        raise ValueError('当前配置缺少所需入口')
    return int(value, 0) if isinstance(value, str) else value

def _configure(profile, base=None):
    global base_off, bg_list, bg_list2, cha_list, cg_loaded, EFlist, str_code, functions, slots
    global ssel_offset, achieve_main_offset, achieve_first_offset, achievement_function_size
    global achievement_gallery_offset, achievement_count, achieve_list, fogged, bs_current
    profile = Path(profile).resolve()
    cfg = json.loads(profile.read_text(encoding='utf-8-sig'))
    if cfg.get('reference_only'):
        raise ValueError('正式版仅供对照：未验证剧情替换边界及扩展入口')
    path = Path(base) if base else profile.parent / cfg['base']
    data = path.read_bytes()
    base_off = _addr(cfg['base_off'])
    str_code = cfg['encoding']
    functions = {k:_addr(v) for k,v in cfg['functions'].items()}
    slots = cfg['globals']
    EFlist = {k:_addr(v) for k,v in cfg['effects'].items()}
    bg_list = {int(k):[v['name'],_addr(v['address'])] for k,v in cfg['backgrounds'].items()}
    bg_list2 = {int(k) for k,v in cfg['backgrounds'].items() if v['args']==11}
    cha_list = {k:[_addr(v['address']),k,v['aliases']] for k,v in cfg['characters'].items()}
    cg_loaded = {k.upper():_addr(v) for k,v in cfg['cg'].items()}
    ext = cfg['extensions']
    ssel_offset,achieve_main_offset,achieve_first_offset,achievement_gallery_offset = (
        _addr(ext[k]) for k in ('ssel','achieve_main','first','gallery'))
    achievement_count,achievement_function_size = ext['count'],ext['stride']
    achieve_list = {i+1:achieve_first_offset+i*achievement_function_size for i in range(achievement_count)}
    if not 4 <= base_off < int.from_bytes(data[:4],'little') < len(data) or data[base_off]!=1:
        raise ValueError('剧情入口与基底不符')
    for addr in [*functions.values(),*EFlist.values(),*(v[1] for v in bg_list.values()),
                 *(v[0] for v in cha_list.values()),*cg_loaded.values(),ssel_offset]:
        if not 4 <= addr < base_off or data[addr]!=1:
            raise ValueError(f'基底与配置不匹配：{addr:#x} 不是保留区函数入口')
    vm.configure(data,str_code)
    fogged,bs_current = 0,[]
    return path,data

def fog():
	global fogged
	return_bytes=b''
	function_offset=functions['fog']
	if fogged==0:
		return_bytes+=pushint(1)
		fogged=1
	else:
		return_bytes+=pushnil()
		fogged=0
	return_bytes+=call_function(function_offset)
	return(return_bytes)


def efset(inputlist):
	return_bytes=b''
	if str(inputlist[0]) in ('08','8'):
		function_offset=EFlist['08']
		inputrange=range(1,13)
	elif inputlist[0]=='yoru':
		function_offset=EFlist['yoru']
		inputrange=[1,10,11,12,100]
	if inputlist[-1]=='off':
		return_bytes+=pushint(0)
		return_bytes+=pushnil(4)
	else:
		return_bytes+=pushint(1)
		return_bytes+=pushnil(1)
		try:
			ef_num=int(inputlist[-1])
			if ef_num not in inputrange:
				ef_num=0
		except Exception as e:
			ef_num=0
		return_bytes+=pushint(ef_num)
		return_bytes+=pushnil(2)
	return_bytes+=call_function(function_offset)
	return (return_bytes)
	



def endback(num):
	#fin效果
	return_bytes=b''
	function_offset=functions['endback']
	return_bytes+=pushint(num)
	return_bytes+=call_function(function_offset)
	return (return_bytes)

def snow_effect(in_put):
	#粒子特效
	return_bytes=b''
	function_offset=functions['snow']
	stop_offset=functions['snow_stop']
	try:
		#正常显示
		num=int(in_put)
		return_bytes+=pushint(num)
		return_bytes+=pushnil()
		return_bytes+=call_function(function_offset)
	except Exception as e:
		#停止方法
		return_bytes+=pushnil()
		return_bytes+=call_function(stop_offset)
	return (return_bytes)

def _bs_int(value):
    # 只处理转换失败，整数越界仍交给 VM 报错。
    try:
        return int(value)
    except (ValueError, TypeError):
        return None


def _bs_call(key, slots):
    args = bytearray()
    for value in slots:
        number = _bs_int(value)
        args.extend(pushnil() if number is None else pushint(number))
    return bytes(args) + call_function(functions[key])


def bs_move(inputlist):
    if len(inputlist) not in (4, 5):
        raise ValueError('bs_move 需要 4 或 5 个参数')
    z = inputlist[3] if len(inputlist) == 5 else None
    return _bs_call('bs_move', [*inputlist[:3], z, None, inputlist[-1], None, None, None])


def bs_fade(inputlist):
    if len(inputlist) not in (1, 2):
        raise ValueError('bs_fade 需要 1 或 2 个参数')
    return _bs_call('bs_fade', [inputlist[0], inputlist[1] if len(inputlist) == 2 else None])


def bs_color(inputlist):
    if len(inputlist) != 4:
        raise ValueError('bs_color 需要 4 个参数')
    return _bs_call('bs_color', inputlist)


def bs_ani(inputlist):
    if len(inputlist) != 2:
        raise ValueError('bs_ani 需要 2 个参数')
    return _bs_call('bs_ani', [*inputlist, None, None, None])


def eyecatch(inputlist):
	#体验版里有6个槽位，但锁死了。有想法的自行修改即可
	return_bytes=b''
	function_offset=functions['eyecatch']
	ec_dic={1:[1000,0],2:[1000,1],3:[1001,0],4:[1001,1],5:[0,0],6:[0,1]}
	try:
		ec_num=int(inputlist[0])
		if ec_num in ec_dic:
			return_bytes+=pushint(ec_dic[ec_num][0])
			return_bytes+=pushnil()
			return_bytes+=pushint(ec_dic[ec_num][1])
			return_bytes+=pushnil(2)
			return_bytes+=call_function(function_offset)
		else:
			return_bytes+=pushnil(5)
			return_bytes+=call_function(function_offset)
	except Exception as e:
		return_bytes+=pushnil(5)
		return_bytes+=call_function(function_offset)
	return(return_bytes)

def shakeset(inputlist):
	#抖动，预期输入[shake,num,mode,width]
	return_bytes=b''
	function_offset=functions['shake']
	#第一入参，次数；第二入参模式，第三入参幅度。
	#一共7个入参
	for i in range(3):
		try:
			return_bytes+=pushint(int(inputlist[i]))
		except Exception as e:
			return_bytes+=pushnil()
	return_bytes+=pushnil(4)
	return_bytes+=call_function(function_offset)
	return (return_bytes)
def v3dset(inputlist):
	#镜头的运动。预计输入[v3d,x,y,z,time]
	return_bytes=b''
	function_offset=functions['v3d']
	function_fast_offset=functions['v3d_fast']
	#前三个入参都是pushint完成
	for i in range(3):
		try:
			return_bytes+=pushint(int(inputlist[i]))
		except Exception as e:
			return_bytes+=pushnil()
	#快速模式的变体
	if len(inputlist)==3:
		return_bytes+=pushnil()
		return_bytes+=call_function(function_fast_offset)
	else:
		try:
			return_bytes+=pushint(int(inputlist[-1]))
		except Exception as e:
			return_bytes+=pushnil()
		#后续8个入参，此处全部按0x08
		return_bytes+=pushnil(8)
		return_bytes+=call_function(function_offset)
	return (return_bytes)

def motionset(inputlist):
	#CG 移动与缩放（仅用于 CG）。预计输入[motion,x,y,z,time]
	return_bytes=b''
	function_offset=functions['motion']
	#前三个入参都是pushint完成
	for i in range(3):
		try:
			return_bytes+=pushint(int(inputlist[i]))
		except Exception as e:
			return_bytes+=pushnil()
	#第四入参，nil
	return_bytes+=pushnil()
	#第五入参，时间
	return_bytes+=pushint(int(inputlist[3]))
	#后续7个入参，此处全部按0x08
	return_bytes+=pushnil(7)
	return_bytes+=call_function(function_offset)
	return (return_bytes)

	
def waitset(inputlist):
    # poll 沿用计时器；precheck 只在进入前读输入；fixed 绕过脚本层输入判断。
    if len(inputlist) not in (1, 2):
        raise ValueError('wait 需要时间和可选模式 poll/precheck/fixed')
    mode = inputlist[1].strip().lower() if len(inputlist) == 2 else 'poll'
    duration = pushint(int(inputlist[0]))
    if mode == 'poll':
        return duration + pushnil() + call_function(functions['wait'])
    if mode in ('precheck', 'skip', 'fixed'):
        flag = pushint(1) if mode == 'fixed' else pushnil()
        return duration + flag + call_function(functions['wait_skip'])
    raise ValueError(f'未知等待方式：{mode}')


def _stage_call(cmd, args):
    # 原作固定参数个数，省略尾项补 nil；不吞掉错误的编号或占位符。
    minimum, width = _STAGE_ARITY[cmd]
    if not minimum <= len(args) <= width:
        raise ValueError(f'{cmd} 参数数量应在 {minimum} 到 {width} 之间')
    required = [pushint(int(x)) for x in args[:minimum]]
    optional = [_transition_value(x) for x in args[minimum:]]
    slots = required + optional + [pushnil()] * (width - len(args))
    return bytes().join(slots) + call_function(functions[cmd])


_STAGE_ARITY = {
    'bs_commit': (0, 4), 'bs_effect': (2, 4),
    'bs_effect_stop': (0, 1), 'crimson': (0, 0),
}


def _transition_value(value):
    if isinstance(value, str) and value.strip().lower() == 'nil':
        return pushnil()
    return pushint(int(value))


def fadeset(args):
    # 只补齐尾部空位，时长、色板、等待等默认行为由原作决定。
    mode = args[0].strip().lower() if args else None
    arity = {'in': 3, 'out': 7}.get(mode)
    if arity is None:
        raise ValueError('fade 需要 in 或 out')
    values = args[1:]
    if len(values) > arity:
        raise ValueError(f'fade {mode} 最多接受 {arity} 个参数')
    payload = bytes().join(_transition_value(x) for x in values)
    if len(values) < arity:
        payload += pushnil(arity - len(values))
    return payload + call_function(functions['fade_' + mode])


def effectset(inputlist):
    kind = int(inputlist[0]) if len(inputlist) > 1 else 0
    duration = inputlist[-1] if inputlist else 1000
    return (pushint(kind) + _transition_value(duration) + pushnil(7)
            + call_function(functions['effect']))


import unicodedata

# 初始化供单个业务函数直接调用；完整构建会重新加载配置。
_configure(DEFAULT_PROFILE)


def _name_display_width(text):
	"""按原作姓名栏规则计算显示宽度：全角2列，半角1列。"""
	width=0
	for char in text:
		if unicodedata.combining(char):
			continue
		width+=2 if unicodedata.east_asian_width(char) in ('W','F','A') else 1
	return width


def center_chara_name(text,target_fullwidth=6):
	"""
	将姓名居中补齐到 target_fullwidth 个全角字符的宽度。

	输入两端已有的半角/全角空格只视为旧式手工排版，会先清除；
	姓名本体达到或超过目标宽度时不添加、不截断。
	"""
	name=str(text).strip(' \u3000')
	target_width=int(target_fullwidth)*2
	name_width=_name_display_width(name)
	if name_width>=target_width:
		return name
	padding=target_width-name_width
	left=padding//2
	right=padding-left
	return ' '*left+name+' '*right


# LOG 的 5 个物理槽各占一个图像号，不能共享同一张可变纹理。
AVA_FIRST_GRAPH = 2563
AVA_LOOKUP, AVA_CLOSE = 0x76985, 0x75B2D


def chaload_avaset(args):
    if len(args) != 2:
        raise ValueError('用法：[chaload_avaset,基础名,图片资源名]')
    name, path = (x.strip() for x in args)
    path = path.replace(chr(92), '/')
    if path.lower().startswith('graph/'):
        path = path[6:]
    if not name or ':' in path or any(x in ('', '.', '..') for x in path.split('/')):
        raise ValueError('头像需要非空基础名和 graph 目录下的相对资源名')
    path = 'graph/' + path
    pushstr(path)  # 在生成任何调用前检查编码和单常量长度。
    if name in avatar_files and avatar_files[name] != path:
        raise ValueError(f'角色 {name} 重复绑定不同头像')
    avatar_files[name] = path
    return b''


def _avatar_keys():
    unknown = avatar_files.keys() - avatar_names.keys()
    if unknown:
        raise ValueError('头像只能绑定本剧本 chaload 新增的角色：' + ', '.join(sorted(unknown)))
    keys, owners = {}, {}
    for name, labels in avatar_names.items():
        for label in labels:
            if not label or label == '？？？':
                continue
            key = center_chara_name(label)
            if key in owners and avatar_files.get(owners[key]) != avatar_files.get(name):
                raise ValueError(f'LOG 显示名 {label} 在 {owners[key]} 和 {name} 之间有头像冲突')
            owners[key] = name
            if name in avatar_files:
                keys[key] = avatar_files[name]
    if not keys:
        raise ValueError('没有可用于 LOG 的非匿名角色名')
    return keys


def _link_avatars(data):
    if not avatar_files:
        return data, None
    keys = _avatar_keys()
    if (data[AVA_LOOKUP:AVA_LOOKUP+10] != call_function(0x2FE3F)+bytes.fromhex('1416071003') or
            data[AVA_CLOSE:AVA_CLOSE+5] != call_function(0x75891) or
            data[0x76737:0x7673A] != bytes([1,5,0]) or data[0x2FE3F:0x2FE42] != bytes([1,3,6])):
        raise ValueError('LOG 入口与体验版配置不符，拒绝改写')
    # 在最后一章 ret 之后链接，原有章节和各条分支不移动。
    start = base_off + len(ctx.code)
    c = vm.Labels(start)
    emit = c.code.extend
    emit(function_def(3, 1))
    prim, name, voice = (push_stack_offset(i) for i in (-4,-3,-2))
    index = prim + pushint(2551) + vm.minus_vm()
    graph = index + pushint(AVA_FIRST_GRAPH) + vm.add_vm()
    for i,(key,path) in enumerate(keys.items()):
        next_key = f'%key{i}'
        emit(name + pushstr(key) + eq_vm())
        c.branch(vm.jz, next_key)
        emit(pushstr(path) + vm.pop_stack_offset(0))
        c.branch(vm.jump, '%custom')
        c.mark(next_key)
    # 默认头像仍由原作函数决定，保留返回寄存器到表达式栈的转换。
    emit(prim + name + voice + call_function(0x2FE3F) + vm.push_ret() + vm.ret_v())
    c.mark('%custom')
    emit(graph + push_stack_offset(0) + vm.syscall('GraphLoad'))
    emit(prim + graph + index + pushint(26) + vm.add_vm() + pushint(60) + pushint(15) + call_function(0x76737))
    emit(prim + pushint(0) + pushint(0) + vm.syscall('PrimSetUV'))
    emit(pushint(0) + vm.ret_v())  # 基础 UV-X=0；原生高亮加 140。
    close = start + len(c.code)
    emit(function_def(0,0) + call_function(0x75891))
    for i in range(5):
        emit(pushint(AVA_FIRST_GRAPH+i) + pushnil() + vm.syscall('GraphLoad'))
    emit(ret())
    ctx.code.extend(c.finish())
    patched = bytearray(data)
    patched[AVA_LOOKUP:AVA_LOOKUP+5] = call_function(start)
    patched[AVA_CLOSE:AVA_CLOSE+5] = call_function(close)
    return bytes(patched), dict(entry=hex(start), close=hex(close), files=dict(avatar_files), keys=keys)


def chaload(inputlist):
    name=inputlist[0].strip()
    if name in cha_list: return b''
    num=len(cha_list)
    start=base_off+length_now
    aliases={}
    end=f'%speaker:{num}:end'
    def show(label):
        return (pushstr(center_chara_name(label))+pushnil()+call_function(functions['speaker_name'])
                +pushglobal(slots['speaker'])+pushtrue()+call_function(functions['speaker_apply']))
    code=bytearray(function_def(3,0)+global_set(slots['speaker'],num)+pushglobal(slots['speaker'])+call_function(functions['speaker_init']))
    for i,item in enumerate(['-1:？？？']+inputlist[1:]):
        selector,label=item.split(':',1)
        label=label.strip()
        if i: aliases[label]=int(selector)
        next_label=f'%speaker:{num}:{i}'
        code+=push_stack_offset(-3)+pushint(selector)+eq_vm()
        code+=_branch('jz',next_label,len(code))
        code+=show(label)
        code+=_branch('jump',end,len(code))
        _mark(next_label,len(code))
    code+=show(name)
    _mark(end,len(code))
    code+=global_set(slots['speak_flag'],1)+push_stack_offset(-4)+popglobal(slots['voice'])
    code+=push_stack_offset(-2)+popglobal(slots['voice_extra'])+pushint(51)
    code+=call_function(functions['speaker_volume'])+push_ret()+popglobal(slots['volume'])+ret()+ret()
    avatar_names[name] = [name] + [label for label,num in aliases.items() if num != -1]
    cha_list[name]=[start,aliases]
    return bytes(code)


def _branch(kind,name,offset):
    return ctx.reference(vm.jz if kind=='jz' else vm.jump,name,offset)


def _mark(name,offset):
    ctx.mark(name,offset)


def selset(inputlist):
	#预期输入[sel,start/op/end,seldia,seltar|op]
	#基本选项架构
	global select_num
	global op_num
	global sel_target
	return_bytes=b''
	sel_start=functions['sel_start']
	sel_option=functions['sel_option']
	sel_end=functions['sel_end']
	if inputlist[0]=='start':
		try:
			str_bytes=inputlist[1].encode(str_code)
		except Exception as e:
			raise(f'在“{inputlist[1]}”中含有{str_code}不支持的字符')
		#标记好选项位置

		select_num+=1
		select_label='%select'+str(select_num)
		_mark(select_label,len(return_bytes))
		#写入正式内容
		#共4入参，第一入参为字符串，后续均为08即可
		return_bytes+=pushstr(inputlist[1])

		return_bytes+=pushnil(3)
		return_bytes+=call_function(sel_start)
	elif inputlist[0]=='op':
		try:
			str_bytes=inputlist[1].encode(str_code)
		except Exception as e:
			raise(f'在“{inputlist[1]}”中含有{str_code}不支持的字符')
		op_num+=1
		#3入参，第一入参字符串，后续0x08
		return_bytes+=pushstr(inputlist[1])

		return_bytes+=pushnil(2)
		return_bytes+=call_function(sel_option)
		#导入选项目标到列表
		sel_target.append(vm.story_label(inputlist[-1].strip()))
	elif inputlist[0]=='end':

		#l_selend=0
		
		return_bytes+=call_function(sel_end)

		#选项后续判断
		for i in range(1,op_num+1):
			#记录当前偏移注册
			now_tar=f'%select{str(select_num)}-{str(i)}'
			_mark(now_tar,len(return_bytes))
			#判断G[103]
			return_bytes+=pushglobal(slots['selection'])
			return_bytes+=pushint(i)
			return_bytes+=eq_vm()
			next_tar=f'%select{str(select_num)}-{str(i+1)}' if i<op_num else f'%select{str(select_num)}'
			return_bytes+=_branch('jz',next_tar,len(return_bytes))

			#若选择了第i项则如何，暂时写法是跳转到目标
			jump_seltarget_bytes=_branch('jump',sel_target[i-1],len(return_bytes))
			return_bytes+=jump_seltarget_bytes

		#清空选项相关记录
		op_num=0
		sel_target=[]
	return (return_bytes)


bs_current=[]
def bsfade():
	global bs_current
	return_bytes=b''
	inputlist=bs_current 
	#function_offset=functions['bs']
	#4b766?
	if inputlist!=[]:
		print(inputlist)
		
		return_bytes+=pushnil(2)
		return_bytes+=call_function(functions['bs_clear'])

		bs_current=[]
		print(bs_current)
		return(return_bytes)
	else:
		print('当前无立绘，无法消除')
		return (b'')

def bsset(inputlist):
    global bs_current
    # 前四项为角色、姿势、服装、表情。
    if len(inputlist) == 4:
        slots = inputlist[:4] + [None] * 10
    elif len(inputlist)  and _bs_int(inputlist[4]) == -10:
        slots = inputlist[:5] + [None] * 9
    elif len(inputlist) == 10:
        location = inputlist[5].strip() if isinstance(inputlist[5], str) else inputlist[5]
        location = {'l': 2, 'm': 1, 'r': 0}.get(location, location)
        # 第 7、11、13、14 槽固定为空；Z、X、Y 和层次独立可空。
        slots = [*inputlist[:5], location, None, *inputlist[6:9], None, inputlist[9], None, None]
    elif len(inputlist) == 11:
        # 旧长式末尾追加模式，VM 第 7 槽位于站位与 Z 之间。
        location = inputlist[5].strip() if isinstance(inputlist[5], str) else inputlist[5]
        location = {'l': 2, 'm': 1, 'r': 0}.get(location, location)
        slots = [*inputlist[:5], location, inputlist[10], *inputlist[6:9], None, inputlist[9], None, None]
    else:
        raise ValueError('bs 需要 4 项、带 -10 的短式或 10 项长式')
    result = _bs_call('bs', slots)
    bs_current = inputlist[:4]
    return result


def chaset(inputlist):
	return_bytes=b''
	#预期输入格式['角色名/实际用名','语音编号']
	#首先第一入参设置语音调用
	if len(inputlist)==2:
		return_bytes+=pushint(int(inputlist[1]))
	else:
		return_bytes+=pushnil()
	#然后是第二入参，使用名义判断
	cha_realname=inputlist[0].split('/')[0]
	if cha_realname in cha_list:
		function_offset=int(cha_list[cha_realname][0])
		#使用其他名义
		if '/' in inputlist[0]:
			#
			cha_showname=inputlist[0].split('/')[-1].strip()
			if cha_showname in cha_list[cha_realname][-1]:
				nameshowint=cha_list[cha_realname][-1][cha_showname]
				return_bytes+=pushint(nameshowint)
			
			elif cha_showname == '？？？':
				return_bytes+=pushint(-1)
			#使用了未预设名义，当作使用本名处理
			else:
				return_bytes+=pushnil()
		#本名，第二入参为nil
		else :
			return_bytes+=pushnil()
	else:
		print('无预设人名，请手修hcb')
		return(b'')
	#后续入参，大雅3个，普通角色1个。
	if cha_realname=='大雅':
		return_bytes+=pushnil(3)
	else:
		return_bytes+=pushnil()
	#调用最终function
	return_bytes+=call_function(function_offset)
	return (return_bytes)

def bgload(inputlist):
	global bg_list
	#预期输入[bgload,bgnum,filename,可选bgname]
	return_bytes=b''
	bg_num=int(inputlist[0])
	filename=inputlist[1]
	bg_name=inputlist[-1] if len(inputlist)>2 else f'编号{bg_num}新加入背景'
	#注册编号
	if int(inputlist[0]) in bg_list:
		print(f'背景编号{inputlist[0]}被占用')
		return b''
	else:
		function_hex=int(int(base_off)+length_now)
		inputlist=[]
		inputlist.append(bg_name)
		inputlist.append(function_hex)
		bg_list[bg_num]=inputlist
	#函数初始化并为第四入参设定部分做准备

	return_bytes+=function_def(10,0)

	#初始化之后，首先设置全局变量1255为0，pushnil2的情况下callfunction一次
	return_bytes+=pushint(0)
	return_bytes+=popglobal(slots['bg_mode'])
	return_bytes+=pushnil(2)
	return_bytes+=call_function(functions['bs_clear'])

	#第四入参，为空预设为800
	return_bytes+=push_stack_offset(-8)
	return_bytes+=pushnil()
	return_bytes+=eq_vm()
	tem_tar=f'%bg{bg_num}_loading'
	return_bytes+=_branch('jz',tem_tar,len(return_bytes))
	return_bytes+=pushint(800)
	return_bytes+=pop_stack_offset(-8)

	_mark(tem_tar,len(return_bytes))
	#之后是第六第九入参等的判断，后续不需要所以我们跳过
	#以及第八入参为-1的判断，由于我们这里搞成单图背景输入，所以也不管
	#写入文件名，将其赋值到G[63]
	return_bytes+=pushstr(filename)
	return_bytes+=popglobal(slots['bg_name'])
	#背景图及模糊版本的写入
	return_bytes+=pushglobal(slots['bg_name'])
	return_bytes+=pushnil()
	return_bytes+=pushint(50)
	for stack_offset in (-11,-10,-9,-8,-7):
		return_bytes+=push_stack_offset(stack_offset)
	return_bytes+=call_function(functions['bg_load'])
	
	return_bytes+=pushglobal(slots['bg_name'])
	return_bytes+=pushstr('b')
	return_bytes+=add_vm()
	return_bytes+=popglobal(slots['bg_name'])
	return_bytes+=pushglobal(slots['bg_name'])
	return_bytes+=pushnil()
	return_bytes+=pushint(50)
	for stack_offset in (-11,-10,-9,-8,-7):
		return_bytes+=push_stack_offset(stack_offset)
	return_bytes+=call_function(functions['bg_blur'])
	return_bytes+=ret()
	return_bytes+=ret()
	#print(bg_list)
	return(return_bytes)
	

def bgset(inputlist):
	return_bytes=b''
	return_bytes+=pushnil(6)
	#10入参
	function_offset=bg_list[int(inputlist[0])][1] 
	if len(inputlist)>1:
		bg_num=int(inputlist[1])
		#暂时用第七个入参基本具体细分
		return_bytes+=pushint(bg_num)
		return_bytes+=pushnil(3)
	else:
		#第八个入参为-1
		return_bytes+=pushnil()
		return_bytes+=pushint(-1)
		return_bytes+=pushnil(2)
	if int(inputlist[0]) in bg_list2:
		#11入参
		return_bytes+=pushnil()
	return_bytes+=call_function(function_offset)

	#return_bytes+=effectset([0,1000])
	return(return_bytes)

def cgload(cgname):
	return_bytes=b''
	realcgname=cgname.upper()
	if realcgname in cg_loaded:
		print(f'{cgname} is loaded.')
	else:
		#函数初始化
		return_bytes+=function_def(6,0)
		return_bytes+=call_function(functions['cg_init'])
		return_bytes+=pushstr(cgname)
		return_bytes+=push_stack_offset(-7)
		return_bytes+=pushint(1)
		return_bytes+=pushnil()
		for stack_offset in (-6,-5,-4,-3):
			return_bytes+=push_stack_offset(stack_offset)
		return_bytes+=pushnil(2)
		return_bytes+=call_function(functions['cg_load'])
		return_bytes+=pushnil(2)
		return_bytes+=push_stack_offset(-2)
		return_bytes+=call_function(functions['cg_finish'])
		return_bytes+=ret()
		
	return (return_bytes)

		
def cgset(inputlist):
    # 原作六槽：第一个值独立传入，不能根据后面的坐标推断；nil 不等于 0。
    if not inputlist or not inputlist[0].strip():
        raise ValueError('cg 缺少资源名')
    key = inputlist[0].strip().upper()
    if key not in cg_loaded:
        raise ValueError(f'CG 未注册：{key}，请先使用 cgload 或配置内置入口')
    args = [str(x).strip() for x in inputlist[1:]]
    if not args:
        args = ['nil'] * 5 + ['1000']  # 兼容原短式
    elif len(args) == 1:
        args = ['nil'] * 5 + args
    elif len(args) == 4:
        args = ['0', *args[:3], 'nil', args[3]]
    elif len(args) != 6:
        raise ValueError(f'cg {key}：资源名后应有 0、1、4 或 6 个参数')
    code = bytearray()
    for i, value in enumerate(args, 1):
        if value.lower() == 'nil':
            code.extend(pushnil())
        else:
            try:
                code.extend(pushint(int(value)))
            except (ValueError, OverflowError) as exc:
                raise ValueError(f'cg {key} 第 {i} 参须为 32 位整数或 nil：{value!r}') from exc
    return bytes(code) + call_function(cg_loaded[key])


def diaset(inputlist):
	function_offset=functions['dia']
	return_bytes=b''
	return_bytes+=pushstr(str(inputlist[0]))
	#第二入参，字号
	try:
		input_2=pushint(int(inputlist[1]))
	except Exception as e:
		input_2=pushnil()
	return_bytes+=input_2
	#第三入参，逐字显示速度，这里我们先不改了
	input_3=pushnil()
	return_bytes+=input_3
	#第四入参，为1时不加括号
	
	input_4=pushint(1) if len(inputlist)>2 else pushnil()
	return_bytes+=input_4
	#第五入参，疑似记录undo进度？这里不管
	return_bytes+=pushnil()
	return_bytes+=call_function(function_offset)
	return (return_bytes)

def msgset(inputtype):
	if inputtype == 'hide':
		return pushnil(4) + call_function(functions['msg_hide'])
	return_bytes=b''
	function_offset=functions['msg']
	function_box=functions['msg_box']
	if inputtype=='middle':
		return_bytes+=pushint(1)
		return_bytes+=pushint(-1)
		return_bytes+=call_function(function_offset)
	elif inputtype=='normal':
		return_bytes+=pushint(0)
		return_bytes+=pushnil()
		return_bytes+=call_function(function_offset)


		#0003b797，强制恢复对话栏的显示

	elif inputtype=='boxin':
		#000864F4，恢复对话框且无滤镜的入参(0,nil)
		return_bytes+=pushint(0)
		return_bytes+=pushnil()
		return_bytes+=call_function(function_box)
	elif inputtype=='boxout':
		#000864F4，此处是隐藏对话框且无滤镜的入参(1,-2)
		return_bytes+=pushint(1)
		return_bytes+=pushint(-2)
		return_bytes+=call_function(function_box)
	elif inputtype=='effect_box':
		#functions['msg_box']的原本用法，有滤镜且显示对话框
		return_bytes+=pushint(1)
		return_bytes+=pushint(-1)
		return_bytes+=call_function(function_box)
	elif inputtype=='effect_boxout':
		#有滤镜无对话框
		return_bytes+=pushint(0)
		return_bytes+=pushint(-1)
		return_bytes+=call_function(function_box)
	else:
		print('未定义对话栏位置或特殊操作')
		#return None
		return_bytes=b''
	return (return_bytes)
	
def bgmset(inputint):
	return_bytes=b''
	function_offset=functions['bgm']
	try:
		bgmnum=int(inputint)
	except Exception as e:
		raise(f'不合规的入参，预期输入1-255之间的整数')
	return_bytes+=pushint(bgmnum)
	
	return_bytes+=pushnil(4)
	return_bytes+=call_function(function_offset)
	
	return(return_bytes)

def bgmstop(inputint):
	return_bytes=b''
	function_offset=functions['bgmstop']
	try:
		time_set=int(inputint)
		return_bytes+=pushint(time_set)
	except Exception as e:
		return_bytes+=pushnil()
	return_bytes+=call_function(function_offset)
	return (return_bytes)


def build_ender_bytes():
	return_bytes=b''
	return_bytes+=msgset('normal')
	return_bytes+=bgmstop(1000)
	return_bytes+=call_function(functions['black'])
	return_bytes+=effectset([0,1000])
	return_bytes+=pushint(1500)
	return_bytes+=pushnil(6)
	return_bytes+=call_function(functions['fade_out'])
	return_bytes+=call_function(functions['ambient_reset'])
	return_bytes+=call_function(functions['black'])
	return_bytes+=pushint(1)
	return_bytes+=pushnil(2)
	return_bytes+=call_function(functions['fade_in'])
	return_bytes+=ret()
	return return_bytes


def seset(inputlist):
	#预期输入[音效编号,(loop/end)或空,time]
	return_bytes=b''
	function_offset=functions['se']
	#第一入参，音效编号
	senum=int(inputlist[0])
	return_bytes+=pushint(senum)
	
	if len(inputlist)>1:
		#第三入参的判定，播放还是停止
		if inputlist[1]=='loop':
			#第四入参音量
			volumn=pushint(inputlist[-2]) if len(inputlist)==4 else pushnil()
			return_bytes+=pushint(1)
			return_bytes+=pushnil()
			return_bytes+=volumn
			return_bytes+=pushnil() if len(inputlist)==2 else pushint(inputlist[-1])
			
		elif inputlist[1]=='end':
			return_bytes+=pushint(inputlist[-1])
			return_bytes+=pushint(0)
			return_bytes+=pushnil(2)
		else :
			print('与预期输入不符，请检查')
			return (b'')
	else:
		return_bytes+=pushnil(4)
	return_bytes+=call_function(function_offset)
	return (return_bytes)

def soundset(args):
    """声音控制只发出一个原生调用。编号停止复用旧 se,end，BGM 复用旧入口。"""
    if not args:
        raise ValueError('sound 缺少子命令')
    op = args[0].strip().lower()
    values = [x.strip() for x in args[1:]]
    limits = {'stop': 1, 'ban': 1, 'allow': 0, 'voicestop': 1,
              'bgmstop': 1, 'se_envstop': 2, 'sestop': 2}
    if op not in limits or len(values) > limits[op]:
        raise ValueError(f'sound 子命令或参数数量错误：{args}')

    def number(text, maximum=2147483647):
        if not text.isdecimal() or not 0 <= int(text) <= maximum:
            raise ValueError(f'sound {op} 参数应为 0 至 {maximum} 的整数：{text!r}')
        return int(text)

    if op == 'allow':
        return call_function(functions['ambient_reset'])
    if op == 'sestop' and values:
        ident = number(values[0])
        duration = number(values[1]) if len(values) == 2 else 0
        return seset([ident, 'end', duration])
    if op == 'se_envstop' and values:
        channel = number(values[0], 3)
        duration = number(values[1]) if len(values) == 2 else 2000
        return (pushnil() + pushint(channel) + pushint(duration) + pushint(0)
                + pushnil() + call_function(functions['ambient_channel']))
    duration = number(values[0]) if values else None
    if op == 'bgmstop':
        return bgmstop(duration)
    time_arg = pushnil() if duration is None else pushint(duration)
    if op == 'voicestop':
        return pushnil() + time_arg + call_function(functions['voice_control'])
    target = {'stop': 'ambient_stop', 'se_envstop': 'ambient_stop',
              'ban': 'ambient_ban', 'sestop': 'se_stop_all'}[op]
    return time_arg + call_function(functions[target])


def _test_expr(expr):
    # 兼容旧 [test,pushint(1)] 和 [test,call_function(...)]，不执行任意 Python。
    def encode(node):
        if isinstance(node,ast.BinOp) and isinstance(node.op,ast.Add):
            return encode(node.left)+encode(node.right)
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and not node.keywords:
            name=node.func.id
            if not name.startswith('_') and name not in ('configure','Labels','compile_lines','emit_line'):
                fn=getattr(vm,name,None)
                if callable(fn) and getattr(fn,'__module__',None)==vm.__name__:
                    result=fn(*(ast.literal_eval(x) for x in node.args))
                    if isinstance(result,bytes): return result
        raise ValueError('test 只接受 VM 函数、字面量参数及字节拼接')
    return encode(ast.parse(expr.strip(),mode='eval').body)


def _command(cmd,args):
    # 声音别名复用原入口；全停别名不接受编号，避免误进单路分支。
    if cmd == 'sound' and args:
        op = args[0].strip().lower()
        if op == 'se_stop_all':
            if len(args) != 1:
                raise ValueError('se_stop_all 不带参数，指定编号请用 sestop')
            args = ['sestop']
        elif op == 'voice_stop':
            args = ['voicestop', *args[1:]]
    if cmd in _STAGE_ARITY: return _stage_call(cmd, args)
    if cmd=='chaload_avaset': return chaload_avaset(args)
    if cmd == 'ssel':
        if args: raise ValueError('ssel 不接受参数')
        return call_function(ssel_offset)
    if cmd in extensions.PACKAGES or cmd=='append': return app.emit(cmd,args)
    handlers={'sound':soundset,'cg':cgset,'dia':diaset,'bg':bgset,'se':seset,'cha':chaset,'bs':bsset,
        'bs_ani':bs_ani,'bs_color':bs_color,'bs_fade':bs_fade,'bs_move':bs_move,
        'sel':selset,'effect':effectset,'wait':waitset,'motion':motionset,'v3d':v3dset,
        'ef':efset,'shake':shakeset,'eyecatch':eyecatch,'chaload':chaload,'bgload':bgload}
    if cmd in handlers: return handlers[cmd](args)
    if cmd=='cgload':
        if len(args) != 1 or not args[0].strip():
            raise ValueError('cgload 需要一个非空资源名')
        asset = args[0].strip()
        body=cgload(asset)
        if body: cg_loaded[asset.upper()]=base_off+length_now
        return body
    if cmd=='fade': return fadeset(args)
    if cmd=='bgm': return bgmset(args[-1])
    if cmd=='bgmstop': return bgmstop(args[0] if args else None)
    if cmd=='msg': return msgset(args[-1])
    if cmd=='bsfade': return bsfade()
    if cmd=='fog': return fog()
    if cmd=='snow': return snow_effect(args[-1])
    if cmd=='endback': return endback(args[0])
    if cmd in ('white','black','movie'): return call_function(functions[cmd])
    if cmd=='start': return function_def(0,0)
    if cmd=='end': return build_ender_bytes()
    if cmd=='test': return _test_expr(','.join(args))
    raise ValueError(f'未知命令 {cmd}')


def _emit(lines):
    global length_now
    for line in lines:
        line=line.strip()
        if not line or line.startswith('#'): continue
        if line.startswith('%'):
            raise ValueError(f'内部标签不能在剧情中定义：{line}')
        cmd=_command_name(line)
        length_now=len(ctx.code)
        if line.startswith('::') or cmd in vm.OPS or cmd in vm.COMPS or cmd in ('global_eq','jump','jz'):
            vm.emit_line(ctx,line)
        elif cmd:
            ctx.code.extend(_command(cmd,line[1:-1].split(',')[1:]))
        elif line.startswith('['): raise ValueError(line)
        length_now=len(ctx.code)


def _begin(profile,base):
    global ctx,select_num,op_num,sel_target,length_now
    global app, avatar_names, avatar_files
    avatar_names, avatar_files = {}, {}
    source=_configure(profile,base)
    app = extensions.Session(str_code, msgset('normal'), 0x37FC1, msgset('middle'), 0x3817D, 0x3936C)
    app.achievements,app.gallery=achieve_list,achievement_gallery_offset
    ctx=vm.Labels(base_off)
    select_num,op_num,sel_target,length_now=0,0,[],0
    return source


def line_to_hcb(script,profile=DEFAULT_PROFILE,base=None):
    _begin(profile,base)
    _emit(_read_script(script).splitlines())
    if avatar_files: raise ValueError('头像绑定需要 build_chapter_hcb 完整文件构筑')
    return ctx.finish()


def _read_script(script):
    raw=Path(script).read_bytes()
    for encoding in ('utf-8-sig','gbk','gb18030'):
        try: return raw.decode(encoding)
        except UnicodeDecodeError: pass
    raise ValueError('无法识别剧本编码')


LOAD_COMMANDS=('bgload','cgload','chaload','chaload_avaset')
LOAD_SECTION_LABELS=('::bgload','::cgload','::chaload','::load')


def _command_name(line):
	"""取得 [command,...] 的 command；普通行返回空字符串。"""
	text=line.strip()
	if not text.startswith('[') or not text.endswith(']'):
		return ''
	return text[1:-1].split(',',1)[0].strip().lower()


def preprocess_script(script='Script.txt',sorted_script='sorted_script.txt'):
	"""
	把任意位置的 load 指令提前，并把 @标签作为唯一章节边界。

	输出规范：
	  所有 load
	  [start]
	  @第一章
	  第一章内容
	  ...
	  @最后一章
	  最后一章内容
	  [end]

	原文件里缺失或多余的 [start]/[end] 都会被清除后自动补成一对。
	"""
	# Script.txt 可能被编辑器保存为 UTF-8，也可能仍是旧版 GBK。
	# 自动识别输入，但 sorted_script.txt 和临时编译文件统一写成 GBK。
	script_text=_read_script(script)
	lines=script_text.splitlines(True)

	load_lines=[]
	story_lines=[]
	for line in lines:
		command=_command_name(line)
		if command=='append':
			app.declare(line.strip()[1:-1].split(',')[1:])
			continue
		if command in LOAD_COMMANDS:
			load_lines.append(line if line.endswith('\n') else line+'\n')
			continue
		if command in ('start','end'):
			continue
		if line.strip().lower() in LOAD_SECTION_LABELS:
			continue
		# 旧版脚本常用 ::start / ::end 作为整体结构标签；新版由
		# sorted_script 自动补 [start] / [end]，不再保留这两个标签。
		if line.strip().lower() in ('::start','::end'):
			continue
		story_lines.append(line)

	chapters=[]
	current_name=None
	current_lines=[]
	for line in story_lines:
		text=line.strip()
		if text.startswith('@'):
			name=text[1:].strip()
			if not name:
				raise ValueError('@ 后面必须写章节名')
			if current_name is not None:
				chapters.append((current_name,current_lines))
			elif any(x.strip() and not x.lstrip().startswith('#') for x in current_lines):
				chapters.append(('Main',current_lines))
			current_name=name
			current_lines=[]
		else:
			current_lines.append(line)

	if current_name is not None:
		chapters.append((current_name,current_lines))
	elif any(x.strip() and not x.lstrip().startswith('#') for x in current_lines):
		chapters.append(('Main',current_lines))

	if not chapters:
		raise ValueError('没有找到剧情内容；请用 @章节名 标记至少一章')

	# sorted_script 是可人工检查的规范中间文件。
	sorted_lines=[]
	sorted_lines.extend(load_lines)
	if load_lines and load_lines[-1].strip():
		sorted_lines.append('\n')
	sorted_lines.append('[start]\n')
	for name,part in chapters:
		sorted_lines.append('@'+name+'\n')
		sorted_lines.extend(part)
		if part and part[-1].strip():
			sorted_lines.append('\n')
	sorted_lines.append('[end]\n')
	with open(sorted_script,'w',encoding='gbk',newline='') as f:
		f.writelines(sorted_lines)

	return load_lines,chapters,sorted_lines


def build_chapter_hcb(script=BASE_DIR / 'Script.txt',sorted_script=BASE_DIR / 'sorted_script.txt',base=None,output='.new_output.chb',profile=DEFAULT_PROFILE):
	global length_now
	path,oribytes=_begin(profile,base)
	base=str(path)
	script,sorted_script,output=map(str,(script,sorted_script,output))
	load_lines,chapters,sorted_lines=preprocess_script(script,sorted_script)
	chapter_count=len(chapters)
	# init_stack(3) + 每章一个call(5) + 单个ret(1)
	master_size=3+chapter_count*5+1

	# 章节调用函数先占位，使后面的所有绝对地址从一开始就正确。
	ctx.code.extend(bytes(master_size))
	length_now=master_size
	load_region_start=int(base_off)+length_now
	_emit(load_lines)
	load_region_end=int(base_off)+length_now

	chapter_info=[]
	for chapter_index,(chapter_name,chapter_lines) in enumerate(chapters):
		chapter_offset=int(base_off)+length_now
		chapter_info.append([chapter_name,chapter_offset,0])
		# 每一章都是完整剧情函数：start 写入 01 00 00，
		# end 写入完整 ender_bytes；ender_bytes 自身已经以 04 返回，
		# 因此这里不再额外追加冗余 ret。
		part=['[start]\n']+chapter_lines+['[end]\n']
		_emit(part)
		chapter_info[-1][2]=int(base_off)+length_now-chapter_offset

	# 章节地址已经确定，回填固定在 base_off 的调用函数。
	master=function_def(0,0)
	for chapter_name,chapter_offset,chapter_size in chapter_info:
		master+=call_function(chapter_offset)
	master+=ret()
	if len(master)!=master_size:
		raise RuntimeError('章节调用函数长度计算错误')
	ctx.code[:master_size]=master
	oribytes, avatar_manifest = _link_avatars(oribytes)
	length_now = len(ctx.code)
	return_bytes=ctx.finish()
	old_sysdesc=int.from_bytes(oribytes[:4],'little')
	oribytes=app.install(oribytes)
	mainender=oribytes[old_sysdesc:]
	new_sysdesc=int(base_off)+length_now
	kept=oribytes[4:int(base_off)]
	# 不替换 base_off：base 原 newgame 本来就指向固定的章节调用函数。
	with open(output,'wb') as h:
		h.write(new_sysdesc.to_bytes(4,'little'))
		h.write(kept)
		h.write(return_bytes)
		h.write(mainender)

	manifest={
		'base':base,
		'script':script,
		'sorted_script':sorted_script,
		'output':output,
		'base_off':hex(base_off),
		'newgame_master':hex(base_off),
		'master_size':master_size,
		'load_region_start':hex(load_region_start),
		'load_region_end':hex(load_region_end),
		'load_count':len(load_lines),
		'chapter_count':chapter_count,
		'new_sysdesc':hex(new_sysdesc),
		'log_avatars':avatar_manifest,
		'append':sorted(app.used),
		'ssel':hex(ssel_offset),
		'achievement_gallery':hex(achievement_gallery_offset) if 'achieve' in app.used else None,
		'chapters':[
			{'name':name,'offset':hex(offset),'size':size}
			for name,offset,size in chapter_info
		]
	}
	import json
	with open(Path(output).with_name('output_chapters.json'),'w',encoding='utf-8') as f:
		json.dump(manifest,f,ensure_ascii=False,indent=2)

	print('sorted script =',sorted_script)
	print('output =',output)
	print('newgame master =',hex(base_off),'(fixed)')
	print('load functions =',len(load_lines))
	print('chapters =',chapter_count)
	for item in manifest['chapters']:
		print(item['name'],item['offset'],item['size'])
	return manifest


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--profile',type=Path,default=DEFAULT_PROFILE)
    parser.add_argument('--script',default=ROOT / 'base/Script.txt')
    parser.add_argument('--sorted-script',default=ROOT / 'base/sorted_script.txt')
    parser.add_argument('--output',default=ROOT / '.new_output.chb')
    build_chapter_hcb(**vars(parser.parse_args()))