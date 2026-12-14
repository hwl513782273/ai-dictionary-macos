"""Run on macOS with verify.py BUILD_DIRECTORY PATH_TO_DICTIONARY."""
from pathlib import Path
import plistlib,re,subprocess,sys,tempfile
base=Path(__file__).resolve().parent
work,pkg=map(lambda p:Path(p).resolve(),sys.argv[1:])
info=plistlib.loads((pkg/'Contents/Info.plist').read_bytes())
assert info['CFBundleIdentifier']=='local.airesearch.dictionary.en-zh'
assert info['CFBundleName']==info['CFBundleDisplayName']=='英汉人工智能词典'
resources=pkg/'Contents/Resources'
for f in ['Body.data','KeyText.index','KeyText.data','EntryID.index','EntryID.data','DefaultStyle.css','AITD-LICENSE.txt']:
    assert (resources/f).stat().st_size>0,f
refs=set(re.findall('x-dictionary:r:([^"]+)',(work/'AI.xml').read_text()))
compiled={l.split()[0] for l in (work/'objects/referred_entry_body_list.txt').read_text().splitlines()}
assert not refs-compiled,refs-compiled
expected=[l.split('\t') for l in (work/'expected').read_text().splitlines()]
definitions=[l.split('\t') for l in (work/'definitions').read_text().splitlines()]
more={'英汉人工智能词典':'机器学习、深度学习与大语言模型','词典说明':'机器之心',"Occam’s Razor":'奥卡姆剃刀',
      'ATTENTION':'注意力机制','rag':'检索增强生成','Logits':'未归一化分数','Kernel':'卷积核',
      'GRPO':'群体相对策略优化','retrieval augmented generation':'检索增强生成',
      'gradient descent':'梯度下降','self-attention':'自注意力',
      'CV':'交叉验证','kernel':'核函数','词元':'token','特征向量':'feature vector',
      'alias_not_in_this_dictionary_312':''}
queries=list(dict.fromkeys([l[0] for l in expected]+list(more)))
with tempfile.TemporaryDirectory() as t:
    binary=str(Path(t)/'lookup')
    subprocess.run(['clang','-fobjc-arc','-framework','CoreServices','-framework','Foundation',str(base/'lookup.m'),'-o',binary],check=True)
    actual=subprocess.run([binary,str(pkg)],input='\n'.join(queries)+'\n',text=True,stdout=subprocess.PIPE,check=True)
    data=dict(l.split('\t',1) for l in actual.stdout.splitlines())
    assert len(data)==len(queries)
    for k,*values in expected+definitions+list(more.items()):
        assert all(v in data[k] for v in values),(k,values,data[k])
    assert not data['alias_not_in_this_dictionary_312']
print('Verified bundle',info['CFBundleName'],info['CFBundleShortVersionString'])
print((work/'counts.txt').read_text().strip())
print(f'{len(expected)} lookups matched expected translations, {len(definitions)} definitions matched, {len(refs)} referenced targets indexed.')
print('Spot checks for punctuation, capitalization, shared terms and an absent query passed.')
