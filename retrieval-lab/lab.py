import re,json,math,collections,random,sys,statistics
from pathlib import Path
from difflib import SequenceMatcher

root=Path(__file__).parent
def words(s):
    return re.findall('[a-z0-9]+',s.lower())

def build(mode):
    chunks=[]
    for doc in sorted((root/'docs').glob('*.txt')):
        text=doc.read_text()
        pieces=[text[i:i+100] for i in range(0,len(text),85)] if mode=='fixed' else text.splitlines()
        chunks.extend((doc.stem,p) for p in pieces if p)
    freq=collections.Counter(w for _,s in chunks for w in set(words(s)))
    return chunks,{w:math.log(1+len(chunks)/n) for w,n in freq.items()}

def retrieve(q,index,mode):
    chunks,idf=index
    terms=set(words(q))
    def score(pair):
        label,s=pair
        tokens=words(s)
        hits=sum(idf[w] for w in terms.intersection(tokens))
        if mode=='hybrid':
            hits+=4*SequenceMatcher(None,q.lower(),s.lower()).ratio()+3*(label.lower() in terms)
        return hits/math.sqrt(len(tokens))
    return sorted(chunks,key=score,reverse=True)[:3]

def answer(q,index,mode):
    top=retrieve(q,index,mode)
    if not set(words(q)).intersection(words(top[0][1])):
        return 'Insufficient evidence',top
    lines=top[0][1].splitlines()
    return max(lines,key=lambda s:len(set(words(q)).intersection(words(s)))),top

def evaluate():
    tests=json.loads((root/'questions.json').read_text())
    results=[]
    for mode in ['fixed','sentence','hybrid']:
        index=build(mode)
        ranks=[]
        correct=[]
        for case in tests:
            response,top=answer(case['question'],index,mode)
            match=lambda label,s: label==case['source'] and case['answer'] in s
            ranks.append(next((1/i for i,pair in enumerate(top,1) if match(*pair)),0))
            correct.append(match(top[0][0],response))
        results.append(dict(strategy=mode,questions=len(tests),hit_at_3=statistics.mean(map(bool,ranks)),
                            mrr_at_3=statistics.mean(ranks),answer_contains=statistics.mean(correct)))
    return results

if __name__=='__main__':
    if len(sys.argv)>1:
        response,hits=answer(' '.join(sys.argv[1:]),build('hybrid'),'hybrid')
        print(response,'\nEvidence',hits)
    else:
        print(json.dumps(evaluate(),indent=2))
