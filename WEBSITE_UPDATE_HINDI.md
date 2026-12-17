# वेबसाइट अपडेट करने की सरल गाइड (Hindi)

## नियम: हमेशा स्रोत फ़ाइलें बदलें (`dist/` नहीं)
- वेबसाइट का पाठ बदलने के लिए: `content/*.md`
- फोन, WhatsApp, पता, फीचर, फोटो या FAQ बदलने के लिए: `data/*.json` या `site.config.json`
- हर बदलाव के बाद **`BUILD_WEBSITE.bat`** और **`CHECK_WEBSITE.bat`** चलाएँ।

## रोज़मर्रा के काम
1. **नंबर/पता/शीर्षक बदलें:** `UPDATE_WEBSITE.bat` → विकल्प `1` या `2`।
2. **नया फीचर जोड़ें:** `UPDATE_WEBSITE.bat` → विकल्प `3`।
3. **नई फोटो जोड़ें:** `ADD_IMAGE.bat` चलाएँ (असली मशीन व `vijay.png` सुरक्षित रहते हैं; नई फोटो के लिए अपने आप WebP व `sitemap-images.xml` अपडेट होता है)।
4. **नया लेख या पेज जोड़ें:** `python scripts/manage_content.py add-page --slug ... --title ... --h1 ... --desc ... --md-file ... --kind article`
5. **बैकअप लें:** `BACKUP_WEBSITE.bat` चलाएँ — साफ़ Source ZIP व Deploy ZIP `_releases/` में बन जाएँगे।
6. **प्रीव्यू देखें:** `START_PREVIEW.bat` चलाएँ।
