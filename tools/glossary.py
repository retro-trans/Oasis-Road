"""Build work/glossary/*.json from the approved names and check the dialogue against them.
python tools/glossary.py [--check]    (the check reads the local Japanese source text)"""
import sys,os,json,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import build as B
G=os.path.join(B.R,'work/glossary/'); W=lambda n,o:json.dump(o,open(G+n,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
CH=[ # jp, en, nickname, gender, age/role, voice, source
('シャシャ', 'Shasha', '', 'female', 'Shasha Yukti; explorer from Uttarakhand raised in Ilavrita, leads her caravan with Polly and Dios; id 0', 'bright, curious, scatterbrained; doubts herself late in the story', 'names herself Shasha Yukti in the opening scene; portrait 12800'),
('ポーリー・マー', 'Polly Mah', 'Mah', 'female', 'steppe nomad of the mountain people, heir of the god Mitra, elder sister of Dios; id 1', 'gentle, thoughtful, plain-spoken', 'introduces herself in the opening scene; Dios calls her Mah'),
('ディオス', 'Dios', '', 'male', "Polly's little brother; id 2", 'childlike, curious, short sentences, loves animals', '"my little brother, Dios"'),
('チャトラン', 'Chatran', '', 'male', 'son of the Great Matriarch, leads the beast hunters; id 3', 'easygoing, impatient with theory, fond of his mother', 'portrait 12803'),
('ドルヴァーサ', 'Durvasa', '', 'male', "scholar in the Great Matriarch's service, Chatran's minder; id 4", 'dry, learned, sarcastic', 'portrait 12804'),
('ハヤグリーヴァ', 'Hayagriva', '', 'male', 'former bandit chief, beast hunter; id 5', 'blunt, practical, loves a fight and pay', 'portrait 12805'),
('クシャスラ', 'Kshathra', '', 'male', 'elderly scholar of myths; Rodasi calls him Master or Professor; id 6', 'formal, gentle, melancholy', 'portrait 12806; voice clip about old bones'),
('ローダシー', 'Rodasi', '', 'female', "Kshathra's apprentice and scribe, a Hiranmayan; id 7", 'polite, cheerful', 'portrait 12807'),
('アクヴァーン', 'Akvan', '', 'male', 'lone hunter of the ancient dragons, of Ramyakan descent; id 8', 'brooding, self-mocking', 'portrait 12808'),
('シンパオ', 'Shinpao', '', 'female', 'jewelry artisan seeking an industry to save her town; id 9', 'cool, businesslike, teases the player', 'portrait 12809'),
('アールマティ', 'Armaiti', '', 'female', 'eldest of three sisters, clothiers from Kimpurusha; id 10', 'ladylike, composed, sly', "voice clip mentions Haurvatat's turn; portrait 12810"),
('ハルワタート', 'Haurvatat', '', 'female', 'second sister, hunter; id 11', 'tomboyish, loud, hates insects', 'portrait 12811'),
('アムルタート', 'Ameretat', 'Amere', 'female', 'youngest sister, cook; id 12', 'childlike, loves dishes and insects, stretches her words', 'voice clips about "my big sister"; portrait 12812'),
('リブス', 'Ribhus', '', 'male', 'head of Ilavrita and sponsor of the expedition; id 13', 'grave, scholarly', 'called Uncle (D3693) and "that old man" (D3728)'),
('フィーナ', 'Fina', '', 'female', 'young relative of Ribhus, calls him Uncle; training guide; id 14', 'curious, helpful', 'portrait in KAO0'),
('アーカーシャ', 'Akasha', '', 'female', 'goddess of the Tree of Life, first of the Asura, met at the end; id 15', 'solemn, formal', 'goddess and mother of the six clans (D4428, D4434)'),
]
CH+=[(a,b,'','unstated','hired or rival caravan leader','','unit record') for a,b in(('ムートラス','Mutras'),('エントマーシャ','Entomasha'),('グエンディロン','Gwendiron'),('カーラ','Kala'),('ドーラ','Dora'))]
CH+=[('ドルヴァ','Dolva','','unstated','the guiding star and the holy sage named after it; also a craft name on goods','','D1755, D2342, D2575'),('パルカ','Parka','','unstated','poet','','item text'),('ルル','Lulu','','female','name on a gown','','item text'),('ヒューイ','Huey','','unstated','perfume name','','item text')]
TERMS=[('オアシスロード','Oasis Road','title and trade route'),('生命の木','Tree of Life',''),('光の種','Seeds of Light',''),('光の道標','Signposts of Light',''),('光の使者','Messengers of Light',''),('光輪','Halo',''),('光の神衣','Robe of Light',''),('光の衣','Robe of Light',''),('羽衣','feather robe',''),('氷の家','House of Ice',''),
('大変動','Great Cataclysm',''),('古い神々','Ancient Gods',''),('アスラ','Asura',''),('アーディトヤ','Aditya',''),('ヴァルナ','Varuna',''),('ミトラ','Mitra',''),('アリマン','Aryaman',''),('バガ','Bhaga',''),('アンシャ','Amsha',''),('ダクシャ','Daksha',''),('ルドラ','Rudra',''),('白帝','White Emperor',''),('アプサラス','Apsara',''),
('アヤス','Ayas',''),('ウーツ','wootz',''),('天馬','pegasus',''),('蒼天馬','sky horse',''),('ウーズ','Ooze',''),('乳香','frankincense',''),('跳び虫','hopper',''),('展示台','presentation stand|stand','town facility'),('サライ','serai',''),('バザー','bazaar',''),('商会','guild',''),('語りべ','storyteller',''),('情報屋','informant',''),('名声','fame',''),('呪医','shaman|Shaman','skill and trade')]
PL=('08CC8','0922C'); RU=('09240','09900')
def names(a,b):
    en=json.load(open(B.EN+'exe.json',encoding='utf-8')); t=lambda v:v if isinstance(v,str) else v.get('t',v.get('raw',''))
    return [dict(id=e['id'],jp=e['jp'].strip('\u3000').replace('\n',''),en=t(en[e['id']]).strip().replace('\n',' ')) for e in B.J(B.T+'exe.json') if int(a,16)<=e['off']<=int(b,16) and e['id'] in en and len(e['jp'])<=12]
def write():
    os.makedirs(G,exist_ok=True)
    W('characters.json',[dict(zip(('jp','en','nickname','gender','position','personality','source'),c)) for c in CH])
    W('terms.json',[dict(jp=a,en=b.split('|')[0],also=b.split('|')[1:],note=c) for a,b,c in TERMS])
    W('places.json',names(*PL)); W('discoveries.json',names('09240','09BB0')); W('items.json',names('022E4','07050')); W('moves_and_skills.json',names('0705C','07C40')); W('classes.json',names('07C50','08760')); W('ui.json',names('009D4','02280')+names('09BB4','09E80')+names('103F80','1044C0'))
def norm(s): return re.sub(r'[^a-z]','',s.lower())
def check():
    d=B.J(B.T+'dialog.json'); t=json.load(open(B.EN+'dialog.json',encoding='utf-8')); out=[]
    key=[(c[0],[c[1].split()[0],c[1].split()[-1]]+([c[2]] if c[2] else [])) for c in CH if len(c[0])>2]+[(a,b.split('|')) for a,b,_ in TERMS]
    key+=[(n['jp'],[re.sub(r'^(Mt\.|Mount|Lake|Fort|City of|Land of) ','',n['en'])]) for n in names(*PL)]
    key=sorted({k:v for k,v in key}.items(),key=lambda x:-len(x[0]))
    for e in d:
        if e['id'] not in t: continue
        j=e['jp'].replace('\n',''); s=t[e['id']]; m=j; ns=norm(s)
        for k,v in key:
            if k in m:
                m=m.replace(k,'#')
                if not any(norm(x) in ns for x in v): out.append(('name '+v[0],e['id'],s))
        jq='？' in j or '?' in j
        if jq and '?' not in s: out.append(('question lost',e['id'],s))
        if '?' in s and not jq and not re.search('か[。…]|かな|かしら|の。|だろう|でしょう|ね。|なに|何',j): out.append(('question added',e['id'],s))
        r=len(s)/max(1,len(j))
        if len(j)>12 and (r<1.15 or r>4.4): out.append(('length %.1f'%r,e['id'],s))
        if re.search('[^\x00-\x7f]',s.replace(B.NAME,'')): out.append(('non-latin',e['id'],s))
        if re.search(r'  |\s[,.!?]|\bi\b|(\b\w+\b) \1\b',s) : out.append(('typo?',e['id'],s))
    return out
if __name__=='__main__':
    write(); print({f:len(json.load(open(G+f,encoding='utf-8'))) for f in sorted(os.listdir(G))})
    if '--check' in sys.argv:
        o=check(); from collections import Counter
        print(len(o),Counter(x[0].split()[0] for x in o)); j={e['id']:e['jp'].replace('\n','') for e in B.J(B.T+'dialog.json')}
        for a,b,c in o: print(a,b,c.replace('\n','|'),'<<',j[b])
