# प्रोडक्शन लॉन्च चेकलिस्ट (Deployment Checklist)

लाइव प्रकाशन से पहले हर बिंदु को जाँचें:

- [ ] `site.config.json` में अंतिम `siteTitle`, `hostingProvider`, `repositoryURL` और वास्तविक `productionURL` / `customDomain` भरा हुआ है।
- [ ] `python scripts/generate_seo.py` और `python build.py` बिना त्रुटि के चला।
- [ ] `python verify.py` चलाकर 0 त्रुटियाँ पुष्टि हुईं (सभी 21 पेज, 2000–3000 शब्द, SHA-256 मूल फोटो जाँच, रूट व सबडायरेक्टरी सिमुलेशन पास)।
- [ ] `python scripts/browser_test.py` द्वारा Desktop (1920, 1366, 1024) व Mobile (320, 360, 390, 768) पर 0 हॉरिज़ॉन्टल ओवरफ्लो और 0 कंसोल त्रुटि जाँची गई।
- [ ] उत्पादन (`dist/`) में कहीं भी `noindex`, `Disallow: /`, `example.com`, `localhost` या नकली कीमतें नहीं हैं।
- [ ] फोन `tel:+918090090051` और WhatsApp `https://wa.me/918090090051` तथा पता `9 Purani Bazar, Unnao, Uttar Pradesh, India` सही दिख रहे हैं।
- [ ] वेबसाइट पर केवल Automatic School Voice Bell System सामग्री है (कोई CCTV, लैपटॉप या टीवी मरम्मत सेवा नहीं जुड़ी)।
- [ ] GitHub Pages में `Settings -> Pages -> Source: GitHub Actions` चुना गया है (या GitLab में `Deploy -> Pages` पब्लिक है)।
- [ ] लाइव होने के बाद वास्तविक HTTPS URL, `sitemap.xml`, `robots.txt` और मोबाइल व्यू ब्राउज़र में जाँचा गया है।
- [ ] Google Search Console व Bing Webmaster Tools में असली URL प्रॉपर्टी जोड़कर `sitemap.xml` सबमिट किया गया है।
