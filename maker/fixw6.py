import json,re,glob,sys
Z={}
for f in("fixw3.py","fixw4.py","fixw5.py"):
    for m in re.findall(r"([\u0900-\u097F.\-a-z]+)=([\u0900-\u097F.\-]+)",open(f).read()): Z.setdefault(*m)
Z.update(dict(p.split("=") for p in """वक्त=वक़्त|जिंदगी=ज़िंदगी|ज्यादा=ज़्यादा|रोज=रोज़|जोर=ज़ोर|चीज=चीज़|नजर=नज़र|सख्त=सख़्त|गुस्सा=ग़ुस्सा|गलत=ग़लत|गलती=ग़लती|मंजिल=मंज़िल|छोडूंगा=छोड़ूंगा|रफी=रफ़ी|आवाजें=आवाज़ें|आखिरी=आख़िरी|यह=ये|वह=वो|खुदा=ख़ुदा|अफगानिस्तान=अफ़ग़ानिस्तान|अफगान=अफ़ग़ान|बंदूक=बंदूक़|फैन=फ़ैन|मजार-ए-शरीफ=मज़ार-ए-शरीफ़|बुजकशी=बुज़कशी|नवाजी=नवाज़ी|क्यूकेनहोफ=केउकेनहॉफ़|अख्तर=अख़्तर|बाग=बाग़|ख्वाब=ख़्वाब|फिल्मी=फ़िल्मी|तोहफा=तोहफ़ा|तोहफे=तोहफ़े|खूबसूरत=ख़ूबसूरत|खून=ख़ून|वजन=वज़न|जिद=ज़िद|मजेदार=मज़ेदार|दिमाग=दिमाग़|गायब=ग़ायब|कागज=काग़ज़|कागज़=काग़ज़|खर्च=ख़र्च|खानदान=ख़ानदान|खराब=ख़राब|जरा=ज़रा|मालन=मार्लन|अवार्ड=अवॉर्ड|गुरुदत्त=गुरु दत्त|फिल्म=फ़िल्म|फिल्में=फ़िल्में|खुद=ख़ुद""".split("|")))
# position fixes: (video, original index): new text or None to drop
X={(63,98):"बंबई",(65,12):"एक",(65,111):"एक",(65,86):"लीं।",(67,21):"थीं,",(67,24):"माधुरी।",(67,136):"गईं।",(68,78):"फ़िल्म में",(69,2):"आए",(69,55):"कौंधी।",(69,56):None,(72,120):"फ़िल्मफ़ेयर",(72,121):None,(74,11):"दीं।",(74,125):"परिचय,",(74,126):None}
exec(open("fixx.py").read()) if glob.glob("fixx.py") else None
D="/tmp/claude-tool-results/69dcd087-1a18-56aa-bbf6-4005b7e05aa1/"
import os
a,b=int(sys.argv[1]),int(sys.argv[2])
fs=sorted((f for f in glob.glob(D+"toolu_*.txt") if '"duration_seconds"' in open(f).read(60)),key=os.path.getmtime)[-(b-a+1):]
for n,f in zip(range(a,b+1),fs):
    w=json.load(open(f))["words"];out=[]
    for i,x in enumerate(w):
        t=x["text"]
        if (n,i) in X:
            t=X[n,i]
            if t is None: continue
        else:
            m=re.match(r"^(.*?)([।,?!]*)$",t);t=Z.get(m[1],m[1])+m[2]
        out.append([t,x["start_ms"],x["end_ms"]])
    json.dump(out,open(f"words/v{n}.json","w"),ensure_ascii=False)
    print(n,os.path.basename(f)[-12:]," ".join(o[0] for o in out))
