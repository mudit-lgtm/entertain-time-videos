# Autopost: YouTube पर अपने आप schedule करने वाला टूल

हर सुबह करीब 8 बजे यह अपने आप चलता है, अगले 2 दिनों के खाली समय देखता है और queue के अगले वीडियो
title, caption, hashtags और publish time के साथ YouTube पर **schedule** कर देता है। तय समय पर YouTube खुद उन्हें public करता है।

खर्चा: **₹0** (YouTube API और public repo पर GitHub Actions, दोनों मुफ़्त)।

**इस चैनल पर upload सिर्फ यही टूल करे।** Windsor.ai या किसी chat से साथ में upload न करवाएँ, वरना वीडियो दो बार जा सकते हैं।

## एक बार का setup (करीब 20 मिनट, फ़ोन के browser से भी होगा)

Google के बटन के नाम थोड़े अलग दिख सकते हैं।

### 1. Google Cloud में project

1. https://console.cloud.google.com खोलें, नया project बनाएँ (नाम कुछ भी)। Card या billing की ज़रूरत नहीं।
2. https://console.cloud.google.com/apis/library/youtube.googleapis.com खोलकर **Enable** दबाएँ।
3. https://console.cloud.google.com/auth/overview पर **Get started**: नाम `My uploader`, अपना email, Audience में **External**।
4. **Audience** पेज पर **Publish app** दबाएँ, ताकि status **In production** हो जाए।
   यह ज़रूरी है: `Testing` में token 7 दिन में बंद हो जाता है। Verification के लिए apply नहीं करना है।

### 2. Client बनाएँ

1. https://console.cloud.google.com/auth/clients → **Create client** → **Web application**
2. **Authorized redirect URIs** में यह ठीक ऐसे ही डालें: `https://developers.google.com/oauthplayground`
3. **Create**। अब जो **Client ID** और **Client secret** दिखें, उन्हें संभाल लें।

### 3. हर चैनल का token

1. https://developers.google.com/oauthplayground खोलें।
2. ऊपर दाईं ओर ⚙️ → **Use your own OAuth credentials** पर टिक → Client ID और Client secret डालें।
3. बाईं ओर नीचे के खाने में यह डालें और **Authorize APIs** दबाएँ: `https://www.googleapis.com/auth/youtube`
4. चैनल वाला Google account चुनें, और अगर पूछे तो सही चैनल भी।
   "Google hasn't verified this app" आएगा, क्योंकि app आपका अपना है: **Advanced** → **Go to My uploader** → **Allow**।
5. **Exchange authorization code for tokens** दबाएँ और **Refresh token** copy करें।

दूसरे और तीसरे चैनल के लिए यही स्टेप 3 उस चैनल के account से दोहराएँ। स्टेप 1 और 2 दोबारा नहीं करने।
चैनल के **owner** account से ही होगा; YouTube Studio में सिर्फ manager बनाए गए email से नहीं।

### 4. GitHub में डालें

https://github.com/mudit-lgtm/entertain-time-videos/settings/secrets/actions → **New repository secret**:

| नाम | क्या डालना है |
| --- | --- |
| `GOOGLE_CLIENT_ID` | Client ID |
| `GOOGLE_CLIENT_SECRET` | Client secret |
| `YT_REFRESH_TOKEN_1` | Entertain Time का refresh token |
| `YT_REFRESH_TOKEN_2`, `YT_REFRESH_TOKEN_3` | बाकी चैनल, जब जोड़ने हों |

ये चीज़ें chat में या किसी फ़ाइल में कभी न डालें। यह repo public है: Secrets वाली जगह सुरक्षित है, फ़ाइलें सबको दिखती हैं।

### 5. पहले जाँच, फिर चालू

टूल शुरू में **बंद** है (`enabled: false`), यानी secrets डालने के बाद भी कुछ upload नहीं करता।

1. https://github.com/mudit-lgtm/entertain-time-videos/actions/workflows/autopost.yml → **Run workflow** → mode **plan**। यह सिर्फ चैनल का नाम और आने वाला schedule दिखाता है।
2. चैनल और schedule सही हों तो `autopost/channels/entertain-time.yml` में `enabled: true` करें।

## रोज़ का काम

- **नए वीडियो:** mp4 चैनल के folder में और उसकी जानकारी उस चैनल की `queue.json` में। तरीका मुख्य `README.md` में लिखा है, वीडियो बनाने वाली chat उसे पढ़कर कर सकती है।
- **समय या गिनती बदलना:** `autopost/channels/` की फ़ाइल में `times`। तीन समय लिखेंगे तो दिन में तीन वीडियो जाएँगे।
- **एक वीडियो रोकना:** `queue.json` में `"status": "hold"`। **पूरा चैनल रोकना:** `enabled: false`।
- **Hacked और Tongue Twister:** जगह बनी है पर बंद है। चैनल जुड़ने के बाद "plan" से मिली id `channel_id` में लिखें और `enabled: true` करें।
- जो schedule हो चुका है उसे YouTube Studio से बदलें या हटाएँ। हटाया हुआ वीडियो दोबारा नहीं जाता।

## यह अपने आप क्या संभालता है

- **चैनल मिक्स नहीं होते।** हर चैनल का अपना folder, अपनी सूची और अपना token है, और upload से पहले चैनल की id मिलाई जाती है। गड़बड़ हो तो upload नहीं होता।
- **क्रम:** वीडियो फ़ाइल के नाम वाले नंबर से जाते हैं, जो वीडियो पर भी लिखा है। एक नंबर दो बार हो तो रुक जाता है।
- **दो बार नहीं जाता:** `queue.json`, अपनी सूची (`autopost-state` branch) और YouTube पर मौजूद titles, तीनों देखता है।
- जिस समय पर पहले से कोई वीडियो लगा हो, उस पर दूसरा नहीं लगाता।
- इसके भेजे किसी वीडियो को YouTube reject कर दे, तो उस चैनल की posting रुक जाती है।
- यह पुराने वीडियो को न बदलता है, न हटाता है। सिर्फ नए जोड़ता है।
- Token बंद हो, queue खत्म हो या कुछ और बिगड़े, तो run लाल होता है और GitHub email भेजता है।

## Code

```
pip install -r autopost/requirements.txt pytest
python -m pytest autopost
python autopost/autopost.py validate
```
