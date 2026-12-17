# ANTIGRAVITY PROJECT RULES & ARCHITECTURE GUIDE

यह दस्तावेज़ वर्तमान प्रोजेक्ट संरचना, सुरक्षित संपादन नियम, URL/BasePath तर्क और भविष्य के Antigravity सत्रों के लिए संपूर्ण संदर्भ प्रदान करता है।

## प्रोजेक्ट फ़ोल्डर संरचना (Project Architecture)
- `site.config.json` — संपूर्ण वेबसाइट, डोमेन, रिपॉजिटरी, होस्टिंग प्रोवाइडर, और संपर्क सेटिंग्स का केंद्रीय स्रोत।
- `content/*.md` — 12 मुख्य विस्तृत गाइड (प्रत्येक 2,000–3,000 शब्द) तथा 9 सहायक पृष्ठ (`contact`, `product-service`, `installation-enquiry`, `image-gallery`, `video-gallery`, `privacy-policy`, `terms`, `sitemap`, `404`)।
- `data/*.json` — उत्पाद विनिर्देश (`products.json`), 44+ विशेषताएँ (`features.json`), इमेज कैटलॉग (`gallery.json`), वीडियो (`videos.json`), FAQ (`faq.json`), संपर्क (`contact.json`), नेविगेशन (`navigation.json`), SEO व मेटाडेटा (`seo.json`), लेख (`articles.json`), तथा मूल सुरक्षा हैश (`original_checksums.json`)।
- `assets/` —
  - `assets/images/products/` — मूल मशीन और UI तस्वीरें (अछूती / untouched SHA-256 सत्यापित)।
  - `assets/images/schools/` — स्कूल उदाहरण तस्वीरें + `optimized/` में मोबाइल/डेस्कटॉप WebP प्रतियाँ।
  - `assets/images/gallery/` — नई जोड़ी जाने वाली गैलरी तस्वीरें।
  - `assets/videos/` — `school.mp4` और पोस्टर इमेज।
  - `assets/icons/` — SVG लोगो, `favicon.ico`, PWA आइकन और OG शेयर कार्ड।
  - `assets/css/style.css`, `assets/js/app.js` — हल्का, तेज़, बिना किसी भारी फ्रेमवर्क वाला फ्रंटएंड।
- `scripts/` — `url_utils.py`, `build.py`, `publish.py`, `verify.py`, `manage_assets.py`, `manage_content.py`, `generate_seo.py`, `browser_test.py`, `package_release.py`।
- `seo/` — `Keywords_India.csv`, `SEO_PLAN.md`, `KEYWORD_PAGE_MAPPING.md`, `keyword_mapping.csv`, `MONTHLY_SEO_REPORT_TEMPLATE.csv`।
- `reports/` — स्वचालित बिल्ड, ब्राउज़र, और Lighthouse जाँच रिपोर्ट।
- `dist/` — केवल पब्लिक वेबसाइट आउटपुट (तैनाती के लिए)।
- `_backup_original/` — मूल ZIP फ़ाइल का सुरक्षित बैकअप (संपादित न करें)।

## URL और Subdirectory BasePath नियम (`scripts/url_utils.py`)
यह वेबसाइट रूट डोमेन (`https://domain.in/` या `https://username.github.io/`) और सबडायरेक्टरी (`https://username.github.io/repo/` या `https://namespace.gitlab.io/project/`) दोनों पर बिना टूटे लिंक के काम करती है।
- रिज़ॉल्यूशन प्राथमिकता: `CLI argument` → `SITE_BASE_URL (CI env)` → `customDomain` → `productionURL` → `Preview Mode (noindex)`।
- यदि `SITE_BASE_URL` खाली है तो प्रीव्यू बिल्ड में जानबूझकर `noindex` और `robots.txt: Disallow: /` रहता है ताकि अधूरा/स्थानीय प्रीव्यू सर्च इंजन में न जाए।

## Antigravity संपादन प्रोटोकॉल (Mandatory 12-Step Rule)
1. स्रोत फ़ाइलें (`content/`, `data/`, `site.config.json`) पढ़ें।
2. केवल स्रोत फ़ाइलें बदलें (`dist/` सीधे न बदलें)।
3. मूल मशीन फ़ोटो और `vijay.png` को कभी न काटें/बदलें।
4. `python scripts/generate_seo.py` और `python build.py` चलाएँ।
5. `python verify.py` और `python scripts/browser_test.py` से 0 त्रुटि सत्यापित करें।
6. उपयोगकर्ता को बदली गई फ़ाइलों का संक्षिप्त सारांश हिंदी में दें।
7. केवल उपयोगकर्ता की अनुमति मिलने पर ही Git commit और push करें।
