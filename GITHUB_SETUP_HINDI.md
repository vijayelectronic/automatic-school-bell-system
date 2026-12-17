# GitHub Pages सेटअप और ऑटोमैटिक डिप्लॉय गाइड (Hindi)

1. अपने GitHub खाते में एक नया **Public** Repository बनाएँ (जैसे `school-bell-india`)।
2. प्रोजेक्ट फ़ोल्डर में **`SET_SITE_URL.bat`** चलाएँ और अपना GitHub Repo URL व अंतिम टाइटल डालें। (या Antigravity को Repo URL बता दें।)
3. GitHub Repository में **Settings → Pages → Build and deployment → Source** खोलकर **GitHub Actions** चुनें।
4. **`CHECK_WEBSITE.bat`** चलाएँ (0 त्रुटियाँ होनी चाहिए)।
5. **`DEPLOY_GITHUB.bat`** पर डबल-क्लिक करें, अपनी पुष्टि से कोड GitHub पर Push करें।
6. GitHub के **Actions** टैब में `.github/workflows/deploy.yml` अपने आप चलकर केवल `dist/` को लाइव कर देगा।
7. यदि सबडायरेक्टरी URL (`https://USERNAME.github.io/REPO/`) मिलता है, तो ध्यान रखें कि `robots.txt` होस्टनेम के रूट पर ही लागू होता है; इसलिए Google Search Console में **URL-prefix** प्रॉपर्टी के रूप में पूरा प्रोजेक्ट URL जोड़कर `sitemap.xml` जमा करें।
