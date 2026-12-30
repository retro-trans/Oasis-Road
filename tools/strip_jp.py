"""Write the committable copies of the translation:  python tools/strip_jp.py
work/translation/en/{dialog,exe}.json -> *.en.json with IDs and English only. Fails if Japanese script text (kana or kanji) is left;
the player-name placeholder and full-width symbols are allowed. Glossary entries (names, UI terms) may keep Japanese by rule."""
import json,os,re,sys
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../work/translation'); JP=re.compile('[\u3041-\u30fa\u3400-\u9fff\uff66-\uff9d]'); bad=0
for lang in os.listdir(R):
    for n in('dialog','exe'):
        p=os.path.join(R,lang,n+'.json')
        if not os.path.exists(p): continue
        d=json.load(open(p,encoding='utf-8')); out={}
        for k,v in d.items():
            if JP.search(json.dumps(v,ensure_ascii=False)): print('Japanese left in',lang,n,k); bad+=1
            else: out[k]=v
        json.dump(out,open(p[:-5]+'.en.json','w',encoding='utf-8'),ensure_ascii=False,indent=0,sort_keys=True); print('%s/%s.en.json: %d rows'%(lang,n,len(out)))
sys.exit(bad>0)
