"""Create a native Dictionary.app bundle in a fresh build directory using Apple's DDK."""
import collections, html, os, plistlib, re, shutil, subprocess, sys, tempfile
from pathlib import Path

base=Path(__file__).resolve().parent
kit=Path(sys.argv[1]).resolve()
work=Path(tempfile.mkdtemp(prefix="airesearch-",dir=os.environ.get("TMPDIR","/private/tmp")))
print("Build directory",work,flush=True)
url='https://github.com/jiqizhixin/Artificial-Intelligence-Terminology-Database'
license_url='https://creativecommons.org/licenses/by-nc-sa/4.0/'
copyright='英汉人工智能词典。扩展词表改编自机器之心《人工智能术语库》，经筛选、修订及合并。CC BY-NC-SA 4.0。'
def esc(s):
    return html.escape(s,quote=False).replace('"','&quot;')
def norm(s):
    return ' '.join(s.strip().casefold().split())
def compact(s):
    return re.sub(r'[-–‐‑\s]+','',norm(s).replace("’","'"))
def alpha(s):
    return re.fullmatch('[A-Za-z0-9.]+',s) and 2<=len(s)<=10 and sum(c.isupper() for c in s)>=2
class Term:
    def __init__(self,e,z,c,d,a,n,ref=''):
        self.e,self.z,self.c,self.d,self.n,self.ref=e,z,c,d,n,ref
        self.keys={}
        self.add(e,*re.split('[、；/]',z),*a)
        self.abbr=next((x for x in a if alpha(x) and norm(x)!=norm(e)),'')
        self.related=[]
    def add(self,*keys):
        for k in keys:
            k=k.strip()
            if not k: continue
            self.keys.setdefault(norm(k),k)
            alt=re.sub('[‐‑–-]',' ',k)
            if alt!=k: self.keys.setdefault(norm(alt),alt)
            if re.search('[\u4e00-\u9fff]',k):
                self.keys.setdefault(norm(k.replace(' ','')),k.replace(' ',''))
items=[]
for f in 'foundations deep language agents retrieval research extra'.split():
    for line in (base/(f+'.txt')).read_text().splitlines():
        if not line.strip(): continue
        e,z,c,d,a,n=map(str.strip,line.split('|'))
        assert e and z and c and d, line
        items.append(Term(e,z,c,d,a.split(';'),n))
core=len(items)
direct={}
for t in items:
    for k in t.keys: direct.setdefault(compact(k),t)
for t in items: direct[compact(t.e)]=t
for line in (base/'related.txt').read_text().splitlines():
    rel=[direct[compact(x)] for x in line.split('|')]
    for t in rel:
        for u in rel:
            if t is not u and u not in t.related: t.related.append(u)
# Common spelling variants, redundant versions and known ambiguous abbreviations.
redirect={'00023':'Adam','00056':'ROC-AUC','00158':'BLEU','01562':'ROUGE','02400':'named entity recognition',
          '01143':'maximum a posteriori estimation','02373':'multilayer perceptron'}
redirect.update({'k-nearest neighbor method':'k-nearest neighbors','receiver operating characteristic':'ROC curve',
 'bootstrap aggregation':'bagging','root mean square errors':'root mean squared error',
 'sequence to sequence learning':'sequence-to-sequence','partially observable markov decision processes':'partially observable Markov decision process',
 'mask language modeling':'masked language modeling','random forest algorithm':'random forest'})
redirect.update({
 'bias in statistics':'bias','bias in affine function':'bias','the global minimum':'global minimum',
 'least square method':'least squares','automatic summarization':'summarization',
 'naive bayesian':'naive Bayes','word vector':'word embedding','continuous learning':'continual learning'})
fix={'Adaptive Boosting':'自适应提升算法','Davidon-Fletcher-Powell':'DFP 拟牛顿算法',
 'Delta-Bar-Delta':'Delta-Bar-Delta 自适应学习率算法','Harmony':'和谐度',
 'Karush–Kuhn–Tucker':'卡鲁什–库恩–塔克','Lipschitz':'利普希茨',
 'Maxout':'分组取最大值的激活函数','Softplus':'平滑的整流激活函数','Sphering':'球化、白化',
 'AlexNet':'AlexNet 卷积神经网络','Faber-Christensen-Huang-Lilienfeld':'FCHL 分子表示',
 'Ancestral Sampling':'祖先采样','Sparsity':'稀疏性','Language Modeling':'语言建模',
 'Deep Reinforcement Learning':'深度强化学习','Least Mean Squares':'最小均方算法',
 'Broyden–Fletcher–Goldfarb–Shanno':'BFGS 拟牛顿算法','L-BFGS':'有限内存 BFGS 算法',
 "Earth-Mover's Distance":'推土距离、地球移动距离',"Broyden's Algorithm":'布罗伊登算法',
 'Matrix Inversion':'矩阵求逆','Data Dredging':'数据窥探、数据钓鱼','Baseline Test':'基线测试',
 'Labeled':'已标注的','Non-Linearity':'非线性特性','Index of Matrix':'矩阵下标'}
plurals={'Expert Systems','Gaussian Kernels','Graphics Processing Units','Message Passing Neural Networks','Neural Turing Machines'}
seen={}
for line in (base/'aitd.psv').read_text().splitlines():
    ref,e,z,a=line.split('|')
    e=e.replace('，NER','').replace('’S ','’s ').strip()
    if ref in {'AITD-01150','AITD-02298','AITD-00144'}: continue
    if e=='Alexnet': e='AlexNet'
    if e=='Adaptive Boosting': a='AdaBoost'
    if e=='Davidon-Fletcher-Powell': a='DFP'
    if e=='Karush-Kuhn-Tucker Condition': a='KKT'
    if e=='LBP': e,a='Local Binary Pattern','LBP'
    if e in plurals and compact(e[:-1]) in seen:
        seen[compact(e[:-1])].add(e,*a.split('、'))
        continue
    if ref in {'AITD-01024','AITD-00739','AITD-00056'}: a=''
    if ' or ' in a: a=a.split(' or ')[-1]
    aliases=[x for x in a.split('、') if x.strip()]
    target=redirect.get(ref[5:],redirect.get(norm(e),e))
    match=direct.get(compact(target))
    if match:
        match.add(e,*aliases)
        if aliases and not match.abbr and alpha(aliases[0]) and norm(aliases[0])!=norm(match.e):
            match.abbr=aliases[0]
        continue
    if e in fix:
        z=fix[e]
    assert re.search('[一-龥]',z), (ref,e,z)
    if compact(e) in seen:
        old=seen[compact(e)]
        old.add(e,*aliases,*z.split('/'))
        if old.z!=z: old.z+='、'+z
        continue
    t=Term(e,z,'术语对照','',aliases,'',ref)
    items.append(t)
    seen[compact(e)]=t
# Only explicit, useful shared terms get multiple senses. A short disambiguation
# article lets the quick lookup panel show every sense even on first-hit clients.
index=collections.defaultdict(list)
for i,t in enumerate(items):
    t.uid='t%04d'%i
    for k in t.keys: index[k].append(t)
groups=collections.defaultdict(list)
for k,terms in index.items():
    groups[tuple(terms)].append(terms[0].keys[k])
ids={t:t.uid for t in items}
for seq,terms in enumerate(groups):
    for t in terms:
        if (t,) not in groups: ids[t]='m'+terms[0].uid+'x'+str(seq)
def prose(text):
    # Prefer breaking at the comma in short two-part definitions. The phrase
    # can still wrap normally if the panel is narrower than the phrase itself.
    if re.fullmatch(r'[一-龥]{6,18}，[一-龥]{6,18}。',text):
        left,right=text.split('，')
        return '<span class="clause">'+esc(left)+'，</span><span class="clause">'+esc(right)+'</span>'
    return esc(text)

def render_note(note,shared):
    priority=' d:priority="2"' if shared else ''
    marker='<span class="cue">▸</span> '
    if ' → ' not in note:
        return ' <p class="note"'+priority+'>'+marker+prose(note)+'</p>'
    # Match the two-line examples of the bilingual dictionary. Keep each
    # English expression and its own translation together in the same block.
    result=[]
    for pair in re.split(r'，(?=[a-zA-Z][^，]* → )',note):
        phrase,translation=pair.split(' → ',1)
        result.append(' <p class="note pair"'+priority+'>'+marker+
                      '<span class="phrase">'+esc(phrase)+'</span> '+
                      '<span class="translation">'+esc(translation)+'</span></p>')
    return ''.join(result)

def section(t,shared,number,show_title):
    # Give a long expansion less visual weight if its initials match the short form.
    head,alt=t.e,t.abbr
    initials=''.join(w[0] for w in re.findall('[A-Za-z0-9]+',head))
    if len(head)>23 and alt and norm(initials)==norm(alt): head,alt=alt,head
    title=esc(head)
    if alt and norm(alt)!=norm(head):
        modifier=' class="short"' if len(alt)<=10 else ''
        title+=' <small'+modifier+'>|&#160;'+esc(alt)+'&#160;|</small>'
    s='<div class="sense">'
    if show_title: s+='<h1>'+title+'</h1> '
    zh=esc(t.z.replace('/','、'))
    tag='<span class="tag">('+esc(t.c)+')</span> ' if t.c!=t.z else ''
    marker='<span class="num">'+chr(0x2460+number)+'</span> '
    s+='<div class="definition"><p class="zh" d:def="1">'+marker+tag+zh+' <d:def></d:def></p>'
    if t.d: s+=' <p class="meaning">'+prose(t.d)+'</p>'
    if t.n: s+=render_note(t.n,shared)
    links=t.related[:4]
    if not links and not t.d:
        parts=re.split(r'[- ]+',t.e)
        for i in (3,2,1):
            if len(parts)>i:
                u=direct.get(compact(' '.join(parts[-i:])))
                if u and len(u.e)>3 and u not in links and compact(u.e)==compact(' '.join(parts[-i:])):
                    links.append(u)
                    break
    if links and not shared:
        s+='<p class="links" d:priority="2">相关　'+'　'.join('<a href="x-dictionary:r:'+ids[u]+'">'+esc(u.e)+'</a>' for u in links)+'</p>'
    if t.ref:
        s+='<p class="source" d:priority="2"><a href="x-dictionary:r:front_back_matter">机器之心</a> · '+esc(t.ref)+'</p>'
    return s+'</div></div>'
xml=['<?xml version="1.0" encoding="UTF-8"?>','<d:dictionary xmlns="http://www.w3.org/1999/xhtml" xmlns:d="http://www.apple.com/DTDs/DictionaryService-1.0.rng">']
front='<d:entry id="front_back_matter" d:title="英汉人工智能词典"><d:index d:value="英汉人工智能词典"/><d:index d:value="词典说明"/><h1>英汉人工智能词典 <small>1.2.1</small></h1><p class="zh">机器学习、深度学习与大语言模型</p><p>可输入英文术语、缩写或中文译名。试试 RAG、梯度下降或 kernel。核心词条提供概念解释，标有“术语对照”的词条提供简明译名。</p><p class="note">英文原文有时包含多个词，请选中完整短语后查询。点按相关词可在词典内继续阅读。</p><p>核心释义由 AI 撰写。'+copyright+'</p><p><a href="'+url+'">原始词表</a>　<a href="'+license_url+'">许可说明</a></p></d:entry>'
xml.append(front)
queries=[]
for seq,(terms,keys) in enumerate(groups.items()):
    t=terms[0]
    shared=len(terms)>1
    uid='m'+t.uid+'x'+str(seq) if shared else t.uid
    title=keys[0] if shared else t.e
    indices=''.join('<d:index d:value="'+esc(k)+'"/>' for k in keys)
    same_head=len({norm(u.e) for u in terms})==1
    article='  '.join(section(u,shared,i,not same_head or i==0) for i,u in enumerate(terms))
    xml.append('<d:entry id="'+uid+'" d:title="'+esc(title)+'">'+indices+article+'</d:entry>')
    for k in keys: queries.append(k)
xml.append('</d:dictionary>')
data='\n'.join(xml)+'\n'
assert set(re.findall('x-dictionary:r:([^"]+)',data))<=set(re.findall('entry id="([^"]+)',data))
(work/'AI.xml').write_text(data)
(work/'queries').write_text('\n'.join(queries)+'\n')
(work/'expected').write_text(''.join(k+'\t'+'\t'.join(t.z.replace('/','、') for t in index[norm(k)])+'\n' for k in queries))
info=dict(CFBundleDevelopmentRegion='English',CFBundleName='英汉人工智能词典',CFBundleDisplayName='英汉人工智能词典',
 CFBundleIdentifier='local.airesearch.dictionary.en-zh',CFBundleShortVersionString='1.2.1',CFBundleVersion='4',
 DCSDictionaryManufacturerName='英汉人工智能词典',DCSDictionaryCopyright=copyright,DCSDictionaryUseSystemAppearance=True,
 DCSDictionaryPreviewMarkupVersion=1,DCSDictionaryFrontMatterReferenceID='front_back_matter',
 DCSDictionaryLanguages=[dict(DCSDictionaryIndexLanguage=x,DCSDictionaryDescriptionLanguage=y) for x,y in [('en','zh-Hans'),('zh-Hans','en')]])
(work/'Info.plist').write_bytes(plistlib.dumps(info))
print(core,'explained senses,',len(items)-core,'glosses,',len(items),'total senses,',len(groups),'articles,',len(queries),'queries,',sum(bool(t.n) for t in items),'notes',flush=True)
(work/'counts.txt').write_text(f'{core} explained senses, {len(items)-core} glosses, {len(items)} total senses, {len(queries)} queries, {sum(bool(t.n) for t in items)} notes\n')
(work/'definitions').write_text(''.join(t.e+'\t'+t.d+'\n' for t in items if t.d))
env=dict(os.environ)
if len(sys.argv)>2: env['XML_CATALOG_FILES']=str(Path(sys.argv[2]).resolve())
env.pop('DICT_DEV_KIT_OBJ_DIR',None)
subprocess.run([str(kit/'bin/build_dict.sh'),'-v','10.11','AIResearch','AI.xml',str(base/'style.css'),'Info.plist'],cwd=work,env=env,check=True)
pkg=(work/'objects/AIResearch.dictionary').rename(work/'objects/英汉人工智能词典.dictionary')
shutil.copyfile(base/'AITD-LICENSE.md',pkg/'Contents/Resources/AITD-LICENSE.txt')
shutil.copyfile(base.parent/'NOTICE.md',pkg/'Contents/Resources/NOTICE.md')
print(pkg)
