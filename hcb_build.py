from basic_vm import *

# 支持的脚本命令包括：背景/BGM/音效、对话框与正文、角色语音、
# CG、选项、转场、立绘、镜头运动、章节选择及成就鉴赏等。
# 具体命令入口集中在 line_to_hcb()，不再维护一份容易过期的 list_set。

base_off=0x0008AEC7
new_off=int(base_off)
str_code='gbk'

bg_list={
	1:['ゆめのねどこ·奥座敷',0x00005579],
	2:['ゆめのねどこ·店先',0x00005727],
	3:['ゆめのねどこ·店内',0x000059E2],
	4:['ゆめのねどこ·大雅の部屋',0x00005BA6,{11:100}],
	5:['ゆめのねどこ·魔法使いの工房',0x00005EC6],
	6:['ゆめのねどこ·店先·夜の国',0x000058F7],
	11:['桜ヶ丘学園·校門前',0x0000607C],
	12:['桜ヶ丘学園·大雅の教室',0x000063BB],
	13:['桜ヶ丘学園·時計塔の管理室',0x000066A3],
	14:['桜ヶ丘学園·一階廊下',0x00006A24],
	15:['桜ヶ丘学園·二階廊下',0x00006C15],
	16:['桜ヶ丘学園·一階廊下·夜の国',0x00006E06],
	17:['桜ヶ丘学園·二階廊下·夜の国',0x00006EFF,{9:100}],
	18:['桜ヶ丘学園·刻の終着駅·夜の国',0x00006FF8,{9:100}],
	21:['夜の遊園地·夜の国',0x00007111],
	23:['桜ヶ丘学園·校門前·夜の国',0x00006298],
	24:['桜ヶ丘学園·大雅の教室·夜の国',0x000065A8],
	25:['桜ヶ丘学園·時計塔の管理室·夜の国',0x000068F9,{9:100}],
	31:['千和のお店·店先',0x000071F4],
	32:['千和のお店·店内',0x000073C2],
	33:['千和のお店·千和の部屋',0x00007584],
	34:['千和のお店·父親の部屋',0x00007734,{9:100}],
	35:['千和のお店·廊下',0x000078E4],
	36:['千和のお店·店先·夜の国',0x00007A69],
	43:['夜月神社·社務所前',0x00007B52,{9:100}],
	44:['夜月神社·社務所前·夜の国',0x00007CFD],
	45:['夜月神社·石段',0x00007DF4],
	46:['夜月神社·石段·夜の国',0x00007F9B],
	51:['通学バスの中',0x0000808E,{9:100}],
	61:['参禅町·大通り',0x00008288],
	62:['参禅町·大通り·夜の国',0x0000846D],
	63:['参禅町·裏路地',0x00008560],
	64:['参禅町·裏路地·夜の国',0x00008707],
	65:['参禅町·大通り２',0x000087FA],
	66:['参禅町·大通り２·夜の国',0x000089E1],
	67:['参禅町·展望広場',0x00008AD6],
	68:['参禅町·展望広場·夜の国',0x00008C7F,{9:100},{11:-1}],
	71:['参禅町·公園',0x00009071],
	72:['参禅町·公園·夜の国',0x00009254],
	73:['参禅町·坂の道',0x00009345],
	74:['参禅町·坂の道·夜の国',0x000094EC],
	75:['参禅町·通学路',0x000095DF],
	76:['参禅町·通学路·夜の国',0x000097EA],
	81:['列車内',0x000098DD],
	82:['列車·客室車両',0x000099C1],
	83:['ナナちゃんの部屋',0x00009AA1],
	84:['扇形庫',0x00009B83],
	85:['列車·屋根',0x00009C5B,{9:100}],
	101:['空',0x00009D60],
	1010:['空（雨天）',0x00009ED7],
	102:['満月',0x0000A04E],
	103:['桜空',0x0000A124],
	105:['空·夜の国',0x0000A2C3],
	106:['満月·夜の国',0x0000A393,{9:100}],
	107:['桜空·夜の国',0x0000A483,{11:1}],
	110:['校舎見上げ',0x0000A555],
	112:['桜の木',0x0000A79D,{9:100}],
	113:['桜の木·夜の国',0x0000A924,{9:100}],
	200:['幻想の海',0x0000AABE],
	201:['海底',0x0000AB52],
	220:['闇',0x0000ABB8],
	230:['空·きな穴',0x0000AC3C],
	231:['空·きな穴２',0x0000ACCE],
	300:['砂漠',0x0000AA00],
}
#11个入参的那些
bg_list2={
	4:['ゆめのねどこ·大雅の部屋',0x00005BA6],
	68:['参禅町·展望広場·夜の国',0x00008C7F],
	107:['桜空·夜の国',0x0000A483],
}
length_now=0
isstart=0
isend=0
select_num=0
op_num=0
sel_target=[]

cha_list={
	'小黑':[0x00000004,'小黑',{}],
	'春':[0x000000DC,'春',{}],
	'千和':[0x000001B4,'千和',{}],
	'姬织':[0x0000028C,'姬织',{}],
	'真白':[0x00000362,'真白',{}],
	'十夜':[0x0000043A,'十夜',{}],
	'朝日':[0x00000512,'朝日',{}],
	'梓咲':[0x000005EA,'梓咲',{}],
	'七七':[0x000006C2,'七七',{}],
	'智仁':[0x0000079A,'智仁',{}],
	'索尔':[0x00000872,'索尔',{'一磨':10,'遠矢':100}],
	'纳哈特':[0x000009D0,'纳哈特',{}],
	'女孩子':[0x00000AB0,'女孩子',{}],
	'大雅':[0x00001784,'大雅',{'奏大雅':10}],
}

def debughex(value):
	n = int(value)
	if n < 0:
		raise ValueError("不支持负数")
	if n == 0:
		return b'\x00'
	length = (n.bit_length() + 7) // 8
	return n.to_bytes(length, 'big')
	

# 基础 VM 编码函数由 basic_vm.py 提供。
# 跳转标签与地址回填继续由本文件维护，避免两套 jmp_tem/jmp_real 状态分裂。
def _global_value(n):
	if n is None or n=='nil':
		return pushnil()
	if n is True or n=='true':
		return pushtrue()
	return pushint(int(n))


def global_table_set(global_num,index_num,n=0):
	return_bytes=pushint(index_num)
	return_bytes+=_global_value(n)
	return_bytes+=pop_global_table(global_num)
	return return_bytes


def _global_compare(comp_kind,n,jztarget):
	# 左操作数已入栈；条件不成立时跳转。
	compare={'eq':eq_vm,'neq':neq_vm,'larger':greater_vm,'lesser':lesser_vm}
	if comp_kind not in compare:
		raise ValueError(f'未知比较方式：{comp_kind}')
	return_bytes=_global_value(n)
	return_bytes+=compare[comp_kind]()
	if jztarget is not None:
		return_bytes+=jmpset(['jz',jztarget])
	return return_bytes


def global_comp(global_num,comp_kind,n=0,jztarget=None):
	return_bytes=pushglobal(global_num)
	return_bytes+=_global_compare(comp_kind,n,jztarget)
	return return_bytes


def global_table_comp(global_num,index_num,comp_kind,n=0,jztarget=None):
	return_bytes=push_global_table(global_num,index_num)
	return_bytes+=_global_compare(comp_kind,n,jztarget)
	return return_bytes


def global_eq(global_num,in_put,jztarget):
	return global_comp(global_num,'eq',in_put,jztarget)


def global_add(global_num,n=1):
	return_bytes=pushglobal(global_num)
	return_bytes+=pushint(n)+add_vm()
	return_bytes+=popglobal(global_num)
	return return_bytes


def global_minus(global_num,n=1):
	return_bytes=pushglobal(global_num)
	return_bytes+=pushint(n)+minus_vm()
	return_bytes+=popglobal(global_num)
	return return_bytes


def global_table_add(global_num,index_num,n=1):
	# 读表会消耗下标，先给回写留一个下标。
	return_bytes=pushint(index_num)
	return_bytes+=push_global_table(global_num,index_num)
	return_bytes+=pushint(n)+add_vm()
	return_bytes+=pop_global_table(global_num)
	return return_bytes


def global_table_minus(global_num,index_num,n=1):
	return_bytes=pushint(index_num)
	return_bytes+=push_global_table(global_num,index_num)
	return_bytes+=pushint(n)+minus_vm()
	return_bytes+=pop_global_table(global_num)
	return return_bytes

fogged=0
def fog():
	global fogged
	return_bytes=b''
	function_offset=0x00086604
	if fogged==0:
		return_bytes+=pushint(1)
		fogged=1
	else:
		return_bytes+=pushnil()
		fogged=0
	return_bytes+=call_function(function_offset)
	return(return_bytes)


EFlist={
	'yoru':0x0000B54E,
	'01':0x00085C5A,
	'05':0x00085CBE,
	'06':0x00085D22,
	'08':0x00085D87,
	'09':0x000861CA,
	'09b':0x000862B9,
	'10':0x00086329,
	'12':0x00086463,
	'17':0x000864F4,
	'18':0x00086573,
	'19':0x000865AE,
	#'syouki'是雾气特效，上面写了
	'02':0x867A8
}
def efset(inputlist):
	return_bytes=b''
	if inputlist[0]=='08' or 8:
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
	function_offset=0x000821BE
	return_bytes+=pushint(num)
	return_bytes+=call_function(function_offset)
	return (return_bytes)

def snow_effect(in_put):
	#粒子特效
	return_bytes=b''
	function_offset=0x00057470
	stop_offset=0x000574A1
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
	function_offset=0x00053FAA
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
	function_offset=0x0004B758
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
	function_offset=0x00055296
	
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
	function_offset=0x0006D065
	return_bytes+=pushint(inputlist[0])
	return_bytes+=pushint(inputlist[1])
	return_bytes+=pushnil(3)
	return_bytes+=call_function(function_offset)
	return (return_bytes)

def eyecatch(inputlist):
	#体验版里有6个槽位，但锁死了。有想法的自行修改即可
	return_bytes=b''
	function_offset=0x00036E7B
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
	function_offset=0x0003DF65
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
	function_offset=0x0003DAD9
	function_fast_offset=0x0003DA51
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
	function_offset=0x0003D4B4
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
	function_offset=0x0002A766
	wait_time=int(inputlist[0])
	return_bytes+=pushint(wait_time)
	return_bytes+=pushnil()
	return_bytes+=call_function(function_offset)
	return(return_bytes)

def effectset(inputlist):
	#预期输入为[effectset,num,time]
	return_bytes=b''
	function_offset=0x0004115A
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

def chaload(inputlist):
	global cha_list
	#预期输入[chaload,realname,n:showname]
	#首先，固定一个角色编号。这里我们直接按冗余内容试试。50开始
	#如果不行那就老老实实len(cha_list)
	#cha_count=50
	cha_count=len(cha_list)
	return_bytes=b''
	function_hex=int(int(base_off)+length_now)
	now_offset=int(int(base_off)+length_now)
	dict_cha={}
	inputname=inputlist[0].strip()
	if inputname in cha_list:
		print(f'{inputname} is loaded.')
	else:
		#SPEAK的固定开头
		return_bytes+=function_def(3,0)
		return_bytes+=pushint(cha_count)
		return_bytes+=popglobal(227)
		return_bytes+=pushglobal(227)
		return_bytes+=call_function(0x0000186E)
		now_offset+=16
		#接着是具体显示人名的块
		for i in range(len(inputlist)+1):
			tmp_bytes=b''
			if i==0:
				#第二入参是否为-1的判定
				tmp_bytes+=push_stack_offset(-3)
				tmp_bytes+=pushint(-1)
				tmp_bytes+=eq_vm()
				#跳转到下一处判定
				next_tar=f'speak_cha{cha_count}-{i+1}'
				tmp_bytes+=jmpset(['jz',next_tar])
				#设定显示为？？？
				tmp_bytes+=pushstr('　 ？？？ 　')
				tmp_bytes+=pushnil()
				tmp_bytes+=call_function(0x00038124)
				tmp_bytes+=pushglobal(227)
				tmp_bytes+=pushtrue()
				tmp_bytes+=call_function(0x000821AB)
				#跳转到末尾设定
				tmp_bytes+=jmpset(['jump',f'::speak_end'])
				now_offset+=len(tmp_bytes)
				return_bytes+=tmp_bytes
			elif i<len(inputlist):
				#注册当前偏移
				now_tar=f'speak_cha{cha_count}-{i}'
				label_load(now_tar,now_offset)
				#第二入参判断
				tmp_bytes+=push_stack_offset(-3)
				tmp_bytes+=pushint(int(inputlist[i].split(':')[0]))
				tmp_bytes+=eq_vm()
				#若否，跳转下一处判定
				next_tar=f'speak_cha{cha_count}-{i+1}'
				tmp_bytes+=jmpset(['jz',next_tar])
				#设定具体显示内容
				tmp_bytes+=pushstr(str(inputlist[i].split(':')[-1]))
				tmp_bytes+=pushnil()
				tmp_bytes+=call_function(0x00038124)
				tmp_bytes+=pushglobal(227)
				tmp_bytes+=pushtrue()
				tmp_bytes+=call_function(0x000821AB)
				#跳转到末尾设定
				tmp_bytes+=jmpset(['jump',f'::speak_end'])
				now_offset+=len(tmp_bytes)
				return_bytes+=tmp_bytes
				dict_cha[str(inputlist[i].split(':')[-1]).strip()]=int(inputlist[i].split(':')[0])
			else:
				#注册当前偏移
				now_tar=f'speak_cha{cha_count}-{i}'
				label_load(now_tar,now_offset)
				#设定具体显示内容
				tmp_bytes+=pushstr(str(inputlist[0]))
				tmp_bytes+=pushnil()
				tmp_bytes+=call_function(0x00038124)
				tmp_bytes+=pushglobal(227)
				tmp_bytes+=pushtrue()
				tmp_bytes+=call_function(0x000821AB)
				now_offset+=len(tmp_bytes)
				return_bytes+=tmp_bytes
		#注册固定end部分偏移
		end_tar='::speak_end'
		label_load(end_tar,now_offset)
		#末尾固定部分
		return_bytes+=pushint(1)
		return_bytes+=popglobal(29)
		return_bytes+=push_stack_offset(-4)
		return_bytes+=popglobal(293)
		return_bytes+=push_stack_offset(-2)
		return_bytes+=popglobal(294)
		return_bytes+=pushint(51)
		return_bytes+=call_function(0x0007837B)
		return_bytes+=push_ret()
		return_bytes+=popglobal(295)
		return_bytes+=ret()
		return_bytes+=ret()
			
		cha_count+=1
		
		cha_list[inputname]=[function_hex,dict_cha]
	return (return_bytes)


def selset(inputlist):
	#预期输入[sel,start/op/end,seldia,seltar|op]
	#基本选项架构
	global select_num
	global op_num
	global sel_target
	return_bytes=b''
	sel_start=0x0003836D
	sel_option=0x00057F0D
	sel_end=0x0005800B
	if inputlist[0]=='start':
		try:
			str_bytes=inputlist[1].encode(str_code)
		except Exception as e:
			raise(f'在“{inputlist[1]}”中含有{str_code}不支持的字符')
		#标记好选项位置
		sel_offset=int(int(base_off)+length_now)
		select_num+=1
		select_label='::select'+str(select_num)
		label_load(select_label,sel_offset)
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
		now_offset=int(int(base_off)+length_now)
		#l_selend=0
		
		return_bytes+=call_function(sel_end)
		now_offset+=5
		#选项后续判断
		for i in range(1,op_num+1):
			#记录当前偏移注册
			now_tar=f'::select{str(select_num)}-{str(i)}'
			label_load(now_tar,now_offset)
			#判断G[103]
			return_bytes+=pushglobal(103)
			return_bytes+=pushint(i)
			return_bytes+=eq_vm()
			next_tar=f'::select{str(select_num)}-{str(i+1)}' if i<op_num else f'::select{str(select_num)}'
			return_bytes+=jmpset(['jz',next_tar])
			now_offset+=11
			#若选择了第i项则如何，暂时写法是跳转到目标
			jump_seltarget_bytes=jmpset(['jump',sel_target[i-1]])
			return_bytes+=jump_seltarget_bytes
			now_offset+=len(jump_seltarget_bytes)
		#清空选项相关记录
		op_num=0
		sel_target=[]
	return (return_bytes)


jmp_tem={}
jmp_real={}
tem_label=int(0xffffffff)

def jmpset(inputlist):
	global jmp_tem
	global tem_label
	return_bytes=b''
	#预期输入：跳转方式，跳转目标如[jump,::label1]
	#选项内用[jz,::sel_targetn]之类的方式
	if inputlist[0]=='jump':
		return_bytes+=b'\x06'
	else:
		return_bytes+=b'\x07'
	if inputlist[-1] in jmp_tem:
		#使用已有占位字节
		return_bytes+=jmp_tem[inputlist[-1]]
	else:
		#注册临时占位字节
		tmp_off=tem_label.to_bytes(4,'little')
		return_bytes+=tmp_off
		jmp_tem[inputlist[-1]]=tmp_off
		tem_label-=1
	print(return_bytes)
	return (return_bytes)

def label_load(inputlabel,n):
	#预期输入：目标标签如::label1。
	#手动输入标签坐标，一般情况下有预设记录
	global jmp_real
	if inputlabel not in jmp_real:
		jmp_real[inputlabel]=n.to_bytes(4,'little') 
	
	return None

def jmpreplace(inputbytes):
	global return_bytes
	for i in jmp_tem:
		if i not in jmp_real:
			print(f'有未定义的jump目标：{i}')
			break
		else:
			print(jmp_real[i])
			inputbytes=inputbytes.replace(jmp_tem[i],jmp_real[i])
	
	return (inputbytes)
#手动注册CG列表
try:
	with open('base/cg_loaded.txt') as f:
		lines = [line.strip() for line in f if line.strip()]
	cg_loaded = {lines[i+1].strip('"').upper(): int(lines[i],16) for i in range(0, len(lines), 2)}
except Exception as e:
	cg_loaded={}




bs_current=[]
def bsfade():
	global bs_current
	return_bytes=b''
	inputlist=bs_current 
	#function_offset=0x00043F97
	#4b766?
	if inputlist!=[]:
		print(inputlist)
		
		return_bytes+=pushnil(2)
		return_bytes+=call_function(0x0000BAA9)

		bs_current=[]
		print(bs_current)
		return(return_bytes)
	else:
		print('当前无立绘，无法消除')
		return (b'')

def bsset(inputlist):
	global bs_current
	return_bytes=b''
	function_offset=0x00043F97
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
	tar_off=function_hex
	return_bytes+=function_def(10,0)
	tar_off+=3
	#初始化之后，首先设置全局变量1255为0，pushnil2的情况下callfunction一次
	return_bytes+=pushint(0)
	return_bytes+=popglobal(1255)
	return_bytes+=pushnil(2)
	return_bytes+=call_function(0x0000BAA9)
	tar_off+=12
	#第四入参，为空预设为800
	return_bytes+=push_stack_offset(-8)
	return_bytes+=pushnil()
	return_bytes+=eq_vm()
	tem_tar=f'::bg{bg_num}_loading'
	return_bytes+=jmpset(['jz',tem_tar])
	return_bytes+=pushint(800)
	return_bytes+=pop_stack_offset(-8)
	tar_off+=14
	label_load(tem_tar,tar_off)
	#之后是第六第九入参等的判断，后续不需要所以我们跳过
	#以及第八入参为-1的判断，由于我们这里搞成单图背景输入，所以也不管
	#写入文件名，将其赋值到G[63]
	return_bytes+=pushstr(filename)
	return_bytes+=popglobal(63)
	#背景图及模糊版本的写入
	return_bytes+=pushglobal(63)
	return_bytes+=pushnil()
	return_bytes+=pushint(50)
	for stack_offset in (-11,-10,-9,-8,-7):
		return_bytes+=push_stack_offset(stack_offset)
	return_bytes+=call_function(0x0003BB96)
	
	return_bytes+=pushglobal(63)
	return_bytes+=pushstr('b/')
	return_bytes+=add_vm()
	return_bytes+=popglobal(63)
	return_bytes+=pushglobal(63)
	return_bytes+=pushnil()
	return_bytes+=pushint(50)
	for stack_offset in (-11,-10,-9,-8,-7):
		return_bytes+=push_stack_offset(stack_offset)
	return_bytes+=call_function(0x0003BCA3)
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
		return_bytes+=call_function(0x000051AC)
		return_bytes+=pushstr(realcgname)
		return_bytes+=push_stack_offset(-7)
		return_bytes+=pushint(1)
		return_bytes+=pushnil()
		for stack_offset in (-6,-5,-4,-3):
			return_bytes+=push_stack_offset(stack_offset)
		return_bytes+=pushnil(2)
		return_bytes+=call_function(0x0003C86A)
		return_bytes+=pushnil(2)
		return_bytes+=push_stack_offset(-2)
		return_bytes+=call_function(0x000051D3)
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
	function_offset=0x00038347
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
	function_offset=0x000349f1
	function_box=0x000864F4
	if inputtype=='middle':
		return_bytes+=pushint(1)
		return_bytes+=pushint(-1)
		return_bytes+=call_function(function_offset)
	elif inputtype=='normal':
		return_bytes+=pushint(0)
		return_bytes+=pushnil()
		return_bytes+=call_function(function_offset)
		#return_bytes+=b'\x0c\x00\x08\x02\xf4\x64\x08\x00'
		#return_bytes+=b'\x0c\x00\x08\x02'+bytes.fromhex(function_offset)[::-1]
		#0003b797，强制恢复对话栏的显示
		#return_bytes+=b'\x0c\x00\x02\x97\xb7\x03\x00'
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
		#0x000864F4的原本用法，有滤镜且显示对话框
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
	function_offset=0x00040552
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
	function_offset=0x00040695
	try:
		time_set=int(inputint)
		return_bytes+=pushint(time_set)
	except Exception as e:
		return_bytes+=pushnil()
	return_bytes+=call_function(function_offset)
	return (return_bytes)


def build_ender_bytes():
	"""生成剧本 end 命令的统一收尾流程。"""
	return_bytes=b''

	# 恢复普通对话框状态，然后在 1000ms 内停止 BGM。
	return_bytes+=msgset('normal')
	return_bytes+=bgmstop(1000)

	# 黑场并执行 0 号、1000ms 转场。
	return_bytes+=call_function(0x00005423)
	return_bytes+=effectset([0,1000])

	# 以下三个原作函数的具体语义尚未命名，暂时保留底层调用。
	return_bytes+=pushint(1500)
	return_bytes+=pushnil(6)
	return_bytes+=call_function(0x00040E74)
	return_bytes+=call_function(0x00040549)
	return_bytes+=call_function(0x00005423)
	return_bytes+=pushint(1)
	return_bytes+=pushnil(2)
	return_bytes+=call_function(0x00040D63)

	return_bytes+=ret()
	return return_bytes


def seset(inputlist):
	#预期输入[音效编号,(loop/end)或空,time]
	return_bytes=b''
	function_offset=0x0003FC08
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

ssel_offset=0
def ssel():
	global ssel_offset
	off_num=int(base_off)+length_now
	ssel_offset+=off_num
	#章节选择
	return_bytes=b''
	#函数初始化
	return_bytes+=function_def(0,0)
	#graphload图片载入
	return_bytes+=pushint(2500)
	return_bytes+=pushstr('graph/ssel_bg')
	return_bytes+=syscall('GraphLoad')
	return_bytes+=pushint(2501)
	return_bytes+=pushstr('graph/ssel_route1')
	return_bytes+=syscall('GraphLoad')
	return_bytes+=pushint(2502)
	return_bytes+=pushstr('graph/ssel_route1_hover')
	return_bytes+=syscall('GraphLoad')
	return_bytes+=pushint(2503)
	return_bytes+=pushstr('graph/ssel_route2')
	return_bytes+=syscall('GraphLoad')
	return_bytes+=pushint(2504)
	return_bytes+=pushstr('graph/ssel_route2_hover')
	return_bytes+=syscall('GraphLoad')
	return_bytes+=pushint(2505)
	return_bytes+=pushstr('graph/ssel_route3')
	return_bytes+=syscall('GraphLoad')
	return_bytes+=pushint(2506)
	return_bytes+=pushstr('graph/ssel_route3_hover')
	return_bytes+=syscall('GraphLoad')
	return_bytes+=pushint(2507)
	return_bytes+=pushstr('graph/ssel_ps1')
	return_bytes+=syscall('GraphLoad')
	return_bytes+=pushint(2508)
	return_bytes+=pushstr('graph/ssel_ps1_hover')
	return_bytes+=syscall('GraphLoad')
	#primset环节
	return_bytes+=pushint(2507)
	return_bytes+=pushint(2500)
	return_bytes+=pushint(0)
	return_bytes+=pushint(0)
	return_bytes+=syscall('PrimSetSprt')
	return_bytes+=pushint(2508)
	return_bytes+=pushint(2501)
	return_bytes+=pushint(75)
	return_bytes+=pushint(260)
	return_bytes+=syscall('PrimSetSprt')
	return_bytes+=pushint(2509)
	return_bytes+=pushint(2502)
	return_bytes+=pushint(75)
	return_bytes+=pushint(260)
	return_bytes+=syscall('PrimSetSprt')
	return_bytes+=pushint(2510)
	return_bytes+=pushint(2503)
	return_bytes+=pushint(468)
	return_bytes+=pushint(260)
	return_bytes+=syscall('PrimSetSprt')
	return_bytes+=pushint(2511)
	return_bytes+=pushint(2504)
	return_bytes+=pushint(468)
	return_bytes+=pushint(260)
	return_bytes+=syscall('PrimSetSprt')
	return_bytes+=pushint(2512)
	return_bytes+=pushint(2505)
	return_bytes+=pushint(861)
	return_bytes+=pushint(260)
	return_bytes+=syscall('PrimSetSprt')
	return_bytes+=pushint(2513)
	return_bytes+=pushint(2506)
	return_bytes+=pushint(861)
	return_bytes+=pushint(260)
	return_bytes+=syscall('PrimSetSprt')
	return_bytes+=pushint(2514)
	return_bytes+=pushint(2507)
	return_bytes+=pushint(75)
	return_bytes+=pushint(40)
	return_bytes+=syscall('PrimSetSprt')
	return_bytes+=pushint(2515)
	return_bytes+=pushint(2508)
	return_bytes+=pushint(75)
	return_bytes+=pushint(40)
	return_bytes+=syscall('PrimSetSprt')
	#Groupin
	return_bytes+=pushint(2507)
	return_bytes+=pushint(2500)
	return_bytes+=syscall('PrimGroupIn')
	return_bytes+=pushint(2508)
	return_bytes+=pushint(2500)
	return_bytes+=syscall('PrimGroupIn')
	return_bytes+=pushint(2509)
	return_bytes+=pushint(2500)
	return_bytes+=syscall('PrimGroupIn')
	return_bytes+=pushint(2510)
	return_bytes+=pushint(2500)
	return_bytes+=syscall('PrimGroupIn')
	return_bytes+=pushint(2511)
	return_bytes+=pushint(2500)
	return_bytes+=syscall('PrimGroupIn')
	return_bytes+=pushint(2512)
	return_bytes+=pushint(2500)
	return_bytes+=syscall('PrimGroupIn')
	return_bytes+=pushint(2513)
	return_bytes+=pushint(2500)
	return_bytes+=syscall('PrimGroupIn')
	return_bytes+=pushint(2514)
	return_bytes+=pushint(2500)
	return_bytes+=syscall('PrimGroupIn')
	return_bytes+=pushint(2515)
	return_bytes+=pushint(2500)
	return_bytes+=syscall('PrimGroupIn')
	return_bytes+=pushint(2500)
	return_bytes+=pushint(21)
	return_bytes+=syscall('PrimGroupIn')
	#primsetdraw
	return_bytes+=pushint(2508)
	return_bytes+=pushint(1)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=pushint(2509)
	return_bytes+=pushint(0)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=pushint(2510)
	return_bytes+=pushint(1)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=pushint(2511)
	return_bytes+=pushint(0)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=pushint(2512)
	return_bytes+=pushint(1)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=pushint(2513)
	return_bytes+=pushint(0)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=pushint(2514)
	return_bytes+=pushint(1)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=pushint(2515)
	return_bytes+=pushint(0)
	return_bytes+=syscall('PrimSetDraw')
	#初始全局变量设定
	return_bytes+=global_set(1807,'nil')
	return_bytes+=global_set(1808,'nil')
	return_bytes+=global_set(3000,'nil')
	return_bytes+=syscall('InputFlash')
	#标定
	tar_num=off_num+len(return_bytes)
	label_load('%ssel_ROUTE_LOOP',tar_num)
	#检测0
	return_bytes+=global_set(3000,'nil')
	return_bytes+=pushint(2514)
	return_bytes+=pushtrue()
	return_bytes+=syscall('PrimHit')
	return_bytes+=push_ret()
	return_bytes+=pushtrue()
	return_bytes+=eq_vm()
	return_bytes+=jmpset(['jz','%ssel_CHECK_R1'])
	return_bytes+=global_set(3000,0)
	return_bytes+=jmpset(['jump','%ssel_REFRESH'])
	#检测1
	tar_num=off_num+len(return_bytes)
	label_load('%ssel_CHECK_R1',tar_num)
	return_bytes+=pushint(2508)
	return_bytes+=pushtrue()
	return_bytes+=syscall('PrimHit')
	return_bytes+=push_ret()
	return_bytes+=pushtrue()
	return_bytes+=eq_vm()
	return_bytes+=jmpset(['jz','%ssel_CHECK_R2'])
	return_bytes+=global_set(3000,1)
	return_bytes+=jmpset(['jump','%ssel_REFRESH'])
	#检测2
	tar_num=off_num+len(return_bytes)
	label_load('%ssel_CHECK_R2',tar_num)
	return_bytes+=global_set(3000,'nil')
	return_bytes+=pushint(2510)
	return_bytes+=pushtrue()
	return_bytes+=syscall('PrimHit')
	return_bytes+=push_ret()
	return_bytes+=pushtrue()
	return_bytes+=eq_vm()
	return_bytes+=jmpset(['jz','%ssel_CHECK_R3'])
	return_bytes+=global_set(3000,2)
	return_bytes+=jmpset(['jump','%ssel_REFRESH'])
	#检测3
	tar_num=off_num+len(return_bytes)
	label_load('%ssel_CHECK_R3',tar_num)
	return_bytes+=global_set(3000,'nil')
	return_bytes+=pushint(2512)
	return_bytes+=pushtrue()
	return_bytes+=syscall('PrimHit')
	return_bytes+=push_ret()
	return_bytes+=pushtrue()
	return_bytes+=eq_vm()
	return_bytes+=jmpset(['jz','%ssel_REFRESH'])
	return_bytes+=global_set(3000,3)
	return_bytes+=jmpset(['jump','%ssel_REFRESH'])
	#固定重置界面
	tar_num=off_num+len(return_bytes)
	label_load('%ssel_REFRESH',tar_num)
	return_bytes+=pushint(2508)
	return_bytes+=pushint(1)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=pushint(2509)
	return_bytes+=pushint(0)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=pushint(2510)
	return_bytes+=pushint(1)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=pushint(2511)
	return_bytes+=pushint(0)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=pushint(2512)
	return_bytes+=pushint(1)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=pushint(2513)
	return_bytes+=pushint(0)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=pushint(2514)
	return_bytes+=pushint(1)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=pushint(2515)
	return_bytes+=pushint(0)
	return_bytes+=syscall('PrimSetDraw')
	#hover变动检测0
	return_bytes+=global_eq(3000,0,'%ssel_CHECK_SELECTED_1')
	return_bytes+=pushint(2514)
	return_bytes+=pushint(0)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=pushint(2515)
	return_bytes+=pushint(1)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=jmpset(['jump','%ssel_READ_INPUT'])
	#检测1
	tar_num=off_num+len(return_bytes)
	label_load('%ssel_CHECK_SELECTED_1',tar_num)
	return_bytes+=global_eq(3000,1,'%ssel_CHECK_SELECTED_2')
	return_bytes+=pushint(2508)
	return_bytes+=pushint(0)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=pushint(2509)
	return_bytes+=pushint(1)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=jmpset(['jump','%ssel_READ_INPUT'])
	#检测2
	tar_num=off_num+len(return_bytes)
	label_load('%ssel_CHECK_SELECTED_2',tar_num)
	return_bytes+=global_eq(3000,2,'%ssel_CHECK_SELECTED_3')
	return_bytes+=pushint(2510)
	return_bytes+=pushint(0)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=pushint(2511)
	return_bytes+=pushint(1)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=jmpset(['jump','%ssel_READ_INPUT'])
	#检测3
	tar_num=off_num+len(return_bytes)
	label_load('%ssel_CHECK_SELECTED_3',tar_num)
	return_bytes+=global_eq(3000,3,'%ssel_READ_INPUT')
	return_bytes+=pushint(2512)
	return_bytes+=pushint(0)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=pushint(2513)
	return_bytes+=pushint(1)
	return_bytes+=syscall('PrimSetDraw')
	#右键输入检测
	tar_num=off_num+len(return_bytes)
	label_load('%ssel_READ_INPUT',tar_num)
	return_bytes+=syscall('InputGetDown')
	return_bytes+=push_ret()
	return_bytes+=popglobal(3001)
	return_bytes+=pushglobal(3001)
	return_bytes+=bittest(3)
	return_bytes+=jmpset(['jz','%ssel_CHECK_CONFIRM'])
	return_bytes+=jmpset(['jump','%ssel_CANCEL'])
	#输入检定
	tar_num=off_num+len(return_bytes)
	label_load('%ssel_CHECK_CONFIRM',tar_num)
	return_bytes+=pushglobal(3001)
	return_bytes+=bittest(4)
	return_bytes+=jmpset(['jz','%ssel_WAIT_NEXT'])
	#检查0
	return_bytes+=global_eq(3000,0,'%ssel_CHECK_CONFIRM_1')
	return_bytes+=jmpset(['jump','%ssel_RETURN_NEWGAME'])
	#检查1
	tar_num=off_num+len(return_bytes)
	label_load('%ssel_CHECK_CONFIRM_1',tar_num)
	return_bytes+=global_eq(3000,1,'%ssel_CHECK_CONFIRM_2')
	return_bytes+=jmpset(['jump','%ssel_RETURN_1'])
	#检查2
	tar_num=off_num+len(return_bytes)
	label_load('%ssel_CHECK_CONFIRM_2',tar_num)
	return_bytes+=global_eq(3000,2,'%ssel_CHECK_CONFIRM_3')
	return_bytes+=jmpset(['jump','%ssel_RETURN_2'])
	#检查3
	tar_num=off_num+len(return_bytes)
	label_load('%ssel_CHECK_CONFIRM_3',tar_num)
	return_bytes+=global_eq(3000,3,'%ssel_WAIT_NEXT')
	return_bytes+=jmpset(['jump','%ssel_RETURN_3'])
	#waitnext
	tar_num=off_num+len(return_bytes)
	label_load('%ssel_WAIT_NEXT',tar_num)
	return_bytes+=syscall('ThreadNext')
	return_bytes+=jmpset(['jump','%ssel_ROUTE_LOOP'])
	#cancel
	tar_num=off_num+len(return_bytes)
	label_load('%ssel_CANCEL',tar_num)
	return_bytes+=global_set(1808,65535)
	return_bytes+=global_set(1807,'true')
	return_bytes+=jmpset(['jump','%ssel_CLEANUP'])
	#ruturn结果
	tar_num=off_num+len(return_bytes)
	label_load('%ssel_RETURN_NEWGAME',tar_num)
	return_bytes+=global_set(1808,100)
	return_bytes+=global_set(1807,'true')
	return_bytes+=jmpset(['jump','%ssel_CLEANUP'])
	tar_num=off_num+len(return_bytes)
	label_load('%ssel_RETURN_1',tar_num)
	return_bytes+=global_set(1808,101)
	return_bytes+=global_set(1807,'true')
	return_bytes+=jmpset(['jump','%ssel_CLEANUP'])
	tar_num=off_num+len(return_bytes)
	label_load('%ssel_RETURN_2',tar_num)
	return_bytes+=global_set(1808,102)
	return_bytes+=global_set(1807,'true')
	return_bytes+=jmpset(['jump','%ssel_CLEANUP'])
	tar_num=off_num+len(return_bytes)
	label_load('%ssel_RETURN_3',tar_num)
	return_bytes+=global_set(1808,103)
	return_bytes+=global_set(1807,'true')
	return_bytes+=jmpset(['jump','%ssel_CLEANUP'])
	#清除
	tar_num=off_num+len(return_bytes)
	label_load('%ssel_CLEANUP',tar_num)
	return_bytes+=pushint(2515)
	return_bytes+=syscall('PrimGroupOut')
	return_bytes+=pushint(2514)
	return_bytes+=syscall('PrimGroupOut')
	return_bytes+=pushint(2513)
	return_bytes+=syscall('PrimGroupOut')
	return_bytes+=pushint(2512)
	return_bytes+=syscall('PrimGroupOut')
	return_bytes+=pushint(2511)
	return_bytes+=syscall('PrimGroupOut')
	return_bytes+=pushint(2510)
	return_bytes+=syscall('PrimGroupOut')
	return_bytes+=pushint(2509)
	return_bytes+=syscall('PrimGroupOut')
	return_bytes+=pushint(2508)
	return_bytes+=syscall('PrimGroupOut')
	return_bytes+=pushint(2507)
	return_bytes+=syscall('PrimGroupOut')
	return_bytes+=pushint(2500)
	return_bytes+=syscall('PrimGroupOut')
	return_bytes+=pushint(2513)
	return_bytes+=syscall('PrimSetNull')
	return_bytes+=pushint(2512)
	return_bytes+=syscall('PrimSetNull')
	return_bytes+=pushint(2511)
	return_bytes+=syscall('PrimSetNull')
	return_bytes+=pushint(2510)
	return_bytes+=syscall('PrimSetNull')
	return_bytes+=pushint(2509)
	return_bytes+=syscall('PrimSetNull')
	return_bytes+=pushint(2508)
	return_bytes+=syscall('PrimSetNull')
	return_bytes+=pushint(2507)
	return_bytes+=syscall('PrimSetNull')
	return_bytes+=pushint(2500)
	return_bytes+=syscall('PrimSetNull')
	return_bytes+=pushint(2500)
	return_bytes+=pushnil()
	return_bytes+=syscall('GraphLoad')
	return_bytes+=pushint(2501)
	return_bytes+=pushnil()
	return_bytes+=syscall('GraphLoad')
	return_bytes+=pushint(2502)
	return_bytes+=pushnil()
	return_bytes+=syscall('GraphLoad')
	return_bytes+=pushint(2503)
	return_bytes+=pushnil()
	return_bytes+=syscall('GraphLoad')
	return_bytes+=pushint(2504)
	return_bytes+=pushnil()
	return_bytes+=syscall('GraphLoad')
	return_bytes+=pushint(2505)
	return_bytes+=pushnil()
	return_bytes+=syscall('GraphLoad')
	return_bytes+=pushint(2506)
	return_bytes+=pushnil()
	return_bytes+=syscall('GraphLoad')
	return_bytes+=pushint(2507)
	return_bytes+=pushnil()
	return_bytes+=syscall('GraphLoad')
	return_bytes+=pushint(2508)
	return_bytes+=pushnil()
	return_bytes+=syscall('GraphLoad')
	return_bytes+=pushglobal(1808)
	return_bytes+=ret_v()
	return (return_bytes)

#成就系统主函数
achieve_main_offset=0
def achieve_main():
	global achieve_main_offset
	off_num=int(base_off)+length_now
	achieve_main_offset+=off_num
	return_bytes=b''
	#初始化与清空原槽位
	return_bytes+=function_def(1,0)
	return_bytes+=pushint(480)
	return_bytes+=syscall('PrimSetNull')
	#图片加载
	return_bytes+=pushint(480)
	return_bytes+=push_stack_offset(-2)
	#return_bytes+=pushstr('graph/ssel_bg')
	return_bytes+=syscall('GraphLoad')
	#primset
	return_bytes+=pushint(480)
	return_bytes+=pushint(480)
	return_bytes+=pushnil(2)
	return_bytes+=syscall('PrimSetSprt')
	#return_bytes+=pushint(480)
	#return_bytes+=pushint(640)
	#return_bytes+=pushint(360)
	#return_bytes+=syscall('PrimSetOP')
	return_bytes+=pushint(480)
	return_bytes+=pushint(640)
	return_bytes+=pushint(400)
	return_bytes+=syscall('PrimSetXY')
	return_bytes+=pushint(480)
	return_bytes+=pushint(6)
	return_bytes+=syscall('PrimGroupIn')
	return_bytes+=pushint(480)
	return_bytes+=pushint(0)
	return_bytes+=syscall('PrimSetAlpha')
	return_bytes+=pushint(480)
	return_bytes+=pushint(1)
	return_bytes+=syscall('PrimSetDraw')
	#move
	return_bytes+=pushint(480)
	return_bytes+=pushint(640)
	return_bytes+=pushint(400)
	# 保持原 i16 指令宽度不变；最终方位由 HZC 文件头偏移提供。
	return_bytes+=push_i16(0)
	return_bytes+=push_i16(0)
	return_bytes+=pushint(450)
	return_bytes+=pushint(3)
	return_bytes+=pushnil()
	return_bytes+=syscall('MotionMove')
	return_bytes+=pushint(480)
	return_bytes+=pushint(0)
	return_bytes+=pushint(255)
	return_bytes+=pushint(450)
	return_bytes+=pushnil(2)
	return_bytes+=syscall('MotionAlpha')
	#等待循环
	tar_num=off_num+len(return_bytes)
	label_load('%achieve_WAIT_IN',tar_num)
	return_bytes+=pushint(480)
	return_bytes+=syscall('MotionAlphaTest')
	return_bytes+=push_ret()
	return_bytes+=pushtrue()
	return_bytes+=eq_vm()
	return_bytes+=jmpset(['jz','%achieve_CHECK_MOVE'])
	return_bytes+=syscall('ThreadNext')
	return_bytes+=jmpset(['jump','%achieve_WAIT_IN'])
	tar_num=off_num+len(return_bytes)
	label_load('%achieve_CHECK_MOVE',tar_num)
	return_bytes+=pushint(480)
	return_bytes+=syscall('MotionMoveTest')
	return_bytes+=push_ret()
	return_bytes+=pushtrue()
	return_bytes+=eq_vm()
	return_bytes+=jmpset(['jz','%achieve_STAY'])
	return_bytes+=syscall('ThreadNext')
	return_bytes+=jmpset(['jump','%achieve_WAIT_IN'])
	#退出
	tar_num=off_num+len(return_bytes)
	label_load('%achieve_STAY',tar_num)
	return_bytes+=syscall('InputGetState')
	return_bytes+=push_ret()
	return_bytes+=bittest(1)
	return_bytes+=jmpset(['jz','%achieve_Ctrltest'])
	return_bytes+=pushint(1500)
	tar_num=off_num+len(return_bytes)
	label_load('%achieve_Ctrltest',tar_num)
	return_bytes+=pushint(480)
	return_bytes+=pushint(255)
	return_bytes+=pushint(0)
	return_bytes+=pushint(400)
	return_bytes+=pushnil(2)
	return_bytes+=syscall('MotionAlpha')
	tar_num=off_num+len(return_bytes)
	label_load('%achieve_WAIT_OUT',tar_num)
	return_bytes+=pushint(480)
	return_bytes+=syscall('MotionAlphaTest')
	return_bytes+=push_ret()
	return_bytes+=pushtrue()
	return_bytes+=eq_vm()
	return_bytes+=jmpset(['jz','%achieve_CLEANUP'])
	return_bytes+=syscall('ThreadNext')
	return_bytes+=jmpset(['jump','%achieve_WAIT_OUT'])
	tar_num=off_num+len(return_bytes)
	label_load('%achieve_CLEANUP',tar_num)
	return_bytes+=pushint(480)
	return_bytes+=pushint(0)
	return_bytes+=syscall('PrimSetDraw')
	return_bytes+=pushint(480)
	return_bytes+=syscall('PrimGroupOut')
	return_bytes+=pushint(480)
	return_bytes+=syscall('PrimSetNull')
	return_bytes+=pushint(480)
	return_bytes+=pushnil()
	return_bytes+=syscall('GraphLoad')
	return_bytes+=ret()
	return (return_bytes)

achieve_num=1
achieve_list={}
def achieve_load(graphname):
	global achieve_num
	off_num=int(base_off)+length_now
	achieve_list[achieve_num]=off_num
	return_bytes=function_def(0,0)
	achieve_global=2027+achieve_num
	return_bytes+=global_eq(achieve_global,0,f'%achieve_{achieve_num}_end')
	return_bytes+=pushstr('graph/')
	return_bytes+=pushstr(graphname)
	return_bytes+=add_vm()
	return_bytes+=call_function(achieve_main_offset)
	return_bytes+=global_set(achieve_global,1)
	tar_num=off_num+len(return_bytes)
	label_load(f'%achieve_{achieve_num}_end',tar_num)
	return_bytes+=ret()
	return_bytes+=ret()
	achieve_num+=1
	return (return_bytes)

def achieve_set(n):
	if n in achieve_list:
		return_bytes=call_function(achieve_list[n])
	else:
		return_bytes=b''
		print('成就数没这么大')
	return (return_bytes)

def line_to_hcb(script):
	global isstart
	global return_bytes
	global length_now
	global isend
	global new_off
	# 与分章版一致：剧本源文件可用 UTF-8 或 GBK，HCB 字符串仍由 pushstr 编码。
	with open(script,'rb') as f:
		raw=f.read()
	for encoding in ('utf-8-sig','gbk','gb18030'):
		try:
			lst=raw.decode(encoding).splitlines()
			break
		except UnicodeDecodeError:
			continue
	else:
		raise ValueError('无法识别剧本编码')
	for i,line in enumerate(lst):
		line=line.strip()
		if line.startswith('[') and line.endswith(']'):
			inputlist=line[1:-1].split(',')
			inputlist[0]=inputlist[0].strip().lower()
			if inputlist[0]=='cg':
				return_bytes+=cgset(inputlist[1:])
				length_now+=len(cgset(inputlist[1:]))
			elif inputlist[0]=='dia':
				result=diaset(inputlist[1:])
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0]=='bgm':
				return_bytes+=bgmset(inputlist[-1])
				length_now+=len(bgmset(inputlist[-1]))
			elif inputlist[0]=='msg':
				return_bytes+=msgset(inputlist[-1])
				length_now+=len(msgset(inputlist[-1]))
			elif inputlist[0]=='bg':
				return_bytes+=bgset(inputlist[1:])
				length_now+=len(bgset(inputlist[1:]))
			elif inputlist[0]=='se':
				return_bytes+=seset(inputlist[1:])
				length_now+=len(seset(inputlist[1:]))
			elif inputlist[0]=='cha':
				return_bytes+=chaset(inputlist[1:])
				length_now+=len(chaset(inputlist[1:]))
			elif inputlist[0]=='bs':
				result=bsset(inputlist[1:])
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0]=='bsfade':
				bsfade_result=bsfade()
				return_bytes+=bsfade_result
				length_now+=len(bsfade_result)
			elif inputlist[0]=='bs_ani':
				result=bs_ani(inputlist[1:])
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0]=='bs_color':
				result=bs_color(inputlist[1:])
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0]=='bs_fade':
				result=bs_fade(inputlist[1:])
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0]=='bs_move':
				result=bs_move(inputlist[1:])
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0]=='jump':
				return_bytes+=jmpset(inputlist)
				length_now+=len(jmpset(inputlist))
			elif inputlist[0]=='sel':
				result=selset(inputlist[1:])
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0]=='effect':
				result=effectset(inputlist[1:])
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0]=='wait':
				result=waitset(inputlist[1:])
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0]=='motion':
				result=motionset(inputlist[1:])
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0]=='v3d':
				result=v3dset(inputlist[1:])
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0]=='ef':
				result=efset(inputlist[1:])
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0]=='shake':
				result=shakeset(inputlist[1:])
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0]=='white':
				#背景调白
				return_bytes+=call_function(0x00005467)
				length_now+=5
			elif inputlist[0]=='black':
				return_bytes+=call_function(0x00005423)
				length_now+=5
			elif inputlist[0]=='bgmstop':
				if len(inputlist)==1:
					return_bytes+=pushnil()
					return_bytes+=call_function(0x00040695)
					length_now+=6
				else:
					result=bgmstop(inputlist[1])
					return_bytes+=result
					length_now+=len(result)
			elif inputlist[0]=='eyecatch':
				if len(inputlist)==1:
					return_bytes+=pushnil(5)
					return_bytes+=call_function(0x00036E7B)
					length_now+=10
				else:
					result=eyecatch(inputlist[1:])
					return_bytes+=result
					length_now+=len(result)
			elif inputlist[0]=='movie':
				return_bytes+=call_function(0x0008ABDA)
				length_now+=5
			elif inputlist[0]=='snow':
				result=snow_effect(inputlist[-1])
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0]=='endback':
				result=endback(inputlist[1])
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0]=='fog':
				result=fog()
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0] in ('global_set','global_table_set','global_add','global_minus','global_table_add','global_table_minus'):
				args=[x.strip() for x in inputlist[1:]]
				if inputlist[0]=='global_set':
					if len(args)==2 and args[1] not in ('nil','true'):
						args[1]=int(args[1])
					result=global_set(*args)
				else:
					handlers={'global_table_set':global_table_set,'global_add':global_add,
						'global_minus':global_minus,'global_table_add':global_table_add,
						'global_table_minus':global_table_minus}
					result=handlers[inputlist[0]](*args)
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0] in ('global_eq','global_comp','global_table_comp'):
				# [global_comp,槽号,比较方式,可选值,::标签]；表版在槽号后增加下标。
				args=[x.strip() for x in inputlist[1:]]
				target=args.pop()
				if not target.startswith('::') or len(target)==2:
					raise ValueError(f'第{i+1}行缺少跳转标签')
				if inputlist[0]=='global_eq':
					args.insert(1,'eq')
				compare=global_table_comp if inputlist[0]=='global_table_comp' else global_comp
				result=compare(*args,jztarget=target)
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0]=='test':
				testing_input=line[1:-1].split(',',1)
				result=eval(testing_input[-1])
				print(f'testing result={result}')
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0]=='cgload':
				if isstart==0:
					result=cgload(inputlist[-1])
					return_bytes+=result
					cg_offset=int(int(base_off)+length_now)
					cg_loaded[inputlist[-1].upper()]=cg_offset
					length_now+=len(result)
					#new_off+=len(result)
					print(cg_loaded)
					
			elif inputlist[0]=='chaload':
				if isstart==0:
					result=chaload(inputlist[1:])
					return_bytes+=result
					
					length_now+=len(result)
					#new_off+=len(result)
					print(cha_list)
			elif inputlist[0]=='bgload':
				if isstart==0:
					result=bgload(inputlist[1:])
					return_bytes+=result
					length_now+=len(result)
					#new_off+=len(result)
			elif inputlist[0]=='ssel':
				if isstart==0 and ssel_offset==0:
					result=ssel()
				elif isstart!=0 and ssel_offset!=0:
					result=call_function(ssel_offset)
				else:
					print('这个东西没被定义过啦')
					result=b''
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0]=='achieve':
				if isstart==0:
					result=achieve_main()
				else:
					result=achieve_set(int(inputlist[1]))
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0]=='achieve_load':
				result=achieve_load(inputlist[-1])
				return_bytes+=result
				length_now+=len(result)
			elif inputlist[0]=='start':
				isstart+=1
				new_off+=length_now
				return_bytes+=function_def(0,0)
				length_now+=3
				#return_bytes+=effectset([0,1000])
				#length_now+=len(effectset([0,1000]))
				
			elif inputlist[0]=='end':
				isend+=1
				end_bytes=build_ender_bytes()
				return_bytes+=end_bytes
				length_now+=len(end_bytes)
			else:
				continue
		elif line.startswith('::') and line[0]!='#':
			inputlabel=line.strip()
			label_offset_num=int(int(base_off)+length_now)
			label_load(inputlabel,label_offset_num)
		else:
			continue

#length_now=0
if __name__ == '__main__':
	return_bytes=b''
	#isstart=0
	#isend=0
	#script=input('输入待处理剧本文件名：')
	script='base/Script.txt'
	line_to_hcb(script)
	return_bytes=jmpreplace(return_bytes)
	with open('base/base.chb','rb') as g,open('.test.chb','wb') as h:
		oribytes=g.read()
		mainender=oribytes[int.from_bytes(oribytes[:4],'little'):]
		offset=int(base_off)+length_now
		h.write(offset.to_bytes(4,'little'))
		h.write(oribytes[4:int(base_off)].replace(int(base_off).to_bytes(4,'little'),int(new_off).to_bytes(4,'little')))
		h.write(return_bytes)
		h.write(mainender)
	#a=input('回车退出')