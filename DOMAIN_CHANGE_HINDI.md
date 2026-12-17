# डोमेन या रिपॉजिटरी URL बदलने की गाइड (Hindi)

जब भी आप वेबसाइट को किसी नए डोमेन (जैसे `https://www.yourdomain.in`) या नए GitHub/GitLab रिपॉजिटरी पर शिफ्ट करें:

1. **`CHANGE_DOMAIN.bat`** (या `SET_SITE_URL.bat`) पर डबल-क्लिक करें।
2. अपना नया रिपॉजिटरी URL या कस्टम HTTPS डोमेन दर्ज करें।
3. स्क्रिप्ट अपने आप अपडेट कर देगी:
   - `site.config.json` (`productionURL`, `customDomain`, `baseURL`, `basePath`, `hostingProvider`)
   - `dist/CNAME` (GitHub कस्टम डोमेन के लिए)
   - सभी 21 HTML पेजों के नेविगेशन, ब्रेडक्रंब, इमेज, वीडियो, CSS, JS, Favicon और Manifest पथ
   - सभी Canonical, Open Graph, Twitter Card और JSON-LD URLs
   - `robots.txt`, `sitemap.xml`, `sitemap-images.xml`, `sitemap-videos.xml`, `llms.txt` और `llms-full.txt`
   - `404.html` के सभी रिकवरी लिंक।
4. उसके बाद **`CHECK_WEBSITE.bat`** चलाकर 0 त्रुटियों की पुष्टि करें और फिर Git Push करें।
