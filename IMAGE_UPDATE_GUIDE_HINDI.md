# फोटो और वीडियो अपडेट गाइड (Hindi)

## महत्वपूर्ण सुरक्षा नियम (Original Hardware Protection)
`assets/images/products/` में रखी **असली मशीन और मालिक की फोटो** (`front.webp`, `back.webp`, `working-demo.webp`, `junior-table.webp`, `profiles.webp`, `zone-master.webp`, `system-time.webp`, `vijay.png`) को कभी AI से न बदलें, न काटें (crop) और न पावर केबल/लेबल हटाएँ। `verify.py` हर बार इनकी SHA-256 जाँच करता है।

## नई गैलरी या स्कूल की फोटो कैसे जोड़ें?
1. **`ADD_IMAGE.bat`** पर डबल-क्लिक करें।
2. अपनी नई फोटो (`.jpg`, `.png`, `.webp`) का पूरा पथ पेस्ट करें।
3. बिना स्पेस वाली छोटी ID लिखें (जैसे `school-install-1`)।
4. स्पष्ट हिंदी ALT विवरण लिखें (जैसे `उन्नाव के स्कूल कार्यालय में लगी ऑटोमैटिक स्कूल बेल`)।
5. स्क्रिप्ट अपने आप:
   - मूल फोटो `assets/images/gallery/` में सुरक्षित रखेगी,
   - मोबाइल (640px) और डेस्कटॉप (1200px) के लिए हल्की WebP प्रतियाँ बनाएगी,
   - `data/gallery.json` अपडेट करेगी,
   - वेबसाइट और `sitemap-images.xml` को फिर से तैयार करेगी!

## वीडियो कैसे जोड़ें या बदलें?
कमांड चलाएँ:
`python scripts/manage_assets.py update-video --id demo-2 --title-hi "शीर्षक" --desc-hi "विवरण" --file "वीडियो-पाथ.mp4"`
या YouTube लिंक जोड़ने के लिए `--youtube "https://..."` दें। ध्यान रहे: बड़े वीडियो GitHub/GitLab की फ़ाइल सीमा (50–100 MB) से कम रखें।
