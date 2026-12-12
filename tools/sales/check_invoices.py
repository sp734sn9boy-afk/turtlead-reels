import openpyxl,glob,os,re,sys,datetime as dt
CIRC='①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳㉑㉒㉓㉔㉕㉖㉗㉘㉙㉚㉛㉜㉝㉞㉟㊱㊲㊳㊴㊵㊶㊷㊸㊹㊺㊻㊼㊽㊾㊿'
def num_of(sn):
    s=sn.replace('請求書','').strip()
    if s and s[0] in CIRC: return CIRC.index(s[0])+1
    m=re.match(r'\d+',s); return int(m[0]) if m else None
def std(r):
    S='売上管理表!'
    return {'B3':f'={S}E{r}','K11':f'={S}L{r}','C15':f'={S}A{r}','B17':f'={S}F{r}','D17':f'={S}B1','G17':f'={S}C3',
            'L17':1,'M17':'=O17/1.1','O17':f'={S}H{r}','O30':'=M17','O31':'=+O30*0.1','O32':'=O31+O30','E11':'=O32',
            'O3':f'={S}F6','O4':f'={S}G6'}
MAIN={'I3':'=COUNTA(H9:H70)','J3':'=SUM(H9:H70)','N3':'=I3-O3','O3':'=COUNTIF(P9:P70,"<>0")','N5':'=SUM(O9:O70)','O5':'=SUM(P9:P70)'}
base=dt.date(1899,12,30)
for p in sorted(glob.glob(sys.argv[1]+'/*.xlsx')):
    n=os.path.basename(p)[:-5]
    if '売上まとめ' in n or '契約一覧' in n or '漏れ' in n: continue
    wb=openpyxl.load_workbook(p); wv=openpyxl.load_workbook(p,data_only=True)
    if '売上管理表' not in wb.sheetnames: continue
    ws=wb['売上管理表']; probs=[]
    for k,v in MAIN.items():
        if str(ws[k].value).replace(' ','')!=str(v): probs.append(f'管理表{k}={ws[k].value!r}')
    last=0
    for r in range(9,71):
        if ws[f'E{r}'].value or ws[f'H{r}'].value: last=r
        pv=ws[f'P{r}'].value
        if pv!=f'=H{r}-O{r}': probs.append(f'管理表P{r}={pv!r}')
    f6,g6=wv['売上管理表']['F6'].value,wv['売上管理表']['G6'].value
    probs.append(f'請求日F6={f6} 支払期日G6={g6}')
    inv={}
    for sn in wb.sheetnames[1:]:
        k=num_of(sn)
        if k: inv[k]=sn
    for k in range(1,last-8+1):
        if k not in inv: probs.append(f'請求書{k}がない'); continue
        s=wb[inv[k]]; sv=wv[inv[k]]; bad=[]
        for c,v in std(8+k).items():
            if s[c].value!=v: bad.append(f'{c}={s[c].value!r}')
        errs=[c.coordinate for row in sv.iter_rows(max_row=40) for c in row if isinstance(c.value,str) and c.value.startswith('#')]
        if bad or errs: probs.append(f'{inv[k]}: '+' '.join(bad)+(' エラー:'+','.join(errs) if errs else ''))
    print('###',n,'(行',last-8,')'); [print('   ',x) for x in probs]
