"""Unicode-aware word error rate; preserve Indic combining marks."""
import unicodedata as u

def tokens(text):
    s=u.normalize('NFC',text.casefold())
    return ''.join(c if u.category(c)[0] in 'LMN' else ' ' for c in s).split()

def wer(ref,hyp):
    a,b=tokens(ref),tokens(hyp)
    if not a: raise ValueError('Reference must contain words')
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        nxt=[i]
        for j,y in enumerate(b,1):
            nxt.append(min(nxt[-1]+1,row[j]+1,row[j-1]+(x!=y)))
        row=nxt
    return row[-1]/len(a)

if __name__=='__main__':
    assert wer('One two','one, two!')==0
    assert wer('one two','one three')==.5
    assert wer('नमस्ते दुनिया','नमस्ते दुनिया।')==0
    assert wer('मी घरी जातो','मी शाळेत जातो')==1/3
    assert wer('आज meeting है','आज meeting नहीं है')==1/3
    assert wer('café','cafe\u0301')==0
    assert wer('नमस्ते','')==1
    try: wer('','anything')
    except ValueError: pass
    else: raise AssertionError('empty reference accepted')
    print('8 Unicode WER regression cases passed')
