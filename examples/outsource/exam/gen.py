"""gen.py: five chores with a known answer. The answers are written here first, before any model sees a file. Needs pricing.md (see ../README.md). -> job*.txt, truth.json"""
import json,random,re
R=random.Random(1228); T={}
# 1 pull a table out of a long page: 24 rows, 5 prices each
rows={}; inside=False
for l in open('pricing.md',encoding='utf8'):
    if l.startswith('| Model | Base input'): inside=True; continue
    if inside and not l.startswith('|'): break
    if inside and l.startswith('| Claude'):
        c=[x.strip() for x in re.sub(r'\]\([^)]*\)',']',re.sub(r'<sup>.*?</sup>','',l)).strip().strip('|').split('|')]; rows[re.sub(r'\s*\(\[.*','',c[0]).strip()]=[float(x.replace('$','').split()[0]) for x in c[1:]]
T['1']=rows
# 2 sort messages into five drawers
M={'退款':['买大了一码，能不能把钱退给我','同一笔扣了我两次，多的那次什么时候还','不想要了，还没拆，怎么把钱要回来','说好的差价补给我，三天了没见到','取消了订单，可是卡上没动静','东西是坏的，我不换，我要钱','会员我上个月就关了，这个月怎么又收我的，还给我'],
'登录':['验证码一直收不到','换了手机号，进不去了','它说密码不对，可我昨天还用这个','一打开就让我重新输账号，一天八回','老人家的号，忘了用哪个邮箱注册的','提示我在别的设备上，把我踢出来了','指纹突然不认我了'],
'物流':['显示签收了，可我没拿到','卡在中转站四天没动了','能不能改成送到公司','快递说我家没人，我一整天都在','明天要出门，今天能到吗','箱子压扁了，还没拆，先跟你们说一声','寄到旧地址了，能追回来吗'],
'发票':['抬头写错了，少一个字','公司报销要纸质的，能寄吗','税号填哪里','上个月那几单，能不能开在一张上','下载下来是空白的 PDF，财务不收','开成个人的了，要改成公司','电子的那张，发我邮箱就行'],
'夸奖':['客服小姑娘特别耐心，给她加鸡腿','用了三年，没出过毛病','比我想的好，已经推荐给同事了','包装舍不得扔','第二次买了，还是稳','半夜问都有人回，服气','我妈说这是我买过最靠谱的东西']}
L=[(k,s) for k,v in M.items() for s in v]; R.shuffle(L); open('job2.txt','w').write('\n'.join(f'{i+1}. {s}' for i,(k,s) in enumerate(L))+'\n'); T['2']=[k for k,s in L]
# 3 find the same story told twice: 6 pairs among 60 titles
P=[
    ('我让 AI 替我交易了两周，赚了多少', '两个星期，我把下单交给 AI，结果如何'),
    ('一句话把额度烧光，原因在这', '为什么你的额度一天就没了，只因一句话'),
    ('三个 AI 抢一台打印机', '一台打印机，三个 AI 同时要用'),
    ('AI 给我写了封道歉信', '我收到了 AI 的认错信'),
    ('半夜三点，程序自己停了', '凌晨它一声不响，罢工了'),
    ('回测赚五亿，换新数据只剩零头', '策略在旧数据上赚翻，新数据上几乎归零'),
]
O=[
    '怎么给猫剪指甲', '第一次做提拉米苏', '搬家前要扔掉的十样东西', '五分钟看懂复利', '租房合同里的三个坑', '雨天开车要注意什么', '把旧手机变成监控',
    '学吉他的第一个月', '为什么面包发不起来', '阳台种番茄全记录', '跑步膝盖疼怎么办', '二手相机怎么挑', '一个人去冰岛', '给爸妈选手机',
    '咖啡豆保存多久', '修一把吱呀响的椅子', '从零学游泳', '冬天皮肤干怎么救', '家里断网先查什么', '打印照片选什么纸', '自行车换胎',
    '怎么跟房东谈降租', '用 Excel 做家庭账本', '面试前一晚做什么', '给孩子讲月食', '一锅出的懒人饭', '旧毛衣改抱枕', '洗衣机有味道',
    '三天背完两百个单词', '如何拍好夜景', '把书架装正', '在家磨菜刀', '第一次露营清单', '怎么拒绝加班', '种一盆不会死的植物',
    '学会看体检报告', '给电脑清灰', '坐飞机耳朵疼', '做一碗牛肉面', '退休的人怎么学剪辑', '冰箱除味', '买保险前问的五句话',
    '怎么写请假条', '在海边捡石头', '给狗洗澡不打架', '练字一百天', '修好一个水龙头', '怎样睡得更沉',
]
A=[(x,i) for i,p in enumerate(P) for x in p]+[(o,None) for o in O]; R.shuffle(A); assert len(A)==60; open('job3.txt','w').write('\n'.join(f'{i+1}. {s}' for i,(s,k) in enumerate(A))+'\n'); T['3']=sorted(sorted(i+1 for i,(s,k) in enumerate(A) if k==j) for j in range(6))
# 4 ten questions on the same long page, two of them have no answer in it
T['4']={'q1':'1550','q2':'0.05','q3':'10','q4':'50','q5':'5','q6':'2','q7':'1.1','q8':'5','q9':None,'q10':None}
# 5 add up a diary, 40 lines, 4 purses
W={'吃':['早饭','拉面','买菜','奶茶','同事聚餐','水果'],'车':['加油','停车','地铁','打车','洗车'],'家':['电费','洗衣液','灯泡','垃圾袋','修水管'],'书':['二手书','电子书','杂志','练习册']}
S={k:0 for k in W}; D=[]
for i in range(40):
    k=R.choice(list(W)); a=R.randint(3,240)+R.choice([0,.5,.8]); S[k]+=a; w=R.choice(W[k]); D.append(R.choice([f'12月{1+i*28//40}号，{w}，{a:g}',f'{w}花了 {a:g} 块',f'{a:g}，{w}',f'今天{w}，付了 {a:g}']))
open('job5.txt','w').write('\n'.join(D)+'\n'); T['5']={k:round(v,1) for k,v in S.items()}
json.dump(T,open('truth.json','w'),ensure_ascii=False,indent=1); print(len(rows),'rows',T['3'],T['5'])
