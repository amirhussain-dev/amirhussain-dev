import collections,hashlib,math,random,unicodedata
palettes={'Midnight':['#0c142c','#ffb582','#e06284','#66e5ce','#ebe7dd'],
          'Paper':['#f9efdc','#d85832','#1c5364','#edac36','#23334a'],
          'Forest':['#082d28','#b1dc96','#ffe495','#ff9176','#50b8ab']}
def counts(text):
    text=unicodedata.normalize('NFC',text.casefold())
    words=''.join(c if unicodedata.category(c)[0] in 'LMN' else ' ' for c in text).split()
    return collections.Counter(words).most_common(60)

def render(text,palette='Midnight',edition=0):
    freq=counts(text)
    if not freq:
        raise ValueError('Enter some words')
    rng=random.Random(hashlib.sha256(repr((freq,edition)).encode()).digest())
    bg,*ink=palettes[palette]
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 1200" width="1200" height="1200"><rect width="1200" height="1200" fill="{bg}"/><g transform="translate(600 600)">']
    for r in range(80,560,60):
        svg.append(f'<circle r="{r}" fill="none" stroke="{ink[-1]}" stroke-opacity=".24" stroke-dasharray="2 9"/>')
    for i,(word,n) in reversed(list(enumerate(freq))):
        angle=i*137.508+rng.uniform(-8,8)
        length=140+340*math.sqrt(n/freq[0][1])
        width=18+75*math.sqrt(n/freq[0][1])
        color=rng.choice(ink)
        svg.append(f'<g transform="rotate({angle:.3f})"><path d="M0 0 Q{length*.48} {-width*2} {length} 0 Q{length*.6} {width} 0 0" fill="{color}" fill-opacity=".16" stroke="{color}" stroke-width="1.5"/>')
        for j in range(1,16):
            x=length*j/16
            y=-width*math.sin(math.pi*j/16)*.55
            svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{1+j/7:.2f}" fill="{color}"/>')
        svg.append(f'<circle cx="{length+12}" r="{width/11}" fill="{color}"/></g>')
    svg.append(f'<circle r="32" fill="{bg}" stroke="{ink[0]}" stroke-width="3"/><circle r="9" fill="{ink[-1]}"/></g></svg>')
    return ''.join(svg)
