import hashlib,urllib.request,urllib.parse,urllib.error,time,os,json
from PIL import Image,ImageOps
F={
"ring1":("Diamond ring by Ernst Vikne.jpg",4133,"Ernst Vikne","CC BY-SA 2.0"),
"ring2":("Diamond Ring 2013.jpg",4108,"Jeffrey Beall","CC BY-SA 2.0"),
"ring3":("Vintage diamond engagement ring.jpg",1200,"CatherineLewis1976","CC BY-SA 4.0"),
"sea1":("Marine Drive Sea View, Mumbai.jpg",3024,"Saishna96","CC BY-SA 4.0"),
"sea2":("Marine Drive in Mumbai 23.jpg",3096,"Pinakpani","CC BY-SA 4.0"),
"sea3":("Marine Drive in Mumbai 24.jpg",3096,"Pinakpani","CC BY-SA 4.0"),
"sunset":("Sea Waves with Arabian Sunset.jpg",4032,"Momuspak","CC BY-SA 4.0"),
"camera":("Cinepresa reflex, con carica a molla, per pellicole 35mm - Museo scienza tecnologia Milano 05898 01.jpg",3264,"Museo scienza tecnologia Milano","CC BY-SA 4.0"),
"maratha":("DDLJ 26YearsMarathaManndir.jpg",2048,"Cinzia007","CC BY-SA 4.0"),
"mohur1":("Mohur of Shah Jahan (r. 1628-1658) LACMA M.77.55.12 (2 of 2).jpg",2100,"LACMA","Public domain"),
"can":("35mm film can (6498615479).jpg",4173,"DRs Kulturarvsprojekt","CC BY-SA 2.0"),
"neg":("35mm negative film (6498618909).jpg",4083,"DRs Kulturarvsprojekt","CC BY-SA 2.0"),
"mic1":("International Labour Day Edit-a-Thon - vintage microphone - WUOM radio station.JPG",3456,"Fourandsixty","CC BY-SA 4.0"),
"mic2":("International Labour Day Edit-a-Thon - vintage microphone - KDKA radio station.JPG",3456,"Fourandsixty","CC BY-SA 4.0"),
"mic3":("Vintage Astatic Silver Eagle Microphone (14763565067).jpg",1489,"Joe Haupt","CC BY-SA 2.0"),
"gramo1":("Gramophone (AM 1998.60.217-2).jpg",2142,"Enoch Jorgenson / Auckland Museum","CC BY 4.0"),
"gramo2":("Gramophone (AM 1998.60.217-3).jpg",1896,"Enoch Jorgenson / Auckland Museum","CC BY 4.0"),
"hmv":("His Master´s Voice (2186461778).jpg",3008,"gaelx","CC BY-SA 2.0"),
"harm":("Harmonium A instrument of India.jpg",900,"Ishaan Gupta555505","CC BY-SA 4.0"),
"instr":("Sarangi (North India. before 1972), Tambura (Jaipur, India. before 1975), Harmonium (Varanasi, India. 19th C.), Tabla (pair of drums. North India. before 1963) - MIM Brussels (2018-05-26 10.41.36 by Miguel Discart @Flickr 31384771057).jpg",3376,"Miguel Discart","CC BY-SA 2.0"),
"proj1":("Vintage cinema projector inside Runnymede Theatre, Toronto 2026.jpg",3922,"Chicken4War","CC BY-SA 4.0"),
"proj2":("Film projector (Cinema-vikonda, Koryazhma).jpg",3088,"Georg Pik","CC0"),
"rose1":("Red rose closeup - alekseib Flickr (34992779085).jpg",2592,"aleksei babii","CC BY 2.0"),
"rose2":("Red Rose - Flickr - maticsteve.jpg",3942,"maticsteve","CC BY 4.0"),
"candle1":("A Candle in the Dark.jpeg",1193,"Leoadec","CC BY-SA 3.0"),
"candle2":("Shaheed Island, Andamans, Night, Candle light in the dark.jpg",4032,"Vyacheslav Argenberg","CC BY 4.0"),
"ghung1":("Bharatnatym Ghungharu (1).jpg",4517,"Suyash Dwivedi","CC BY-SA 4.0"),
"ghung2":("Namrta Rai - Ghungroos.jpg",3264,"Namrta Rai","CC BY-SA 4.0"),
"desk":("Neve 5316 vintage console class AB, LowSwing studio, Berlin, 2011-01-23 14 43 49.jpg",2520,"Marc Wathieu","CC BY 2.0"),
"abbey":("Microphones - EMI RM-1B (1930s), Neumann U47 U48, AKG - and TG12345 Mk.II desk (1970s) right wing, Abbey Road Studios.jpg",1536,"Josephenus P. Riley","CC BY 2.0"),
"rain":("Rain drops night.jpg",720,"Harmandeep13","CC BY-SA 4.0"),
"hall":("Old Cinema Hall - panoramio.jpg",2592,"Indrapal Jangid","CC BY-SA 3.0"),
"court1":("Mumbai 03-2016 40 Bombay High Court.jpg",4864,"A.Savin","FAL"),
"court2":("Mumbai High Court Building 01.jpg",4128,"Pinakpani","CC BY-SA 4.0"),
"tv1":("Bush TV62 television set, UK, 1956.jpg",2048,"electromechanic812291","CC BY 2.0"),
"tv2":("Vintage Rank-Arena television set (Model C1210) (25065374823).jpg",1653,"Matthew Paul Argall","CC BY 2.0"),
"sheesh1":("The Intricate Mirror-Work of Sheesh Mahal (Lahore Fort).jpg",4849,"Ahmarnadeem","CC BY-SA 3.0"),
"sheesh2":("Mirror-work in Sheesh Mahal (Lahore Fort) .jpg",4608,"MJBrohi","CC BY-SA 3.0"),
"sheesh3":("Sheesh Mahal, Shahi Qila, Lahore (1).jpg",6016,"Faisalrazamalik","CC BY-SA 4.0"),
"jhumka1":("Gold Jhumka, dogra culture, Jammu.jpg",1200,"SpeakingArch","CC BY-SA 4.0"),
"jhumka2":("Gold Jhumka, Dogra Culture, Jammu.jpg",1200,"SpeakingArch","CC BY-SA 4.0"),
"jhumka3":("Silver Dogri Jhumka with glass, possibly late 19th-early 20th century, Bilaspur.jpg",774,"SpeakingArch","CC BY-SA 4.0"),
"fire1":("Closeup of raging flames in a large bonfire. - Flickr - shixart1985.jpg",4016,"Nenad Stojkovic","CC BY 2.0"),
"fire2":("Rare view of flame.jpg",4000,"Waleedtariq711","CC BY-SA 4.0"),
"fire3":("Agni Utsav The Sacred Bonfire of Satpuda Holi.jpg",5184,"Kshitij Sarode","CC BY-SA 4.0"),
"clap":("Clapperboard, O2 film, September 2008.jpg",2812,"Mattbr","CC BY 2.0"),
"bungalow":("Heritage Bungalow in Bandra..jpg",960.5,"Rudolph.A.Furtado","CC0"),
"gloves":("Lace Up Boxing Gloves.jpg",5184,"Danielaarceo123","CC BY-SA 4.0"),
"stage":("Silhouettes on a dark stage (Unsplash).jpg",4896,"Marc-Antoine Dépelteau","CC0"),
"phone1":("Telefon BW 2012-02-18 13-44-32.JPG",3087,"Berthold Werner","CC BY-SA 3.0"),
"phone2":("20241018 Black Rotary Dial Telephone.jpg",1800,"Windmemories","CC BY-SA 4.0"),
"dal1":("Evening View of Dal Lake.jpg",3000,"Akankshasharma584","CC BY-SA 4.0"),
"dal2":("An evening at Dal lake srinagar.jpg",4288,"Amritsliet","CC BY-SA 4.0"),
"cst":("Chhatrapati Shivaji Maharaj Terminus at night, Mumbai, Maharashtra, India (2013) 1.jpg",4032,"Deepshinde","CC BY-SA 4.0"),
"cst2":("Chhatrapati Shivaji Maharaj Terminus 2.jpg",3120,"Rajendra B. Aklekar","CC BY-SA 4.0"),
"blr":("Bangalore Palace building.jpg",4624,"Saswata Naha","CC BY-SA 4.0"),
"diya":("Diya Pujan at Ganga Aarti at Dashashwamedh Ghat, Varanasi.jpg",1600,"Chetanbtc","CC BY-SA 4.0"),
"radio1":("Vintage Philco Wood Table Radio, Model 40-120, 6 Tubes, Made In USA, Circa 1940 (14721227298).jpg",2547,"Joe Haupt","CC BY-SA 2.0"),
"radio2":("Vintage Crosley Wood Table Radio, Model Number Unknown, 5 Vacuum Tubes (13252033284).jpg",3557,"Joe Haupt","CC BY-SA 2.0"),
"must1":("Golden mustard fields.jpg",3000,"Tjasbee","CC BY-SA 4.0"),
"must2":("Mustard field near Chandigarh.jpg",3024,"UnpetitproleX","CC BY-SA 4.0"),
"sind1":("Sindoor.jpg",4608,"Masum-al-hasan","CC BY-SA 3.0"),
"sind2":("Sindoor box.jpg",1043,"Savithri Singh","CC BY-SA 4.0"),
"rains":("Mumbai-rains.jpg",1024,"Rakesh Krishna Kumar","CC BY-SA 2.0"),
"imam1":("The long balcony suited for an evening walk of the nawabs after a tiring day , imambara.JPG",2304,"Amritamitraghosh","CC BY-SA 3.0"),
"imam2":("The Bada Imambara (Labyrinth).jpg",1100,"Arpan Mahajan","CC BY-SA 4.0"),
"haveli":("Entrance of an old haveli, Farrukhnagar.jpg",3195,"Ekabhishek","CC BY-SA 3.0"),
"colt":("Antique Colt revolver (23277838336).jpg",5472,"Thomas Quine","CC BY 2.0"),
"train":("Train 2KP near Puruliya, India, 1987 (15224521942).jpg",4872,"Wolfgang Gschnitzer","CC BY 2.0"),
"note1":("First banknote of independent India, one rupee, 1949.jpg",1198,"Government of India","Public domain"),
"sew":("Succes vintage sewing machine.jpg",3265,"Uberprutser","CC BY-SA 3.0"),
"sew2":("Detail succes vintage sewing machine.jpg",3265,"Uberprutser","CC BY-SA 3.0"),
"bus":("Model of a Double-Decker bus of Mumbai 02.jpg",4000,"Pratishkhedekar","CC BY-SA 4.0"),
"watch":("Closeup Quarter Repeater.jpg",2048,"Jjcasalo","CC BY-SA 3.0"),
"pen":("Fountain pen writing (literacy).jpg",4620,"Petar Milošević","CC BY-SA 4.0"),
"circus":("Charles Knie circus at night.jpg",4061,"def110","CC BY-SA 2.0"),
"igate":("India Gate illuminated at night, New Delhi 1.jpg",3000,"Sanjib Chaudhary","CC BY-SA 4.0"),
"howrah":("Howrah Bridge Evening.jpg",6960,"Pradip paswan","CC0"),
"farm":("Farming India (202929337).jpeg",2048,"Ramkumar Radhakrishnan","CC0"),
"plough":("Bullock ploughing sowing groundnut blackeyed peas Raichur Karnataka India.jp.jpg",6000,"Nanditha Gogate, WELL Labs","CC BY-SA 4.0"),
"denim":("Blue Denim Fabric Texture Free Creative Commons (6816223272).jpg",5616,"Pink Sherbet Photography","CC BY 2.0"),
}
if __name__=="__main__":
    for k,(n,w,by,l) in F.items():
        o=f"lib/{k}.jpg"
        if os.path.exists(o): continue
        u=n.replace(" ","_");h=hashlib.md5(u.encode()).hexdigest();q=urllib.parse.quote(u);b="https://upload.wikimedia.org/wikipedia/commons/"
        sz=next(z for z in (1920,1280,960,500) if z<w)
        url=f"https://thumb.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{sz}px-{q if len(u.encode())<=160 else 'thumbnail.jpg'}"
        for t in range(2):
            try:
                d=urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":"EntertainTimeVideo/1.0 (personal project)"}),timeout=60).read();open(o,"wb").write(d);print(k,len(d)//1024,"KB");break
            except urllib.error.HTTPError as e:
                print(k,e.code)
                if e.code!=429: break
                time.sleep(int(e.headers.get("Retry-After") or 15)+2)
        time.sleep(4)
    ks=[k for k in list(F)[70:] if os.path.exists(f"lib/{k}.jpg")]
    S=Image.new("RGB",(8*240,4*330))
    from PIL import ImageDraw
    for i,k in enumerate(ks):
        im=ImageOps.fit(ImageOps.exif_transpose(Image.open(f"lib/{k}.jpg")).convert("RGB"),(236,326),centering=(.5,.4));ImageDraw.Draw(im).text((6,6),k,fill="yellow",stroke_width=2,stroke_fill="black");S.paste(im,(i%8*240,i//8*330))
    S.save("out/lib.jpg");print(len(ks),"of",len(F))
