# बैकअप और रोलबैक गाइड (Backup & Rollback Guide)

## 1. सुरक्षित बैकअप कहाँ है?
- आपकी मूल अपलोड की गई ZIP (`Vijay_School_Bell_India_SEO_12.zip`) और उसका अनछुआ बैकअप `_backup_original/IndiaBell/` फ़ोल्डर में सुरक्षित हैं।
- जब भी `scripts/manage_content.py update-page` चलता है, पुरानी फ़ाइल अपने आप `_backup_edits/<दिनांक_समय>/` में सेव हो जाती है।

## 2. Git से रोलबैक कैसे करें?
यदि कोई बदलाव पसंद न आए या गलती हो जाए:
1. पिछले बदलाव देखने के लिए: `git log --oneline -n 10`
2. किसी एक फ़ाइल को पिछली सही स्थिति में वापस लाने के लिए:
   `git checkout -- content/index.md`
3. पूरे पिछले कमिट पर सुरक्षित वापस जाने के लिए (बिना इतिहास मिटाए):
   `git revert <commit-hash>`
   फिर `python build.py` और `python verify.py` चलाकर पुश करें; CI/CD अपने आप पुरानी सही वेबसाइट को फिर से लाइव कर देगा।

## 3. अलग Source और Deploy पैकेज बनाना
किसी भी समय साफ़ Source ZIP और Deploy ZIP बनाने के लिए चलाएँ:
`python scripts/package_release.py`
यह `_releases/` फ़ोल्डर में दोनों अलग-अलग ZIP पैकेज तैयार कर देगा।
