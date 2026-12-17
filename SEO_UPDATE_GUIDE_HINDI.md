# SEO और AI Search अपडेट गाइड (Hindi)

यह गाइड बताती है कि आप बिना किसी तकनीकी जोखिम के पेज टाइटल, मेटा डिस्क्रिप्शन, कीवर्ड मैपिंग और क्रॉलर नियम कैसे अपडेट कर सकते हैं।

## 1. टाइटल, डिस्क्रिप्शन या संबंधित लिंक बदलना
- फ़ाइल खोलें: `data/seo.json` (या `UPDATE_WEBSITE.bat` → विकल्प `2`)।
- या Python कमांड चलाएँ:
  `python scripts/manage_content.py update-seo --page demo --title "नया टाइटल" --desc "नया डिस्क्रिप्शन"`
- हर पेज का `title` और `description` अद्वितीय (unique) रखें; केवल कीवर्ड की लिस्ट न भरें।

## 2. Sitemap, Robots.txt और Keyword रिपोर्ट दोबारा बनाना
- `GENERATE_SEO.bat` पर डबल-क्लिक करें (या `python scripts/generate_seo.py` चलाएँ)।
- यह `seo/KEYWORD_PAGE_MAPPING.md`, `dist/sitemap.xml`, `dist/sitemap-images.xml`, `dist/robots.txt`, `dist/llms.txt` और JSON-LD को फिर से बनाएगा।

## 3. AI Search (Google AI Overviews, ChatGPT Search, Perplexity) नीति
- `site.config.json` में `crawlerPolicy` देखें:
  - `allowGooglebot: true` और `allowOAISearchBot: true` — पब्लिक सर्च में दिखने के लिए।
  - `allowAITrainingCrawlers: true/false` — आप स्वतंत्र रूप से चुन सकते हैं कि AI ट्रेनिंग बॉट (`GPTBot`, `CCBot`) को अनुमति देनी है या नहीं।
- ध्यान दें: कोई भी सिस्टम Google या ChatGPT रैंकिंग की गारंटी नहीं देता; सही, तथ्यात्मक जानकारी और स्पष्ट Q&A ही सबसे अच्छा तरीका है।
