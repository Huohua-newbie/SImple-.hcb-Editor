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
DEFAULT_PROFILE = ROOT /'base'/ 'Sakura_trial.json'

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
                 *(v[0] for v in cha_list.values()),*cg_loaded.values(),ssel_offset,
                 achieve_main_offset,*achieve_list.values(),achievement_gallery_offset]:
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

def bs_move(inputlist):
	#立绘移动。9入参
	return_bytes=b''
	function_offset=functions['bs_move']
	cha_num=int(inputlist[0])
	dx=int(inputlist[1])
	dy=int(inputlist[2])
	#z=int(inputlist[3])
	#rotation=int(inputlist[4])
	time_num=int(inputlist[-1])
	#第一入参立绘编号
	return_bytes+=pushint(cha_num)
	#第二入参水平方向移动距离
	return_bytes+=pushint(dx)
	#第三入参垂直方向移动距离
	return_bytes+=pushint(dy)
	#第四入参，如果有则改变z坐标，否则pushnil
	return_bytes+=pushint(int(inputlist[3])) if len(inputlist)==5 else pushnil()
	#旋转参数忽略
	return_bytes+=pushnil()
	#第六入参时间
	return_bytes+=pushint(time_num)
	return_bytes+=pushnil(3)
	return_bytes+=call_function(function_offset)
	return(return_bytes)

def bs_fade(inputlist):
	return_bytes=b''
	function_offset=functions['bs_fade']
	cha_num=int(inputlist[0])
	return_bytes+=pushint(cha_num)
	#第二入参离场模式
	#已知：1右2左3下4上，够用了
	return_bytes+=pushint(int(inputlist[1])) if len(inputlist)>1 else pushnil()
	return_bytes+=call_function(function_offset)
	return (return_bytes)

def bs_color(inputlist):
	#立绘图颜色。入参理论上应该是chanum,r,g,b
	#不能实时修改
	return_bytes=b''
	function_offset=functions['bs_color']
	
	cha_num=int(inputlist[0])
	r=int(inputlist[1])
	g=int(inputlist[2])
	b=int(inputlist[3])

	return_bytes+=pushint(cha_num)
	return_bytes+=pushint(r)
	return_bytes+=pushint(g)
	return_bytes+=pushint(b)
	return_bytes+=call_function(function_offset)
	return (return_bytes)

def bs_ani(inputlist):
	#立绘图小动作，5入参，第一入参确定具体动哪个立绘
	#预期输入[bs_ani,chanum,no]
	return_bytes=b''
	function_offset=functions['bs_ani']
	return_bytes+=pushint(inputlist[0])
	return_bytes+=pushint(inputlist[1])
	return_bytes+=pushnil(3)
	return_bytes+=call_function(function_offset)
	return (return_bytes)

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
	#主舞台的运动。预计输入[motion,x,y,z,time]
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
	return_bytes=b''
	function_offset=functions['wait']
	wait_time=int(inputlist[0])
	return_bytes+=pushint(wait_time)
	return_bytes+=pushnil()
	return_bytes+=call_function(function_offset)
	return(return_bytes)

def effectset(inputlist):
	#预期输入为[effectset,num,time]
	return_bytes=b''
	function_offset=functions['effect']
	#转场特效，需求入参9个，第一入参为编号
	input_1=int(inputlist[0]) if len(inputlist)>1 else 0
	return_bytes+=pushint(input_1)
	#第二入参时长设定
	time_n=int(inputlist[-1]) if len(inputlist)!=0 else 1000
	return_bytes+=pushint(time_n)
	#后面7个入参都按0x08好了
	return_bytes+=pushnil(7)
	return_bytes+=call_function(function_offset)
	return (return_bytes)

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
		select_label='::select'+str(select_num)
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
		sel_target.append(inputlist[-1])
	elif inputlist[0]=='end':

		#l_selend=0
		
		return_bytes+=call_function(sel_end)

		#选项后续判断
		for i in range(1,op_num+1):
			#记录当前偏移注册
			now_tar=f'::select{str(select_num)}-{str(i)}'
			_mark(now_tar,len(return_bytes))
			#判断G[103]
			return_bytes+=pushglobal(slots['selection'])
			return_bytes+=pushint(i)
			return_bytes+=eq_vm()
			next_tar=f'::select{str(select_num)}-{str(i+1)}' if i<op_num else f'::select{str(select_num)}'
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
	return_bytes=b''
	function_offset=functions['bs']
	#立绘设定。虽然入参还有很多不理解的内容
	#预期输入，[cha,pose,cloth,face,l,'l/m/r',z,x,y,lyr,alpha(?)]
	#已知，前4个入参对应角色、姿势、服装、表情
	bs_current=inputlist[:4]
	for i_number in range(4):
		return_bytes+=pushint(inputlist[i_number])
	if len(inputlist)==4:
		return_bytes+=pushnil(10)
	else:
		#接下来是自由入参，一共10个
		#第一个是l，虽然不清楚具体含义，为0居多。
		#为-10则，用小头像，为 `0 / -1 / 1 / 2` = 四种不同构图状态
		#似乎具体调用默认、L、U、S的文件名。0是L，1是U，2是S，-1默认
		return_bytes+=pushint(inputlist[4])
		if int(inputlist[4])==-10:
			return_bytes+=pushnil(9)
		else:
			#第二个自由入参为预设站位，0右1中2左
			bslocation={'l':2,'m':1,'r':0}
			if inputlist[5] in bslocation :
				loc_num=bslocation[inputlist[5]] 
			else:
				loc_num=1
			return_bytes+=pushint(loc_num)
			#第三个自由入参，未知
			return_bytes+=pushnil()
			#第四个入参，z，虽然我想取巧用默认值算了）
			z_num=int(inputlist[6])
			return_bytes+=pushint(z_num)
			#第五第六个入参是x,y
			x_num=int(inputlist[7])
			return_bytes+=pushint(x_num)
			y_num=int(inputlist[8])
			return_bytes+=pushint(y_num)
			#第七个入参，不明确
			return_bytes+=pushnil()
			#第八个，控制层次
			lyr_num=int(inputlist[9])
			return_bytes+=pushint(lyr_num)
			#第九个，透明度。但我不想设置了
			#第十个好像是能力差分？
			return_bytes+=pushnil(2)
	return_bytes+=call_function(function_offset)
	print(bs_current)
	return(return_bytes)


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
	tem_tar=f'::bg{bg_num}_loading'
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
		return_bytes+=pushstr(realcgname)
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
	#预设传入内容[cg名,x,y,z,time]或[cg名,time]
	return_bytes=b''
	cgname=inputlist[0].upper()
	if cgname not in cg_loaded:
		print(f'{cgname} is not loaded.')
		return b''
	else:
		#function_offset为int类型的偏移
		function_offset=int(cg_loaded[cgname])
	if len(inputlist)==5:
		#不使用现有设定
		return_bytes+=pushint(0)
		#入参x
		xpos=int(inputlist[1])
		return_bytes+=pushint(xpos)
		#入参y
		ypos=int(inputlist[2])
		return_bytes+=pushint(ypos)
		#zoom=3000-int(float(inputlist[3])*1000)
		zoom=int(inputlist[3])
		#入参z，还是不当缩放处理好。默认的是2000为1倍
		return_bytes+=pushint(zoom)
		#入参rotate，我们不设置这一项
		return_bytes+=pushnil()
	else:
		#使用现有设定，于是xyz和rotate都raise nil
		return_bytes+=pushnil(5)
	timeset=int(inputlist[-1]) if type(inputlist[-1])==int else 1000
	return_bytes+=pushint(timeset)
	
	return_bytes+=call_function(function_offset)
	return(return_bytes)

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
			return_bytes+=pushint(inputlist[-1])
			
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

def achieve_set(n):
	"""调用 new_base.chb 中固定的第 n 个成就函数（1..69）。"""
	if n in achieve_list:
		return_bytes=call_function(achieve_list[n])
	else:
		return_bytes=b''
		print('成就编号必须为1到69')
	return (return_bytes)


def achievement_gallery_call():
	"""直接进入 new_base.chb 中固定的成就鉴赏页面。"""
	return call_function(achievement_gallery_offset)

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
    handlers={'cg':cgset,'dia':diaset,'bg':bgset,'se':seset,'cha':chaset,'bs':bsset,
        'bs_ani':bs_ani,'bs_color':bs_color,'bs_fade':bs_fade,'bs_move':bs_move,
        'sel':selset,'effect':effectset,'wait':waitset,'motion':motionset,'v3d':v3dset,
        'ef':efset,'shake':shakeset,'eyecatch':eyecatch,'chaload':chaload,'bgload':bgload}
    if cmd in handlers: return handlers[cmd](args)
    if cmd=='cgload':
        body=cgload(args[-1])
        if body: cg_loaded[args[-1].upper()]=base_off+length_now
        return body
    if cmd=='bgm': return bgmset(args[-1])
    if cmd=='bgmstop': return bgmstop(args[0] if args else None)
    if cmd=='msg': return msgset(args[-1])
    if cmd=='bsfade': return bsfade()
    if cmd=='fog': return fog()
    if cmd=='snow': return snow_effect(args[-1])
    if cmd=='endback': return endback(args[0])
    if cmd in ('white','black','movie'): return call_function(functions[cmd])
    if cmd=='ssel': return call_function(ssel_offset)
    if cmd=='achieve': return achieve_set(int(args[0]))
    if cmd in ('achievement_gallery','album'): return achievement_gallery_call()
    if cmd=='start': return function_def(0,0)
    if cmd=='end': return build_ender_bytes()
    if cmd=='test': return _test_expr(','.join(args))
    raise ValueError(f'未知命令 {cmd}')


def _emit(lines):
    global length_now
    for line in lines:
        line=line.strip()
        if not line or line.startswith('#'): continue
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
    source=_configure(profile,base)
    ctx=vm.Labels(base_off)
    select_num,op_num,sel_target,length_now=0,0,[],0
    return source


def line_to_hcb(script,profile=DEFAULT_PROFILE,base=None):
    _begin(profile,base)
    _emit(_read_script(script).splitlines())
    return ctx.finish()


def _read_script(script):
    raw=Path(script).read_bytes()
    for encoding in ('utf-8-sig','gbk','gb18030'):
        try: return raw.decode(encoding)
        except UnicodeDecodeError: pass
    raise ValueError('无法识别剧本编码')


LOAD_COMMANDS=('bgload','cgload','chaload')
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


def build_chapter_hcb(script='base/Script.txt',sorted_script='base/sorted_script.txt',base=None,output='.new_output.chb',profile=DEFAULT_PROFILE):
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
	return_bytes=ctx.finish()
	old_sysdesc=int.from_bytes(oribytes[:4],'little')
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
		'ssel':hex(ssel_offset),
		'achievement_gallery':hex(achievement_gallery_offset),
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