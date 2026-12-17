# डोमेन या रिपॉजिटरी URL बदलने की गाइड (Hindi)

जब आप अपना अंतिम GitHub/GitLab रिपॉजिटरी बनाते हैं या नया कस्टम डोमेन (जैसे `https://www.yourdomain.in`) खरीदते हैं, तो पूरी वेबसाइट को एक बार में नए पते पर अपडेट करने के लिए यह तरीका अपनाएँ:

## 1-क्लिक तरीका (`CHANGE_DOMAIN.bat`)
1. **`CHANGE_DOMAIN.bat`** पर डबल-क्लिक करें।
2. पूरा **HTTPS URL** दर्ज करें:
   - GitHub प्रोजेक्ट पेज उदाहरण: `https://USER.github.io/REPO` (या रूट: `https://USER.github.io`)
   - GitLab पेज उदाहरण: `https://NAMESPACE.gitlab.io/PROJECT` (या GitLab Unique Domain URL)
   - कस्टम डोमेन उदाहरण: `https://www.yourdomain.in`
3. Hosting Provider चुनें (`github-pages`, `gitlab-pages` या `custom`)।
4. अपना Website Title और Repository URL दर्ज करें।
5. स्क्रिप्ट अपने आप `site.config.json` अपडेट करेगी, कस्टम डोमेन होने पर GitHub के लिए `dist/CNAME` बनाएगी, और सभी 21 पेजों के नेविगेशन, इमेज/CSS/JS पथ, Canonical, Open Graph, JSON-LD, `sitemap.xml`, `robots.txt` और `404.html` को नए पते पर अपडेट कर देगी!

## रूट डोमेन बनाम सबडायरेक्टरी (`robots.txt` नियम)
- यदि आपकी वेबसाइट कस्टम डोमेन या `USER.github.io` (रूट) पर है, तो `robots.txt` पूरे डोमेन के रूट पर काम करता है।
- यदि वेबसाइट किसी सबडायरेक्टरी (`/REPO/`) पर है, तो सर्च इंजन केवल मुख्य होस्ट के रूट `https://HOST/robots.txt` को पढ़ते हैं। इसलिए सबडायरेक्टरी होस्टिंग में हमेशा Google Search Console में **URL-prefix** प्रॉपर्टी (`https://USER.github.io/REPO/`) जोड़कर Sitemap सबमिट करें।
