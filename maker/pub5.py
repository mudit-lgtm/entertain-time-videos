import json,os,sys,subprocess,shutil,re
from data import V;from pics import P;from dl import F
R="/home/claude/etv2"
M={
62:("Amitabh ka Aaina Scene: Director The Hi Nahi! | अमर अकबर एंथनी","एक ही टेक में बना वो सीन, जब निर्देशक दूसरे सेट पर थे।","#shorts #amitabhbachchan #amarakbaranthony","amitabh bachchan,amar akbar anthony,manmohan desai,mirror scene,parvarish"),
63:("Lata, Rafi, Kishore, Mukesh: 4 Awaazein, 1 Gaana! | हमको तुमसे","चारों महान आवाज़ें सिर्फ़ एक गाने में साथ आईं।","#shorts #latamangeshkar #mohammedrafi","lata mangeshkar,mohammed rafi,kishore kumar,mukesh,amar akbar anthony"),
64:("Mere Bete ko Kuch Hua To... | अमिताभ, श्रीदेवी, ख़ुदा गवाह","जंग के बीच अफ़ग़ानिस्तान में हुई थी शूटिंग।","#shorts #amitabhbachchan #sridevi","amitabh bachchan,sridevi,khuda gawah,afghanistan shooting,manoj desai"),
65:("Dekha Ek Khwab: Asli Kahani | रेखा, अमिताभ, जावेद अख़्तर","जो गीतकार बनना ही नहीं चाहते थे, उनका पहला फ़िल्मी गाना।","#shorts #rekha #amitabhbachchan","rekha,amitabh bachchan,silsila,javed akhtar,dekha ek khwab,yash chopra"),
66:("Rang Barse Kisne Likha Tha? | अमिताभ और उनके पिता","पिता के शब्द, बेटे की आवाज़।","#shorts #rangbarse #amitabhbachchan","rang barse,amitabh bachchan,harivansh rai bachchan,silsila,holi song"),
67:("Logon ne Kaha Rekha ka Daur Khatm! Phir... | ख़ून भरी मांग","जब रेखा जी ने शानदार वापसी की।","#shorts #rekha #khoonbharimaang","rekha,khoon bhari maang,rakesh roshan,kabir bedi,rekha comeback"),
68:("Shahenshah ki Lohe ki Baanh ka Dard | अमिताभ बच्चन","भारी लोहे की बांह, और बीमारी में भी शूटिंग।","#shorts #shahenshah #amitabhbachchan","shahenshah,amitabh bachchan,tinnu anand,shahenshah jacket,jeetendra"),
69:("Amitabh Nahi Aaye, Aur Mr India Paida Ho Gaya! | मिस्टर इंडिया","एक आवाज़ से निकला ग़ायब होने वाला हीरो।","#shorts #mrindia #sridevi","mr india,anil kapoor,sridevi,amitabh bachchan,salim javed,mogambo"),
70:("Hawa Hawai ke Ajeeb Shabdon ka Raaz | श्रीदेवी","गाने में छुपी एक ग़लती, क्या आपने पकड़ी?","#shorts #sridevi #hawahawai","sridevi,hawa hawai,kavita krishnamurthy,javed akhtar,mr india"),
71:("Main Kishore se Haarunga? Kabhi Nahi! | एक चतुर नार, पड़ोसन","मन्ना डे और किशोर कुमार का यादगार मुक़ाबला।","#shorts #kishorekumar #mannadey","kishore kumar,manna dey,padosan,ek chatur naar,mehmood"),
72:("2 Aaino se Bana Bollywood ka Sabse Sundar Shot | गुरु दत्त","काग़ज़ के फूल की वो रोशनी कैसे बनी?","#shorts #gurudutt #waheedarehman","guru dutt,waheeda rehman,kaagaz ke phool,vk murthy,waqt ne kiya"),
73:("9 Minute ka Sapna, 3 Mahine ki Mehnat | राज कपूर, नरगिस, आवारा","एक फ़िल्म में कपूर ख़ानदान की तीन पीढ़ियां।","#shorts #rajkapoor #nargis","raj kapoor,nargis,awaara,dream sequence,prithviraj kapoor,shashi kapoor"),
74:("Amitabh ki Awaaz Sunkar Logon ne Seatein Phaad Di! | अग्निपथ","जब अमिताभ को पूरी फ़िल्म दोबारा डब करनी पड़ी।","#shorts #agneepath #amitabhbachchan","agneepath,amitabh bachchan,vijay dinanath chauhan,mukul anand,national award"),
75:("Amitabh ne Glass Phenka, Khoon Behne Laga! | विनोद खन्ना","मुक़द्दर का सिकंदर के सेट का असली हादसा।","#shorts #amitabhbachchan #vinodkhanna","amitabh bachchan,vinod khanna,muqaddar ka sikandar,prakash mehra"),
76:("Pyaasa ka Hero Aaya Hi Nahi! | गुरु दत्त, दिलीप कुमार","एक इंतज़ार, जिसने गुरु दत्त को अमर कर दिया।","#shorts #gurudutt #dilipkumar","guru dutt,dilip kumar,pyaasa,naya daur,old hindi film"),
77:("Ek Bhains ne Badli Waheeda Rehman ki Kismat! | गुरु दत्त","हैदराबाद का वो हादसा, जिससे एक सितारा मिला।","#shorts #waheedarehman #gurudutt","waheeda rehman,guru dutt,abrar alvi,cid 1956,pyaasa,hyderabad"),
78:("Ek Jhagda Aur Dev Anand se Chhin Gayi Teesri Manzil | शम्मी","और ऐसे मिले शम्मी कपूर को पंचम।","#shorts #shammikapoor #rdburman","shammi kapoor,dev anand,teesri manzil,rd burman,nasir hussain"),
79:("Satte Pe Satta: Hema ke Kapdon ka Raaz | अमिताभ, हेमा मालिनी","सेट पर थी एक नन्ही मेहमान।","#shorts #hemamalini #amitabhbachchan","hema malini,amitabh bachchan,satte pe satta,esha deol,rd burman"),
80:("Mujhe Gaana Nahi Aata! Amitabh ka Pehla Gaana | रेखा, नटवरलाल","जब माइक के सामने कांप गए अमिताभ।","#shorts #amitabhbachchan #rekha","amitabh bachchan,rekha,mr natwarlal,mere paas aao,rajesh roshan"),
81:("KBC ko Amitabh ne Lagbhag Mana Kar Diya Tha! | कौन बनेगा करोड़पति","लंदन का वो एक दिन, जिसने सब बदल दिया।","#shorts #kbc #amitabhbachchan","kbc,kaun banega crorepati,amitabh bachchan,siddhartha basu,star plus"),
82:("Jise Hindi Nahi Aati Thi, Wo Bani Rani! | रेखा","जवाब मुंह से नहीं, काम से।","#shorts #rekha #motivation","rekha,sawan bhadon,do anjaane,umrao jaan,rekha transformation"),
83:("Aaj Gussa, 2 Din Baad Shayari! | अमिताभ, दीवार से कभी कभी","दो दिन में बदल गई पूरी दुनिया। पहलगाम की असली तस्वीरें।","#shorts #amitabhbachchan #kabhikabhie","amitabh bachchan,deewaar,kabhi kabhie,yash chopra,sahir ludhianvi"),
84:("Coolie me Amitabh ko Marna Tha, Phir... | मनमोहन देसाई","पूरे देश की दुआ ने फ़िल्म का अंत बदल दिया।","#shorts #coolie #amitabhbachchan","coolie,amitabh bachchan,manmohan desai,coolie accident,coolie ending"),
85:("2 Heroine Tay Na Kar Paayi, Film Haath se Gayi! | मधुबाला, नरगिस","और वहीदा रहमान बन गईं गुलाबो।","#shorts #madhubala #nargis","madhubala,nargis,pyaasa,waheeda rehman,mala sinha,guru dutt"),
86:("Dev Anand ne Apna Hi Superhit Gaana Kaat Diya! | ज़ीनत अमान","वजह सुनकर आप भी हैरान रह जाएंगे।","#shorts #devanand #zeenataman","dev anand,zeenat aman,hare rama hare krishna,asha bhosle,rd burman"),
87:("Ek Film, 2-2 Interval! | राज कपूर, संगम, मेरा नाम जोकर","हिंदी सिनेमा की दो इंटरवल वाली मशहूर फ़िल्में।","#shorts #rajkapoor #meranaamjoker","raj kapoor,sangam,mera naam joker,two intervals,old hindi film"),
88:("Neela Aasman ki Dhun Kahan se Aayi? | शम्मी कपूर, अमिताभ","दो दोस्तों की एक शाम, और एक अमर गीत।","#shorts #silsila #amitabhbachchan","silsila,neela aasman so gaya,amitabh bachchan,shammi kapoor,lata mangeshkar"),
89:("Amitabh ne Muft me Kaam Kiya, Wahi Bungalow Bana Ghar | जलसा","चुपके चुपके और जलसा का रिश्ता।","#shorts #amitabhbachchan #jalsa","amitabh bachchan,jalsa,chupke chupke,jaya bachchan,hrishikesh mukherjee"),
90:("Amitabh Sach me Koyla Khadan me Kaam Karte The! | काला पत्थर","पहली नौकरी, जो फ़िल्म में काम आई।","#shorts #amitabhbachchan #kaalapatthar","amitabh bachchan,kaala patthar,yash chopra,dhanbad,asansol,motivation"),
91:("RD Burman ne Gaane ka Kaagaz Phenk Diya! | गुलज़ार, आशा, रेखा","उसी काग़ज़ ने दो नेशनल अवॉर्ड जीते।","#shorts #rdburman #gulzar","rd burman,gulzar,asha bhosle,mera kuch saamaan,ijaazat,rekha"),
92:("Mere Angne Mein: Jaya Uthkar Chali Gayi! | अमिताभ, जया","जिस गाने से नाराज़ थीं, उसी में मुस्कुरा दीं।","#shorts #amitabhbachchan #jayabachchan","amitabh bachchan,jaya bachchan,mere angne mein,laawaris,folk song"),
93:("Meri Kavita Bikau Nahi Hai! | राज कपूर और शैलेंद्र","₹500 की ना, और फिर उम्र भर की दोस्ती।","#shorts #rajkapoor #shailendra","shailendra,raj kapoor,barsaat,mera joota hai japani,awaara hoon"),
94:("Rafi Sahab ki Fees: Sirf 1 Rupaya! | मोहम्मद रफ़ी","इतना बड़ा दिल सबके पास नहीं होता।","#shorts #mohammedrafi #kishorekumar","mohammed rafi,kishore kumar,nisar bazmi,rafi one rupee,old songs"),
95:("Kishore Kumar ke Liye Rafi ne Gaaya! | किशोर और रफ़ी","जब पर्दे पर किशोर थे, और आवाज़ रफ़ी की।","#shorts #kishorekumar #mohammedrafi","kishore kumar,mohammed rafi,ragini 1958,op nayyar,shararat"),
96:("Flop se Itihaas: Karz ki Kahani | ऋषि कपूर, ओम शांति ओम","जो आज नहीं चला, वो कल इतिहास बन सकता है।","#shorts #rishikapoor #karz","rishi kapoor,karz,subhash ghai,om shanti om,qurbani,dard e dil"),
97:("Ek Telegram se Bana Superhit Gaana! | राज कपूर, वैजयंतीमाला","बोल राधा बोल के पीछे का टेलीग्राम।","#shorts #rajkapoor #vyjayanthimala","raj kapoor,vyjayanthimala,sangam 1964,bol radha bol,old songs"),
98:("Pehle Shaadi, Phir London! | अमिताभ और जया की शादी","पिता की एक शर्त, और सादी सी शादी।","#shorts #amitabhbachchan #jayabachchan","amitabh bachchan,jaya bachchan,zanjeer,harivansh rai bachchan,wedding story"),
99:("Heroine ko Apni hi Film Dekhne se Roka! | नूतन, नगीना","पर्दे पर नूतन, और दरवाज़े पर भी नूतन।","#shorts #nutan #oldbollywood","nutan,nagina 1951,shammi kapoor,sujata,bandini"),
100:("Madhubala ki Zanjeerein Asli Thi! | मुग़ल ए आज़म","असली लोहा, असली दर्द, और अमर अनारकली।","#shorts #madhubala #mughaleazam","madhubala,mughal e azam,k asif,anarkali,dilip kumar"),
101:("Poori Film me Sirf Ek Aadmi! | सुनील दत्त, नरगिस, यादें","एक कलाकार की फ़िल्म, जो गिनीज़ बुक तक पहुंची।","#shorts #sunildutt #nargis","sunil dutt,nargis,yaadein 1964,guinness record,old bollywood"),
102:("Jeetendra Pehle Heroine ke Double Bane! | वी. शांताराम","छोटा काम कोई नहीं होता।","#shorts #jeetendra #motivation","jeetendra,v shantaram,sandhya,sehra,bollywood struggle story"),
103:("Dharmendra ne Raat Bhar Phone Kiya! | आनंद, राजेश खन्ना","मेरी आनंद कहां है? धरम जी का मज़ेदार क़िस्सा।","#shorts #dharmendra #rajeshkhanna","dharmendra,anand 1971,rajesh khanna,hrishikesh mukherjee,funny bollywood story"),
104:("Ek Film me 9 Role! | संजीव कुमार और दिलीप कुमार","दिलीप साहब ने कहा, इसे संजीव कुमार से कराइए।","#shorts #sanjeevkumar #dilipkumar","sanjeev kumar,dilip kumar,naya din nai raat,jaya bachchan,nine roles"),
105:("Hero Sach me Rickshaw Kheenchne Laga! | बलराज साहनी","नंगे पैर, तपती सड़क, और एक अमर फ़िल्म।","#shorts #balrajsahni #oldbollywood","balraj sahni,do bigha zamin,bimal roy,kolkata,classic hindi film"),
106:("Bus Conductor Bana Comedy King! | जॉनी वॉकर, गुरु दत्त","पर्दे का शराबी, जिसने कभी शराब नहीं छुई।","#shorts #johnnywalker #gurudutt","johnny walker,guru dutt,balraj sahni,baazi 1951,comedy"),
107:("Lata ji ne Team India ke liye Muft Gaaya! | 1983 वर्ल्ड कप","जब बोर्ड के पास इनाम के पैसे नहीं थे।","#shorts #latamangeshkar #worldcup1983","lata mangeshkar,1983 world cup,kapil dev,bcci,cricket"),
108:("Cigarette ki Panni par Likha Gaya Geet! | ऐ मेरे वतन के लोगों","कवि प्रदीप, लता जी और एक अमर गीत।","#shorts #latamangeshkar #patriotic","ae mere watan ke logon,kavi pradeep,lata mangeshkar,desh bhakti,c ramchandra"),
109:("Ek Gaane ke liye Mahino Sitar Seekha! | दिलीप कुमार","कोहिनूर के एक गाने के पीछे की मेहनत।","#shorts #dilipkumar #mohammedrafi","dilip kumar,kohinoor 1960,sitar,naushad,mohammed rafi"),
110:("Manna Dey Gaana Chhodkar Bhaag Rahe The! | भीमसेन जोशी","डर के आगे ही जीत होती है।","#shorts #mannadey #bhimsenjoshi","manna dey,bhimsen joshi,basant bahar,ketaki gulab juhi,shankar jaikishan"),
111:("Dulha Darzi Nahi, Sangeetkar Tha! | नौशाद की शादी","अपनी ही शादी में अपना ही गाना, और दूल्हा चुप।","#shorts #naushad #oldsongs","naushad,rattan 1944,wedding story,mughal e azam,old songs"),
112:("Sahab se Kaho Rupa Aayi Hai! | ज़ीनत अमान, राज कपूर","रोल मांगा नहीं, बनकर दिखा दिया।","#shorts #zeenataman #rajkapoor","zeenat aman,raj kapoor,satyam shivam sundaram,rupa,casting story"),
113:("Paris se Aaya Pyar ka Telegram! | ऋषि कपूर और नीतू सिंह","दोस्ती, दूरी और एक टेलीग्राम।","#shorts #rishikapoor #neetukapoor","rishi kapoor,neetu kapoor,love story,kashmir,telegram"),
114:("Dharmendra aur Amitabh ko Daant Padi! | असरानी का सूट","चुपके चुपके के सेट का मज़ेदार क़िस्सा।","#shorts #dharmendra #amitabhbachchan","dharmendra,amitabh bachchan,asrani,hrishikesh mukherjee,chupke chupke"),
115:("Amitabh ki Pehli Kamai: Sirf 300 Rupaye! | भुवन शोम","चेहरे की नहीं, आवाज़ की कमाई।","#shorts #amitabhbachchan #motivation","amitabh bachchan,bhuvan shome,mrinal sen,first salary,struggle story"),
116:("Amitabh ko Radio par Kaam Nahi Mila! | अमीन सयानी","एक दरवाज़ा बंद हुआ, तो आसमान खुल गया।","#shorts #amitabhbachchan #ameensayani","amitabh bachchan,ameen sayani,binaca geetmala,all india radio,struggle story"),
117:("103 Bukhar me Baarish ka Dance! | श्रीदेवी, चालबाज़","पर्दे पर मस्ती, और बदन में बुख़ार।","#shorts #sridevi #sarojkhan","sridevi,chaalbaaz,saroj khan,rain song,pankaj parashar"),
118:("Madhuri Chhupkar Apni Film Dekhne Gayi! | एक दो तीन, तेज़ाब","और सिर पर सिक्के बरसने लगे।","#shorts #madhuridixit #sarojkhan","madhuri dixit,ek do teen,tezaab,saroj khan,90s bollywood"),
119:("Pita ne Bete ki Dhun Le Li! | आर डी बर्मन और एस डी बर्मन","थिएटर में बैठे पंचम दा चौंक गए।","#shorts #rdburman #sdburman","rd burman,sd burman,funtoosh,pancham da,dev anand"),
120:("Burma se Paidal Aayi, Bani Dance Queen! | हेलन की कहानी","जंगल, भूख, जंग, और फिर एक गाना।","#shorts #helen #oldbollywood","helen,mera naam chin chin chu,howrah bridge,burma,struggle story"),
121:("Kishore se Saavdhaan! Ghar ke Bahar Board | किशोर कुमार","मस्ती के पीछे एक अकेला इंसान।","#shorts #kishorekumar #kishoreda","kishore kumar,beware of kishore,funny story,old singer,khandwa"),
}
def sh(*a): subprocess.run(a,cwd=R,check=True)
def go(a,b):
    sh("git","pull","-q","--rebase")
    for n in range(a,b+1):
        f=f"{n}-{V[n]['name']}.mp4"; assert os.path.exists("out/"+f),f
        q=json.load(open(R+"/queue.json"))
        if any(e.get("file")==f or e.get("file")=="videos/"+f for e in q if isinstance(e,dict)): print("skip",f); continue
        os.makedirs(R+"/videos",exist_ok=True);shutil.copy("out/"+f,R+"/videos/"+f)
        sh("git","add","--sparse","videos/"+f); sh("git","commit","-qm",f"Add video {n}"); sh("git","push","-q")
        t,d,h,tg=M[n]; title=t+" #shorts"; assert len(title)<=100
        e=dict(q[-1]); e.update(file=q[-1]["file"].rsplit("/",1)[0]+"/"+f if "/" in q[-1]["file"] else f,title=title,
          description=f"{d} मीडिया रिपोर्ट्स पर आधारित।\n\nयह भी देखिए, रेखा जी और अमिताभ जी का वायरल शॉर्ट: https://www.youtube.com/shorts/sFpdW_hEsm4\n\n{h}\n\nफ़ोटो क्रेडिट (Wikimedia Commons): https://github.com/mudit-lgtm/entertain-time-videos/blob/main/credits.md",
          tags=tg.split(",")+["bollywood kisse","old bollywood","bollywood facts hindi","entertain time"],category_id="24",playlist=None,status="waiting",video_id=None,publish_at=None)
        q.append(e); json.dump(q,open(R+"/queue.json","w"),ensure_ascii=False,indent=1)
        ks=list(dict.fromkeys(k.split(":")[0] for k in P[n]))
        cr=[f"{F[k][0].rsplit('.',1)[0]} by {F[k][2]} ({F[k][3]})" for k in ks]
        open(R+"/titles.txt","a").write(f"\n{n}) {f}\nटाइटल: {title}\nडिस्क्रिप्शन: {d} मीडिया रिपोर्ट्स पर आधारित। {h}\nPhotos (representative; cropped and colour-graded), via Wikimedia Commons: {'; '.join(cr)}\n")
        open(R+"/credits.md","a").write(f"\n## {f}\n\n"+"".join(f"- {c}\n" for c in cr))
        sh("git","add","queue.json","titles.txt","credits.md"); sh("git","commit","-qm",f"Queue video {n}"); sh("git","push","-q"); print("ok",n,len(title))
if __name__=="__main__": go(int(sys.argv[1]),int(sys.argv[2]))
