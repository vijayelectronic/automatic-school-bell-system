# Google Search Console और Bing Webmaster Tools गाइड (Hindi)

> ध्यान दें: किसी भी वेबसाइट के लाइव हुए बिना कभी यह न मानें कि वह Google में इंडेक्स हो गई है। लाइव URL आने के बाद नीचे दिए कदम उठाएँ।

## 1. Google Search Console में वेबसाइट जोड़ना
1. https://search.google.com/search-console खोलें।
2. **Add Property** दबाएँ:
   - यदि आपका अपना कस्टम डोमेन है: **Domain** या **URL prefix** चुनें (जैसे `https://www.yourdomain.in/`)।
   - यदि वेबसाइट GitHub Pages या GitLab Pages के सबडायरेक्टरी में है (जैसे `https://USER.github.io/REPO/`): **केवल URL prefix** चुनें और पूरा स्लैश सहित पता डालें।
3. सत्यापन के लिए मिला HTML मेटा टैग `verification` कोड कॉपी करें और `CHANGE_DOMAIN.bat` या `site.config.json` में `searchConsoleVerification` में डालकर वेबसाइट रीबिल्ड व पुश करें।
4. सत्यापित होने के बाद बाईं ओर **Sitemaps** में जाएँ और जमा करें:
   - `sitemap.xml`
   - `sitemap-images.xml`
5. **URL Inspection** में मुख्य पेज (`index.html`, `india.html`, `demo.html`, `zones.html`) जाँचें कि HTTP 200 और सही Canonical दिख रहा है।

## 2. Bing Webmaster Tools (ChatGPT Search व Microsoft Bing के लिए महत्वपूर्ण)
1. https://www.bing.com/webmasters खोलें।
2. **Add Site** (या Google Search Console से Import) चुनें।
3. यदि मेटा टैग सत्यापन मिले, तो `site.config.json` के `bingVerification` में कोड डालकर पुश करें।
4. `sitemap.xml` और `sitemap-images.xml` सबमिट करें।

## 3. मासिक SEO और पूछताछ ट्रैकिंग (`seo/MONTHLY_SEO_REPORT_TEMPLATE.csv`)
हर महीने के अंत में केवल वास्तविक Search Console डेटा और अपनी फोन/WhatsApp डायरी से भरें:
- Impressions, Organic Clicks, CTR, Average Position, Indexed Pages, और स्कूल से प्राप्त वास्तविक फोन कॉल / WhatsApp / पक्की डेमो बुकिंग।
- बिना वास्तविक Analytics/Search Console खाते के कभी अनुमानित आंकड़े न लिखें।
