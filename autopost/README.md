# Autopost: YouTube पर अपने आप schedule करने वाला टूल

हर सुबह करीब 8 बजे यह अपने आप चलता है, अगले 2 दिनों के खाली समय देखता है और queue के अगले वीडियो
title, caption, hashtags और publish time के साथ YouTube पर **schedule** कर देता है। तय समय पर YouTube खुद उन्हें public करता है।

खर्चा: **₹0** (YouTube API और public repo पर GitHub Actions, दोनों मुफ़्त)।

**इस चैनल पर upload सिर्फ यही टूल करे।** Windsor.ai या किसी chat से साथ में upload न करवाएँ, वरना वीडियो दो बार जा सकते हैं।

## एक बार का setup (सिर्फ एक बार, सारे चैनलों के लिए)

किसी भी Google account से हो सकता है। Google के बटन के नाम थोड़े अलग दिख सकते हैं।

1. https://console.cloud.google.com पर नया project बनाएँ। Card की ज़रूरत नहीं।
2. https://console.cloud.google.com/apis/library/youtube.googleapis.com पर **Enable** दबाएँ।
3. https://console.cloud.google.com/auth/overview पर **Get started**: नाम `My uploader`, अपना email, **External**।
4. **Branding** में ये भरकर **Save** करें, वरना **Publish app** दबता नहीं:
   - Home page: `https://github.com/mudit-lgtm/entertain-time-videos`
   - Privacy policy: `https://github.com/mudit-lgtm/entertain-time-videos/blob/main/autopost/PRIVACY.md`
   - Terms of service: `https://github.com/mudit-lgtm/entertain-time-videos/blob/main/autopost/TERMS.md`
   - Authorized domains: `github.com`

   फिर **Audience** → **Publish app**, ताकि **In production** दिखे। `Testing` में login 7 दिन में बंद हो जाता है। Verification के लिए apply नहीं करना है।
5. https://console.cloud.google.com/auth/clients → **Create client** → type **TVs and Limited Input devices** → **Create**।
6. https://github.com/mudit-lgtm/entertain-time-videos/settings/secrets/actions पर दो secret बनाएँ:
   `GOOGLE_CLIENT_ID` और `GOOGLE_CLIENT_SECRET`। इन्हें chat में या किसी फ़ाइल में कभी न डालें।

## चैनल जोड़ना (हर नए चैनल के लिए, करीब 2 मिनट)

1. https://github.com/mudit-lgtm/entertain-time-videos/actions/workflows/connect.yml → **Run workflow** → चैनल का नाम लिखें
   (`entertain-time`, `hacked`, `tongue-twister` या कोई नया नाम) → **Run workflow**।
2. चल रहे run को खोलें। **YOUR CODE IS HERE** में एक code दिखेगा।
3. https://google.com/device खोलें, code डालें, **उस चैनल वाला** Google account और चैनल चुनें, **Allow** दबाएँ।
   "Google hasn't verified this app" आए तो **Advanced** → **Go to My uploader**।
   Email कोई भी हो सकता है, बस वह चैनल का owner हो। YouTube Studio में सिर्फ manager बना email नहीं चलता।
4. Run में ✅ के साथ चैनल का नाम आ जाए, तो वह जुड़ गया। नए नाम के लिए folder और settings अपने आप बनते हैं।

जोड़ने से upload शुरू नहीं होता। हर चैनल पहले **बंद** रहता है:

1. https://github.com/mudit-lgtm/entertain-time-videos/actions/workflows/autopost.yml → **Run workflow** → **plan**। यह सिर्फ schedule दिखाता है।
2. सही लगे तो `autopost/channels/<चैनल>.yml` में `enabled: true` करें।

Login इस public repo में खुला नहीं रहता: वह `GOOGLE_CLIENT_SECRET` से बनी चाबी से बंद करके `autopost-state` branch में रखा जाता है।
किसी चैनल को हटाना हो तो https://myaccount.google.com/connections पर `My uploader` की access हटा दें।

## रोज़ का काम

- **नए वीडियो:** mp4 चैनल के folder में और उसकी जानकारी उस चैनल की `queue.json` में। तरीका मुख्य `README.md` में लिखा है, वीडियो बनाने वाली chat उसे पढ़कर कर सकती है।
- **समय या गिनती बदलना:** `autopost/channels/` की फ़ाइल में `times`। तीन समय लिखेंगे तो दिन में तीन वीडियो जाएँगे।
- **एक वीडियो रोकना:** `queue.json` में `"status": "hold"`। **पूरा चैनल रोकना:** `enabled: false`।
- जो schedule हो चुका है उसे YouTube Studio से बदलें या हटाएँ। हटाया हुआ वीडियो दोबारा नहीं जाता।

## यह अपने आप क्या संभालता है

- **चैनल मिक्स नहीं होते।** हर चैनल का अपना folder, अपनी सूची और अपना login है, और upload से पहले चैनल की id मिलाई जाती है। गड़बड़ हो तो upload नहीं होता।
- **क्रम:** वीडियो फ़ाइल के नाम वाले नंबर से जाते हैं, जो वीडियो पर भी लिखा है। एक नंबर दो बार हो तो रुक जाता है।
- **दो बार नहीं जाता:** `queue.json`, अपनी सूची (`autopost-state` branch) और YouTube पर मौजूद titles, तीनों देखता है।
- जिस समय पर पहले से कोई वीडियो लगा हो, उस पर दूसरा नहीं लगाता।
- इसके भेजे किसी वीडियो को YouTube reject कर दे, तो उस चैनल की posting रुक जाती है।
- यह पुराने वीडियो को न बदलता है, न हटाता है। सिर्फ नए जोड़ता है।
- Login बंद हो, queue खत्म हो या कुछ और बिगड़े, तो run लाल होता है और GitHub email भेजता है।

## Code

```
pip install -r autopost/requirements.txt pytest
python -m pytest autopost
python autopost/autopost.py validate
```
