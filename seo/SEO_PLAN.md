# विषय और खोज का उद्देश्य

| फाइल | मुख्य खोज | सहायक विषय | अगला कदम |
|---|---|---|---|
| index | Automatic School Bell System in Hindi | स्कूल वॉयस बेल, तीन ज़ोन, बिना कंप्यूटर | समय चुनना और फिल्म देखना |
| profiles | school bell PTM meeting mode | sports day, exam, winter, शनिवार, half day | सही प्रोफाइल चुनना |
| settings | ऑटोमैटिक स्कूल बेल सेटिंग कैसे करें | मोबाइल, VGA मॉनिटर, समय, पिन, बिजली | समस्या पहचानना |
| voice | Hindi school announcement MP3 script | स्टाफ कॉल, प्रार्थना, हाज़िरी, लंच | खुद रिकॉर्ड करना |
| demo | school bell system price Unnao | कानपुर, लखनऊ, PA सिस्टम, इंस्टॉलेशन | जरूरत भेजना |

## सार्वजनिक लॉन्च
- सभी पेज HTML में रखें। मुख्य उत्तर, असली फोटो और सही फोन एक साथ मिलें। केवल विषय से जुड़े संदर्भों में ही खोज शब्द रखें।
- वास्तविक डोमेन मिलने पर publish.py साइटमैप, JSON-LD, robots और कैनॉनिकल जोड़ता है। Googlebot और OAI-SearchBot हेतु सार्वजनिक पेजों पर HTTP 200 तथा CDN नियम जाँचें। लॉगिन, bot challenge या निजी जानकारी वाले हिस्सों को पब्लिक न करें। Search crawler और training crawler अलग होते हैं। इस बिल्ड में सामान्य सार्वजनिक सामग्री सभी के लिए उपलब्ध है। मालिक की अलग नीति हो तो robots बदलें।
- Google Search Console में स्वामित्व सत्यापित करके sitemap.xml भेजें। मुख्य पेज और अन्य 11 URL का live inspection करें। title, description, image preview और फोन को लाइव डोमेन पर दोबारा जाँचें।
- असली कीमत, ऑफर या रिव्यू न मिलने तक संबंधित schema न जोड़ें। केवल Product होने से rich result निश्चित नहीं है। मार्कअप वैधता अलग जाँचें। स्वीकृत इंस्टॉलेशन तस्वीरों, वास्तविक टेस्ट और डेमो वीडियो का संदर्भ मिलने पर जोड़ें।
- हर महीने खोज प्रश्न, impressions, clicks और मिली पूछताछ का मिलान करें। बिना सहमति किसी स्कूल की जानकारी analytics में न डालें। नई जानकारी पर लेख सुधारें। दोहराए गए मोहल्ला पेज या छिपा हुआ टेक्स्ट न लगाएँ।

## प्रथम पक्ष के संदर्भ
- https://developers.google.com/search/docs/fundamentals/creating-helpful-content
- https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap
- https://developers.google.com/search/docs/appearance/structured-data/product
- https://developers.openai.com/api/docs/bots/

## ऑल इंडिया विस्तार
- india.html को भारत के खरीद सवालों के लिए रखें। zones.html में अलग ऑडियो रूट, timetable.html में उदाहरण, installation.html में पुराने PA से संगतता और support.html में दिक्कत का हल रखें। about.html व्यवसाय की पहचान के लिए है। examples.html स्कूल की स्थिति पहचानने के लिए है। सभी 12 पेजों के मुख्य और संबंधित वाक्यांश Keywords_India.csv में हैं।
- मुख्य फोटो /assets/front.webp और /assets/back.webp हैं। प्रोफाइल /assets/vijay.png है। मॉनिटर के स्क्रीनशॉट डेमो संस्करण से हैं। पुराने स्क्रीनशॉट में तारीख या तापमान असली स्कूल की वर्तमान स्थिति नहीं बताते। वास्तविक ग्राहक का डेटा माँगने से पहले पहचान छिपाएँ।
- शीर्षक, छोटा उत्तर, image alt और संबंधित लिंक में केवल वही जानकारी रखें जो पाठक को चाहिए। meta keywords टैग, छिपा टेक्स्ट, खरीदी हुई लिंक, स्थानीय नकली पते और हर शहर की नकल से बचें। CSV प्रकाशन के लिए नहीं है।
- सही स्थान का वास्तविक Google Business Profile हो तो नाम, पता, फोन, फोटो, वेबसाइट और सेवा क्षेत्र का मिलान करें। मालिक की अनुमति बिना बदलाव न करें। वास्तविक स्कूलों से केवल अनुमति के साथ केस स्टडी लें। असली अनुभव का ब्यौरा लें, बनावटी रिव्यू नहीं।
- प्रोडक्शन के बाद Google Search Console में country India और page/query फ़िल्टर के साथ impressions, clicks, CTR और औसत स्थिति दर्ज करें। कम क्लिक और अच्छे impressions वाले पेज में पहले title और snippet देखें। नई साइट में डेटा आने दें। कम प्रासंगिक queries पर पूरी साइट बदलने से पहले एक पेज का परीक्षण करें।
- ChatGPT से आने वाले referral और जिन स्कूलों ने फोन पर माध्यम बताया हो उन्हें अलग गिनें। रोबोट को अनुमति देने से उल्लेख अनिवार्य नहीं हो जाता। फोन या WhatsApp के बटन दबने को पुष्ट बिक्री न कहें। मासिक शीट Performance.csv वैकल्पिक है। किसी व्यक्तिगत संपर्क का विवरण न भरें।
- आधिकारिक मार्गदर्शन https://developers.google.com/search/docs/essentials/spam-policies और https://developers.google.com/search/docs/fundamentals/seo-starter-guide
