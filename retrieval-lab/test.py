from lab import *
tests=json.loads((root/'questions.json').read_text())
assert len(set(t['question'] for t in tests))==50
for t in tests:
    assert t['answer'] in (root/'docs'/(t['source']+'.txt')).read_text()
assert answer('xyzzy',build('sentence'),'sentence')[0]=='Insufficient evidence'
results=evaluate()
print(results)
assert len(results)==3 and results[-1]['hit_at_3']>=.8
