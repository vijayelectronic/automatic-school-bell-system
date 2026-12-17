# GitHub Pages पर ऑटोमैटिक वेबसाइट लाइव करने की गाइड (Hindi)

इस प्रोजेक्ट में `.github/workflows/deploy.yml` पहले से तैयार है। जैसे ही आप कोड GitHub पर डालेंगे, वेबसाइट अपने आप बनकर लाइव हो जाएगी।

## चरण-दर-चरण (Click-by-Click) निर्देश

1. **GitHub पर नया Repository बनाएँ:**
   - GitHub में लॉगिन करें → `+` → `New repository` दबाएँ।
   - Repository का नाम चुनें (जैसे `school-bell-india`), इसे **Public** रखें (फ्री GitHub Pages के लिए) और **Create repository** दबाएँ।
   - अभी कोई फाइल मैन्युअल अपलोड न करें; ऊपर दिखने वाला `https://github.com/USERNAME/REPO.git` URL कॉपी करें।

2. **प्रोजेक्ट में अपना अंतिम URL व टाइटल जोड़ें:**
   - इस फ़ोल्डर में `CHANGE_DOMAIN.bat` पर डबल-क्लिक करें।
   - पूछा गया URL भरें (जैसे `https://USERNAME.github.io/REPO` या आपका कस्टम डोमेन), Hosting Provider में `github-pages` लिखें, और Repository URL दें।
   - या सीधे Antigravity को अपना फाइनल **Repository URL**, **Website Title** और **Hosting = GitHub** बता दें — Antigravity `site.config.json` अपडेट कर देगा।

3. **GitHub Settings में GitHub Actions चुनें (सबसे ज़रूरी चरण):**
   - अपने GitHub Repository पेज पर ऊपर **Settings** टैब खोलें।
   - बाईं ओर **Pages** पर क्लिक करें।
   - **Build and deployment → Source** में ड्रॉपडाउन से **GitHub Actions** चुनें (ध्यान रहे: `Deploy from a branch` नहीं चुनना है)।

4. **कोड अपलोड (Push) करें:**
   - पहले `CHECK_WEBSITE.bat` चलाकर सुनिश्चित करें कि 0 त्रुटियाँ हैं।
   - `git remote add origin <आपका-REPO-URL>` जोड़ें और `DEPLOY_GITHUB.bat` चलाएँ (या Antigravity को अनुमति दें)।
   - GitHub के **Actions** टैब में 1–2 मिनट में हरा टिक आ जाएगा और आपकी वेबसाइट लाइव हो जाएगी!

5. **भविष्य में हर बदलाव अपने आप लाइव होगा:**
   - जब भी आप कोई बदलाव करके `DEPLOY_GITHUB.bat` या `git push` करेंगे, GitHub Actions `dist/` को फिर से बनाकर लाइव वेबसाइट अपडेट कर देगा।
