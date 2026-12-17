# GitLab Pages पर ऑटोमैटिक वेबसाइट लाइव करने की गाइड (Hindi)

इस प्रोजेक्ट में `.gitlab-ci.yml` पहले से तैयार है। यह `CI_PAGES_URL` और आधुनिक `pages.publish: dist` सिंटैक्स का उपयोग करता है।

## चरण-दर-चरण (Click-by-Click) निर्देश

1. **GitLab पर नया Project बनाएँ:**
   - अपने GitLab खाते में लॉगिन करें → **New project → Create blank project** चुनें।
   - प्रोजेक्ट का नाम रखें, Visibility चुनें (या Pages Access में **Everyone** चुनें ताकि स्कूल संचालक और Google बिना लॉगिन वेबसाइट देख सकें) और प्रोजेक्ट बनाएँ।

2. **Hosting और URL सेट करें:**
   - `CHANGE_DOMAIN.bat` चलाकर Hosting Provider में `gitlab-pages` लिखें (और अपना Repository URL व GitLab Pages URL / Custom Domain भरें), या Antigravity को बताएँ।
   - **महत्वपूर्ण:** GitLab के नए वर्ज़न में कभी-कभी **Unique Domain** URL (जैसे `https://project-abc123.gitlab.io/`) मिलता है और कभी `https://namespace.gitlab.io/project/`। हमारा `.gitlab-ci.yml` स्वचालित रूप से GitLab के असली `CI_PAGES_URL` से पूरी वेबसाइट के लिंक, Canonical और Sitemap बनाता है!

3. **कोड Push करें:**
   - `git remote add origin <आपका-GITLAB-REPO-URL>` सेट करें।
   - `DEPLOY_GITLAB.bat` चलाएँ (या Antigravity को Push की अनुमति दें)।

4. **Pipeline और Live URL जाँचें:**
   - GitLab में बाईं ओर **Build → Pipelines** में जाकर देखें कि `build_site`, `verify_site` और `pages` तीनों हरे (Passed) हो गए।
   - उसके बाद **Deploy → Pages** खोलें — वहाँ आपका लाइव HTTPS लिंक दिखेगा।
   - ध्यान दें: यदि आप GitLab से GitHub या GitHub से GitLab पर शिफ्ट करते हैं, तो `site.config.json` में `hostingProvider` अपडेट करें ताकि केवल चुना हुआ होस्ट ही साइट प्रकाशित करे।
