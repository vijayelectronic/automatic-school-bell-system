# GitLab Pages सेटअप और ऑटोमैटिक डिप्लॉय गाइड (Hindi)

1. अपने GitLab खाते में नया प्रोजेक्ट बनाएँ और Pages Visibility को **Everyone** रखें।
2. प्रोजेक्ट फ़ोल्डर में **`SET_SITE_URL.bat`** चलाएँ और GitLab प्रोजेक्ट URL व अंतिम टाइटल भरें (या `site.config.json` में `"hostingProvider": "gitlab-pages"` सेट करें)।
3. **`CHECK_WEBSITE.bat`** चलाकर सभी 21 पेज, लिंक, सैंपल रूट व सबडायरेक्टरी बिल्ड सत्यापित करें।
4. **`DEPLOY_GITLAB.bat`** से कोड Push करें।
5. GitLab के **Build → Pipelines** में `build_site`, `verify_site` और `pages` चरण स्वचालित चलेंगे और `CI_PAGES_URL` (चाहे मानक प्रोजेक्ट पाथ हो, Unique Domain हो या Custom Domain) के अनुसार `dist/` पब्लिश करेंगे।
6. **Deploy → Pages** में लाइव HTTPS URL देखें और उसे Search Console / Bing Webmaster में जोड़ें।
