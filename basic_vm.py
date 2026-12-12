import struct
str_code='gbk'
#0x01函数初始化
argnum=0
localnum=0
def function_def(n1=0,n2=0):
	global argnum
	global localnum
	#n1为外部入参数量，n2为临时设定变量数量
	return_bytes=b''
	if type(n1)!=int or type(n2)!=int:
		print('需要输入整数')
		return(return_bytes)
	else:
		if n1>100 or n2>100:
			print('数量太大了')
			return(return_bytes)
	
	argnum=n1
	localnum=n2
	return_bytes=b'\x01'
	return_bytes+=n1.to_bytes()
	return_bytes+=n2.to_bytes()
	return (return_bytes)

#0x02函数调用
def call_function(input_function_off):
	return_bytes=b''
	
	try:
		func_off=int(input_function_off)
		return_bytes+=b'\x02'
		return_bytes+=func_off.to_bytes(4,'little')
	except Exception as e:
		print('输入的不是正确的地址')
	return(return_bytes)


#0x03syscall调用
base_hcb='base/base.chb'
#写入syscall表
with open(base_hcb,'rb') as basehcb:
	data=basehcb.read()
	a=data[0:4]
	a_num=int.from_bytes(a,'little')
	offset=a_num+10
	title_length=data[offset]
	offset+=(title_length+1)
	syscall_count=int.from_bytes(data[offset:offset+2],'little')
	offset+=2
	syscall_list=[]
	for _ in range(syscall_count):
		offset += 1
		name_length = data[offset]
		offset += 1
		raw_name = data[offset:offset + name_length]
		offset += name_length
		# 删除结尾0x00后解码。
		syscall_list.append(
			raw_name.rstrip(b"\x00").decode(str_code)
		)
def syscall(in_put):
	return_bytes=b''
	if in_put in syscall_list:
		return_bytes+=b'\x03'
		syscall_num=syscall_list.index(in_put)
		return_bytes+=syscall_num.to_bytes(2,'little')
	else:
		try:
			n=int(in_put)
			return_bytes+=b'\x03'
			return_bytes+=n.to_bytes(2,'little')
		except Exception as e:
			print('输出了错误的syscall编号或具体名称')
	return (return_bytes)

#0x04直接返回
def ret():
	return_bytes=b'\x04'
	return(return_bytes)

#0x05带值返回
def ret_v():
	return_bytes=b'\x05'
	return(return_bytes)

#0x06与0x07，跳转设置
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

#连续写入0x08
def pushnil(n=1):
	try:
		nil_num=int(n)
	except Exception as e:
		raise(f'需要写入一个整数，当前写入内容为{n}')
	if nil_num<1:
		nil_num=1
	nil_bytes=b'\x08'
	return_bytes=nil_bytes*nil_num
	return(return_bytes)
	
#0x09
def pushtrue():
	return(b'\x09')

#0x0A,0x0B,0x0C，带符号整数写入
def pushint(inputint):
	return_bytes=b''
	iint=int(inputint)
	if -128<=iint<=127:
		return_bytes+=b'\x0c'
		return_bytes+=iint.to_bytes(1,'little',signed=True)
	elif -32768<=iint<=32767:
		return_bytes+=b'\x0b'
		return_bytes+=iint.to_bytes(2,'little',signed=True)
	elif -2147483648<=iint<=2147483647:
		return_bytes+=b'\x0a'
		return_bytes+=iint.to_bytes(4,'little',signed=True)
	else:
		print('输入数字过大，请检查')
		return(return_bytes)
	return(return_bytes)

#0x0D，浮点数输入

def push_float(inputfloat):
	return_bytes=b''
	try:
		return_bytes+=b'\x0D'
		value=float(inputfloat)
		return_bytes+=struct.pack('<f',value)
	except Exception as e:
		print('输入的不是浮点数')
	return(return_bytes)

#0x0E，字符串写入
def pushstr(inputtext):
	return_bytes=b''
	try:
		str_bytes=inputtext.encode(str_code)
	except Exception as e:
		print(f'在“inputtext”中含有{str_code}不支持的字符')
		return (return_bytes)
	length=len(str_bytes)+1
	if length>255:
		print('字符串过长')
	else:
		return_bytes+=b'\x0e'
		return_bytes+=length.to_bytes()
		return_bytes+=str_bytes
		return_bytes+=b'\x00'
	return(return_bytes)

#0x0F，以全局变量为入参
def pushglobal(n):
	return_bytes=b''
	iint=int(n)
	if 0<=iint<32767:
		return_bytes+=b'\x0F'
		return_bytes+=iint.to_bytes(2,'little')
	else:
		print('数字过大')
	return (return_bytes)

#0x10调用栈上内容
def push_stack(s):
	global argnum
	global localnum
	return_bytes=b''
	#s为'a1'或者'l0'
	if s[0]=='a':
		if int(s[1:])<=argnum:
			n_input=254+int(s[1:])-argnum
		else:
			print('超出范围了')
			n_input=254
	elif s[0]=='l':
		if int(s[1:])<localnum:
			n_input=int(s[1:])
		else:
			print('超出范围了')
			n_input=0
	return_bytes+=b'\x10'
	return_bytes+=n_input.to_bytes()
	return return_bytes

#0x11，全局变量表调用
def push_global_table(global_num,index_num):
	try:
		i=int(index_num)
		g=int(global_num)
	except Exception as e:
		print('需要输入正整数')
	if i<0 or g<0:
		print('需要输入正整数')
	if i>500 or g>30000:
		print('需要在合理的大小范围内')
	
	return_bytes=b''
	return_bytes+=pushint(i)
	return_bytes+=b'\x11'
	return_bytes+=g.to_bytes(2,'little')
	return (return_bytes)


#0x12，局部变量表调用
def push_local_table(local_num,index_num):
	try:
		i=int(index_num)
		l=int(local_num)
	except Exception as e:
		print('需要输入正整数')
	if i<0 or l<0:
		print('需要输入正整数')
	if i>100 or l>100:
		print('需要在合理的大小范围内')
	
	return_bytes=b''
	return_bytes+=pushint(i)
	return_bytes+=b'\x12'
	return_bytes+=l.to_bytes()
	return (return_bytes)

#0x13栈顶复制
def push_top():
	return(b'\x13')
#0x14，pushreturn
def push_ret():
	return(b'\x14')

#0x15，写入全局变量
def popglobal(n):
	return_bytes=b''
	try:
		global_num=int(n)
	except Exception as e:
		raise(f'需要写入一个整数，当前写入内容为{n}')
	return_bytes+=b'\x15'
	return_bytes+=global_num.to_bytes(2,'little')
	return(return_bytes)
	
#0x16写入栈
def popstack(s):
	global argnum
	global localnum
	return_bytes=b''
	#s为'a1'或者'l0'
	if s[0]=='a':
		if int(s[1:])<=argnum:
			n_input=254+int(s[1:])-argnum
		else:
			print('超出范围了')
			n_input=254
	elif s[0]=='l':
		if int(s[1:])<localnum:
			n_input=int(s[1:])
		else:
			print('超出范围了')
			n_input=0
	return_bytes+=b'\x16'
	return_bytes+=n_input.to_bytes()
	return return_bytes

#0x17全局变量表写入
#用法是pushint  pushvalue 0x17 global_table_num
def pop_global_table(global_num):
	return_bytes=b''
	try:
		global_num=int(global_num)
	except Exception as e:
		raise(f'需要写入一个整数，当前写入内容为{global_num}')
	return_bytes+=b'\x17'
	return_bytes+=global_num.to_bytes(2,'little')
	return(return_bytes)

#0x18局部变量表写入
def pop_local_table(local_num):
	return_bytes=b''
	try:
		local_num=int(local_num)
	except Exception as e:
		raise(f'需要写入一个整数，当前写入内容为{local_num}')
	if local_num>100:
		print('整数过大')
	return_bytes+=b'\x18'
	return_bytes+=local_num.to_bytes()
	return(return_bytes)

##
#0x19取负
def neg_vm():
	return(b'\x19')
#0x1A求和
def add_vm():
	return(b'\x1A')
#0x1B求差
def minus_vm():
	return(b'\x1B')
#0x1C乘积
def times_vm():
	return(b'\x1C')
#0x1D求商
def div_vm():
	return(b'\x1D')
#0x1E求模
def mod_vm():
	return(b'\x1E')
#0x1Fbittest
def bittest(n):
	return_bytes=b''
	try :
		if 0<= int(n) <= 31:
			return_bytes+=pushint(n)
			return_bytes+=b'\x1F'
		else:
			print('请输入0-31之间的整数')
	except Exception as e:
		print('请输入0-31之间的整数')
	return (return_bytes)
#0x20与
def and_vm():
	return(b'\x20')
#0x21或
def or_vm():
	return(b'\x21')
#0x22是否相等
def eq_vm():
	return(b'\x22')
#0x23是否不等
def neq_vm():
	return(b'\x23')
#0x24是否大于
def greater_vm():
	return(b'\x24')
#0x25是否大于等于
def greater_eq_vm():
	return(b'\x25')
#0x26是否小于
def lesser_vm():
	return(b'\x26')
#0x27是否小于等于
def lesser_eq_vm():
	return(b'\x27')

#基本vm附带内容
def global_set(global_num,n=0):
	#写入全局变量
	return_bytes=b''
	if type(n) == int:
		return_bytes+=pushint(n)
	elif n =='nil' :
		return_bytes+=pushnil()
	elif n == 'true':
		return_bytes+=pushtrue()
	else:
		return_bytes+=pushnil()
	return_bytes+=popglobal(global_num)
	return(return_bytes)

def global_table_index_set(global_num,index_num,n=0):
	return_bytes=b''
	return_bytes+=pushint(index_num)
	if type(n) == int:
		return_bytes+=pushint(n)
	elif n =='nil' :
		return_bytes+=pushnil()
	elif n == 'true':
		return_bytes+=pushtrue()
	else:
		return_bytes+=pushnil()
	return_bytes+=pop_global_table(global_num)
	return(return_bytes)

def local_table_index_set(local_num,index_num,n=0):
	return_bytes=b''
	return_bytes+=pushint(index_num)
	if type(n) == int:
		return_bytes+=pushint(n)
	elif n =='nil' :
		return_bytes+=pushnil()
	elif n == 'true':
		return_bytes+=pushtrue()
	else:
		return_bytes+=pushnil()
	return_bytes+=pop_local_table(global_num)
	return(return_bytes)

basic_input={
	'Nil':'pushnil()',
	'True':'pushtrue()',
	'int':'pushint()',
	'str':'pushstr()'
	}
def global_eq(global_num,in_put,jztarget):
	#全局变量比对指定量，并进行跳转
	return_bytes=b''
	if in_put == 'nil':
		return_bytes+=pushnil()
	else:
		return_bytes+=pushint(int(in_put))
	
	return_bytes+=pushglobal(global_num)
	return_bytes+=b'\x22'
	return_bytes+=jmpset(['jz',jztarget])
	return(return_bytes)