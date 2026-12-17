# वेबसाइट लाइव प्रकाशन (Deployment Guide — Hindi)

यह गाइड आपको स्थानीय प्रीव्यू से लाइव सार्वजनिक वेबसाइट (GitHub Pages, GitLab Pages या Custom Domain) पर जाने के पूरे चरण बताती है।

## लाइव करने से पहले आवश्यक 4 बातें
1. आपका अंतिम वेबसाइट शीर्षक (`siteTitle`)
2. होस्टिंग विकल्प (`github-pages` या `gitlab-pages`)
3. आपका वास्तविक रिपॉजिटरी URL (`repositoryURL`)
4. कस्टम डोमेन (`customDomain`, यदि उपलब्ध हो — वरना खाली छोड़ें)

## 1-क्लिक सेटअप और प्रकाशन
1. **`SET_SITE_URL.bat`** (या `CHANGE_DOMAIN.bat`) पर डबल-क्लिक करें।
2. जब आप अपना GitHub या GitLab रिपॉजिटरी URL डालेंगे, तो स्क्रिप्ट अपने आप होस्टिंग प्रोवाइडर पहचान लेगी और सभी 21 पेज, Canonical, JSON-LD, `robots.txt`, `sitemap.xml`, `sitemap-images.xml`, `sitemap-videos.xml`, `llms.txt`, `llms-full.txt`, और `manifest.webmanifest` को नए HTTPS पते के साथ बना देगी।
3. **`CHECK_WEBSITE.bat`** चलाकर पुष्टि करें कि 0 त्रुटियाँ हैं।
4. GitHub के लिए **`GITHUB_SETUP_HINDI.md`** या GitLab के लिए **`GITLAB_SETUP_HINDI.md`** फॉलो करके कोड पुश करें।
5. लाइव होने के बाद [SEARCH_CONSOLE_BING_GUIDE_HINDI.md](seo/SEARCH_CONSOLE_BING_GUIDE_HINDI.md) के अनुसार Search Console और Bing Webmaster में `sitemap.xml` सबमिट करें।
