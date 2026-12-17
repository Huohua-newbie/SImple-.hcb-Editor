import struct
from pathlib import Path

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
    address = int(input_function_off, 16) if isinstance(input_function_off,str) else int(input_function_off)
    return bytes([2]) + address.to_bytes(4,'little')

def configure(data, encoding='gbk'):
    global syscall_list, str_code
    pos = int.from_bytes(data[:4], 'little') + 10
    pos += 1 + data[pos]
    count = int.from_bytes(data[pos:pos+2], 'little')
    pos += 2
    names = []
    for _ in range(count):
        length = data[pos+1]
        pos += 2
        names.append(data[pos:pos+length].rstrip(bytes(1)).decode(encoding))
        pos += length
    syscall_list, str_code = names, encoding

syscall_list = []

def syscall(in_put):
    if not syscall_list:
        configure((Path(__file__).resolve().parent / 'base' / 'new_base.chb').read_bytes())
    idx = syscall_list.index(in_put) if in_put in syscall_list else int(in_put)
    if not 0 <= idx < len(syscall_list):
        raise ValueError(in_put)
    return bytes([3]) + idx.to_bytes(2, 'little')

#0x04直接返回
def ret():
	return_bytes=b'\x04'
	return(return_bytes)

#0x05带值返回
def ret_v():
	return_bytes=b'\x05'
	return(return_bytes)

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
def push_i16(inputint):
	"""强制使用 0x0B + signed i16，适用于等长补丁。"""
	return b'\x0B' + int(inputint).to_bytes(2,'little',signed=True)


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
		raise OverflowError(iint)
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
    data = inputtext.encode(str_code) + bytes(1)
    if len(data) > 255 or 0 in data[:-1]:
        raise ValueError('HCB 字符串长度或内容无效')
    return bytes([14,len(data)]) + data

def pushglobal(n):
    return bytes([15]) + int(n).to_bytes(2,'little')

#0x10调用栈上内容
def push_stack_offset(offset):
	return b'\x10' + int(offset).to_bytes(1,'little',signed=True)

def push_stack(s):
	global argnum
	global localnum
	#s为'a1'或者'l0'
	if s[0]=='a':
		n_input=254+int(s[1:])-argnum
	elif s[0]=='l':
		n_input=int(s[1:])
	return b'\x10' + n_input.to_bytes()

#0x11，全局变量表调用
def push_global_table(global_num,index_num=None):
	"""读取全局表；index_num=None 时索引应已位于 VM 栈顶。"""
	g=int(global_num)
	return_bytes=b''
	if index_num is not None:
		return_bytes+=pushint(int(index_num))
	return_bytes+=b'\x11'
	return_bytes+=g.to_bytes(2,'little')
	return (return_bytes)


#0x12，局部变量表调用
def push_local_table(local_num,index_num=None):
	"""读取局部表；index_num=None 时索引应已位于 VM 栈顶。"""
	l=int(local_num)
	return_bytes=b''
	if index_num is not None:
		return_bytes+=pushint(int(index_num))
	return_bytes+=b'\x12'
	return_bytes+=l.to_bytes(1,'little',signed=True)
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
def pop_stack_offset(offset):
	return b'\x16' + int(offset).to_bytes(1,'little',signed=True)

def popstack(s):
	global argnum
	global localnum
	#s为'a1'或者'l0'
	if s[0]=='a':
		n_input=254+int(s[1:])-argnum
	elif s[0]=='l':
		n_input=int(s[1:])
	return b'\x16' + n_input.to_bytes()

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
	return_bytes+=pop_local_table(local_num)
	return(return_bytes)

COMPARE = {'eq': eq_vm, 'neq': neq_vm,
           'larger': greater_vm, 'lesser': lesser_vm}


def _value(n):
    if n is None or n == 'nil':
        return pushnil()
    if n is True or n == 'true':
        return pushtrue()
    return pushint(int(n))


def global_set(global_num, n=0):
    return _value(n) + popglobal(global_num)


def global_table_set(global_num, index_num, n=0):
    return pushint(index_num) + _value(n) + pop_global_table(global_num)


def _jump(op, target):
    return bytes([op]) + int(target).to_bytes(4, 'little')


def jump(target):
    return _jump(0x06, target)


def jz(target):
    return _jump(0x07, target)


def _compare(lhs, comp_kind, n, jztarget):
    # 先压变量再压常量，不能照搬旧 global_eq 的反向顺序。
    result = lhs + _value(n) + COMPARE[comp_kind]()
    return result if jztarget is None else result + jz(jztarget)


def global_comp(global_num, comp_kind, n=0, jztarget=None):
    return _compare(pushglobal(global_num), comp_kind, n, jztarget)


def global_table_comp(global_num, index_num, comp_kind, n=0, jztarget=None):
    return _compare(push_global_table(global_num, index_num), comp_kind, n, jztarget)


def _change(g, index, op, n):
    if index is None:
        return pushglobal(g) + pushint(n) + op() + popglobal(g)
    # 读表消耗一次索引，另留一个给写表：[i, i] -> [i, old] -> [i, new] -> []。
    return (pushint(index) + push_global_table(g, index)
            + pushint(n) + op() + pop_global_table(g))


def global_add(global_num, n=1):
    return _change(global_num, None, add_vm, n)


def global_minus(global_num, n=1):
    return _change(global_num, None, minus_vm, n)


def global_table_add(global_num, index_num, n=1):
    return _change(global_num, index_num, add_vm, n)


def global_table_minus(global_num, index_num, n=1):
    return _change(global_num, index_num, minus_vm, n)


def story_label(name):
    if not isinstance(name, str) or not name.startswith('::') or not name[2:].strip():
        raise ValueError(f'剧情目标必须是非空 ::标签，收到 {name!r}')
    return name


def _check_label(name):
    if isinstance(name, str) and name.startswith('%') and name[1:].strip():
        return
    story_label(name)


class Labels:
    """一次构建一个实例。跨章节时共用，全部章节完成后再回填。"""
    def __init__(self, base_off):
        self.base = base_off
        self.code = bytearray()
        self.targets = {}
        self.fixups = []

    def mark(self, name, offset=0):
        _check_label(name)
        if name in self.targets:
            raise ValueError(f'重复标签：{name}')
        self.targets[name] = self.base + len(self.code) + offset

    def branch(self, emit, name):
        self.code.extend(self.reference(emit, name))

    def reference(self, emit, name, offset=0):
        _check_label(name)
        self.fixups.append((len(self.code) + offset + 1, name))
        return emit(0)

    def finish(self):
        out = self.code.copy()
        for pos, name in self.fixups:
            if name not in self.targets:
                raise ValueError(f'未定义标签：{name}')
            out[pos:pos+4] = self.targets[name].to_bytes(4, 'little')
        return bytes(out)


OPS = {fn.__name__: fn for fn in (global_set, global_table_set, global_add,
       global_minus, global_table_add, global_table_minus, ret)}
COMPS = {'global_comp': global_comp, 'global_table_comp': global_table_comp}


def emit_line(ctx, line):
    line = line.strip()
    if not line:
        return
    if line.startswith('::'):
        ctx.mark(story_label(line))
        return
    if not (line.startswith('[') and line.endswith(']')):
        raise ValueError(line)
    cmd, *args = (x.strip() for x in line[1:-1].split(','))
    if cmd == 'global_eq':
        cmd = 'global_comp'
        args.insert(1, 'eq')
    if cmd in COMPS:
        target = args.pop()
        if len(args) not in ((2, 3) if cmd == 'global_comp' else (3, 4)):
            raise ValueError('比较参数数量错误')
        ctx.code.extend(COMPS[cmd](*args))
        ctx.branch(jz, story_label(target))
    elif cmd in ('jump', 'jz'):
        target, = args
        ctx.branch(jump if cmd == 'jump' else jz, story_label(target))
    else:
        ctx.code.extend(OPS[cmd](*args))


def compile_lines(lines, base_off=0):
    ctx = Labels(base_off)
    for i, line in enumerate(lines, 1):
        try:
            emit_line(ctx, line)
        except (ValueError, KeyError, TypeError, IndexError, OverflowError) as exc:
            raise ValueError(f'第 {i} 行 {line.strip()}：{exc}') from exc
    return ctx.finish()



global_table_index_set = global_table_set

def global_eq(global_num, in_put, jztarget):
    return global_comp(global_num, 'eq', in_put, jztarget)
