export const SHELL = {
  en: {
    skip: "Skip to main content",
    disclaimer: "Independent student project. Not a government service.",
    textSize: "Text size",
    smaller: "Smaller text",
    normal: "Normal text",
    larger: "Larger text",
    contrast: "High contrast",
    home: "Check documents",
    how: "How it works",
    help: "Official help",
    menu: "Menu",
    close: "Close menu",
    settings: "Settings",
    language: "Language",
    theme: "Theme",
    light: "Light",
    dark: "Dark",
    on: "On",
    off: "Off",
    faq: "FAQ",
    privacy: "Privacy",
    helpTitle: "Official help",
    uidai: "UIDAI helpline 1947 (Aadhaar)",
    nsp: "National Scholarship Portal",
    source: "Source code",
    updated: "Last updated",
    madeFor: "Built for the Campus to Cloud Hackathon, Techfest IIT Bombay.",
    top: "Back to top",
    back: "Back to the check",
    notFoundTitle: "Page not found",
    notFoundBody: "This page doesn't exist. Go back and check your documents.",
    titles: {
      home: "Ek Naam: check your scholarship documents",
      faq: "FAQ | Ek Naam",
      how: "How it works | Ek Naam",
      help: "Official help | Ek Naam",
      privacy: "Privacy | Ek Naam",
      notFound: "Page not found | Ek Naam",
    },
  },
  hi: {
    skip: "मुख्य सामग्री पर जाएँ",
    disclaimer: "यह एक स्वतंत्र छात्र प्रोजेक्ट है। यह सरकारी सेवा नहीं है।",
    textSize: "अक्षर का आकार",
    smaller: "छोटे अक्षर",
    normal: "सामान्य अक्षर",
    larger: "बड़े अक्षर",
    contrast: "हाई कंट्रास्ट",
    home: "दस्तावेज़ जाँचें",
    how: "यह कैसे काम करता है",
    help: "आधिकारिक मदद",
    menu: "मेन्यू",
    close: "मेन्यू बंद करें",
    settings: "सेटिंग्स",
    language: "भाषा",
    theme: "थीम",
    light: "लाइट",
    dark: "डार्क",
    on: "चालू",
    off: "बंद",
    faq: "सवाल-जवाब",
    privacy: "गोपनीयता",
    helpTitle: "आधिकारिक मदद",
    uidai: "UIDAI हेल्पलाइन 1947 (आधार)",
    nsp: "राष्ट्रीय छात्रवृत्ति पोर्टल",
    source: "सोर्स कोड",
    updated: "अंतिम अपडेट",
    madeFor: "Techfest IIT Bombay के Campus to Cloud Hackathon के लिए बनाया गया।",
    top: "ऊपर जाएँ",
    back: "जाँच पर वापस जाएँ",
    notFoundTitle: "पेज नहीं मिला",
    notFoundBody: "यह पेज मौजूद नहीं है। वापस जाकर अपने दस्तावेज़ जाँचें।",
    titles: {
      home: "एक नाम: छात्रवृत्ति दस्तावेज़ों की जाँच",
      faq: "सवाल-जवाब | एक नाम",
      how: "यह कैसे काम करता है | एक नाम",
      help: "आधिकारिक मदद | एक नाम",
      privacy: "गोपनीयता | एक नाम",
      notFound: "पेज नहीं मिला | एक नाम",
    },
  },
};

export const FAQ = {
  en: {
    title: "Frequently asked questions",
    items: [
      {
        q: "What does Ek Naam check?",
        a: "It reads the name and date of birth on your Aadhaar, Class 12 marksheet and bank passbook, and tells you where they don't match. Scholarship portals reject applications when these details differ, so you can fix them before you apply.",
      },
      {
        q: "Are my document photos saved?",
        a: "No. Photos are read in memory and discarded as soon as the check finishes. We keep only the verdict (for example \"likely to fail\") with no names, dates or photos. It expires after one hour, and AWS deletes expired records automatically, usually within a few days. Your photos stay only on your phone until you tap Start over or close the page.",
      },
      {
        q: "What is the difference between the portal view and the person view?",
        a: "The portal view is strict, like the scholarship portal: any difference in spelling may fail. The person view asks whether the documents still belong to the same person, for example \"Pooja\" and \"Puja\". A same-person result can still fail on the portal, so you may still need a correction.",
      },
      {
        q: "Can the result be wrong?",
        a: "Yes. Reading text from a photo can make mistakes, especially with glare, tilt or watermarks. Always compare with your original documents before you go for a correction. This is a helper, not an official verification.",
      },
      {
        q: "Which document should I correct?",
        a: "The fix plan names the document to correct. When the direction comes from the scheme's official FAQ, it is marked \"Official guidance\". Otherwise it is marked as a suggestion.",
      },
      {
        q: "How do I take a good photo?",
        a: "Place the document flat in good light, keep the whole document in the frame, avoid shadows and glare, and hold the phone straight above it. Use a masked Aadhaar that shows only the last 4 digits.",
      },
      {
        q: "Is this a government service?",
        a: "No. Ek Naam is an independent student project. For official help, contact UIDAI on 1947 for Aadhaar, or the National Scholarship Portal for your application.",
      },
    ],
  },
  hi: {
    title: "अक्सर पूछे जाने वाले सवाल",
    items: [
      {
        q: "एक नाम क्या जाँचता है?",
        a: "यह आपके आधार, कक्षा 12 की मार्कशीट और बैंक पासबुक पर लिखा नाम और जन्मतिथि पढ़ता है, और बताता है कि कहाँ मेल नहीं खाते। ये जानकारी अलग होने पर छात्रवृत्ति पोर्टल आवेदन रद्द कर सकते हैं, इसलिए आप आवेदन से पहले इन्हें ठीक करवा सकते हैं।",
      },
      {
        q: "क्या मेरे दस्तावेज़ों की फ़ोटो सेव होती है?",
        a: "नहीं। फ़ोटो केवल मेमोरी में पढ़ी जाती है और जाँच पूरी होते ही हटा दी जाती है। हम केवल नतीजा (जैसे \"फ़ेल होने की संभावना\") रखते हैं, बिना नाम, तारीख या फ़ोटो के। यह एक घंटे बाद समाप्त हो जाता है और AWS ऐसे रिकॉर्ड अपने-आप मिटा देता है, आमतौर पर कुछ दिनों के भीतर। आपकी फ़ोटो केवल आपके फ़ोन पर रहती हैं, जब तक आप फिर से शुरू करें न दबाएँ या पेज बंद न करें।",
      },
      {
        q: "पोर्टल व्यू और व्यक्ति व्यू में क्या फ़र्क है?",
        a: "पोर्टल व्यू सख्त है, छात्रवृत्ति पोर्टल की तरह: वर्तनी में कोई भी अंतर फ़ेल हो सकता है। व्यक्ति व्यू देखता है कि क्या दस्तावेज़ फिर भी एक ही व्यक्ति के हैं, जैसे \"Pooja\" और \"Puja\"। एक ही व्यक्ति होने पर भी पोर्टल पर फ़ेल हो सकता है, इसलिए सुधार की ज़रूरत पड़ सकती है।",
      },
      {
        q: "क्या नतीजा गलत हो सकता है?",
        a: "हाँ। फ़ोटो से अक्षर पढ़ने में गलती हो सकती है, खासकर चमक, तिरछी फ़ोटो या वॉटरमार्क होने पर। सुधार करवाने से पहले हमेशा अपने मूल दस्तावेज़ से मिलान करें। यह एक मददगार टूल है, आधिकारिक सत्यापन नहीं।",
      },
      {
        q: "मुझे कौन सा दस्तावेज़ ठीक करवाना चाहिए?",
        a: "सुधार योजना बताती है कि कौन सा दस्तावेज़ ठीक करवाना है। जब यह दिशा योजना के आधिकारिक FAQ से आती है, तो उस पर \"आधिकारिक मार्गदर्शन\" लिखा होता है। नहीं तो उसे सुझाव के रूप में दिखाया जाता है।",
      },
      {
        q: "अच्छी फ़ोटो कैसे लें?",
        a: "दस्तावेज़ को अच्छी रोशनी में समतल रखें, पूरा दस्तावेज़ फ़्रेम में रखें, छाया और चमक से बचें, और फ़ोन को सीधा ऊपर रखें। ऐसा मास्क्ड आधार इस्तेमाल करें जिसमें केवल आखिरी 4 अंक दिखें।",
      },
      {
        q: "क्या यह सरकारी सेवा है?",
        a: "नहीं। एक नाम एक स्वतंत्र छात्र प्रोजेक्ट है। आधिकारिक मदद के लिए आधार से जुड़े सवालों पर UIDAI को 1947 पर कॉल करें, या अपने आवेदन के लिए राष्ट्रीय छात्रवृत्ति पोर्टल से संपर्क करें।",
      },
    ],
  },
};

export const PRIVACY = {
  en: {
    title: "Privacy",
    intro: "Ek Naam is built so that your documents never stay with us.",
    sections: [
      {
        h: "What we read",
        p: "The photos you choose are sent over an encrypted connection to our checker on Amazon Web Services (Sydney region). It reads the name and date of birth in memory, compares them, and discards the photos when the check ends.",
      },
      {
        h: "What we keep",
        p: "Only a check ID, the scheme, your language, the verdicts (for example \"likely to fail\") and the reason codes. No names, dates of birth, photos or explanation text. This record expires after one hour, and AWS deletes expired records automatically, usually within a few days. The photos you chose stay only in your browser until you tap Start over or close the page.",
      },
      {
        h: "Logs",
        p: "Our server logs record only timings and verdict types, never document content. Logs are deleted after 7 days.",
      },
      {
        h: "Cookies and tracking",
        p: "We use no cookies, no analytics and no advertising trackers. Your text size and contrast choices are saved only in your own browser.",
      },
      {
        h: "Read aloud and fonts",
        p: "\"Read aloud\" uses your phone's built-in voice, so the text is not sent anywhere. Fonts load from Google Fonts, which can see your IP address, like any website that uses them.",
      },
    ],
  },
  hi: {
    title: "गोपनीयता",
    intro: "एक नाम इस तरह बनाया गया है कि आपके दस्तावेज़ हमारे पास कभी नहीं रहते।",
    sections: [
      {
        h: "हम क्या पढ़ते हैं",
        p: "आपकी चुनी हुई फ़ोटो सुरक्षित (एन्क्रिप्टेड) कनेक्शन से Amazon Web Services (सिडनी क्षेत्र) पर हमारे चेकर को भेजी जाती हैं। यह नाम और जन्मतिथि को मेमोरी में पढ़ता है, उनकी तुलना करता है, और जाँच खत्म होते ही फ़ोटो हटा देता है।",
      },
      {
        h: "हम क्या रखते हैं",
        p: "केवल एक जाँच ID, योजना, आपकी भाषा, नतीजे (जैसे \"फ़ेल होने की संभावना\") और कारण कोड। कोई नाम, जन्मतिथि, फ़ोटो या समझाने वाला टेक्स्ट नहीं। यह रिकॉर्ड एक घंटे बाद समाप्त हो जाता है, और AWS ऐसे रिकॉर्ड अपने-आप मिटा देता है, आमतौर पर कुछ दिनों के भीतर। आपकी चुनी हुई फ़ोटो केवल आपके ब्राउज़र में रहती हैं, जब तक आप फिर से शुरू करें न दबाएँ या पेज बंद न करें।",
      },
      {
        h: "लॉग",
        p: "हमारे सर्वर लॉग में केवल समय और नतीजे का प्रकार दर्ज होता है, दस्तावेज़ की कोई जानकारी नहीं। लॉग 7 दिन बाद मिट जाते हैं।",
      },
      {
        h: "कुकीज़ और ट्रैकिंग",
        p: "हम कोई कुकी, एनालिटिक्स या विज्ञापन ट्रैकर इस्तेमाल नहीं करते। अक्षर के आकार और कंट्रास्ट की आपकी पसंद केवल आपके अपने ब्राउज़र में सेव होती है।",
      },
      {
        h: "सुनें और फ़ॉन्ट",
        p: "\"सुनें\" आपके फ़ोन की अपनी आवाज़ इस्तेमाल करता है, इसलिए टेक्स्ट कहीं नहीं भेजा जाता। फ़ॉन्ट Google Fonts से लोड होते हैं, जो इन्हें इस्तेमाल करने वाली किसी भी वेबसाइट की तरह आपका IP पता देख सकता है।",
      },
    ],
  },
};

export const HOW = {
  en: {
    title: "How it works",
    steps: [
      {
        h: "Add your photos",
        p: "Take or choose photos of your Aadhaar and your Class 12 marksheet or bank passbook. Use a masked Aadhaar that shows only the last 4 digits.",
      },
      {
        h: "We read and compare",
        p: "Ek Naam reads the name and date of birth on each document and compares them with your Aadhaar, the way a scholarship portal does. It also checks whether a difference still looks like the same person.",
      },
      {
        h: "Fix before you apply",
        p: "You see which document will likely fail and one clear step to fix it, with its source. Tap Listen to hear it in Hindi or English.",
      },
    ],
    note: "It usually takes 15–30 seconds; phone photos can take longer. Your photos are never stored on our server.",
  },
  hi: {
    title: "यह कैसे काम करता है",
    steps: [
      {
        h: "अपनी फ़ोटो जोड़ें",
        p: "अपने आधार और कक्षा 12 की मार्कशीट या बैंक पासबुक की फ़ोटो लें या चुनें। ऐसा मास्क्ड आधार इस्तेमाल करें जिसमें केवल आखिरी 4 अंक दिखें।",
      },
      {
        h: "हम पढ़ते और मिलाते हैं",
        p: "एक नाम हर दस्तावेज़ पर नाम और जन्मतिथि पढ़ता है और उन्हें आपके आधार से मिलाता है, जैसे छात्रवृत्ति पोर्टल करता है। यह भी देखता है कि अंतर होने पर भी व्यक्ति एक ही लगता है या नहीं।",
      },
      {
        h: "आवेदन से पहले ठीक करें",
        p: "आप देखते हैं कि कौन सा दस्तावेज़ रिजेक्ट हो सकता है और उसे ठीक करने का एक साफ़ कदम, उसके स्रोत के साथ। इसे हिंदी या अंग्रेज़ी में सुनने के लिए सुनें दबाएँ।",
      },
    ],
    note: "आमतौर पर 15–30 सेकंड लगते हैं; फ़ोन से ली गई फ़ोटो में ज़्यादा समय लग सकता है। आपकी फ़ोटो हमारे सर्वर पर कभी सेव नहीं होती।",
  },
};

export const HELP = {
  en: {
    title: "Official help",
    intro: "Ek Naam is a student project. For corrections and application problems, contact the official services.",
    items: [
      { h: "Aadhaar corrections", p: "UIDAI helpline 1947, or visit an Aadhaar Seva Kendra.", href: "tel:1947", link: "Call 1947" },
      { h: "Scholarship applications", p: "National Scholarship Portal helpdesk.", href: "https://scholarships.gov.in", link: "Open scholarships.gov.in" },
      { h: "Bank passbook name", p: "Visit your bank branch with your Aadhaar to update the account-holder name." },
      { h: "Marksheet corrections", p: "Contact your school, which applies to the board on your behalf." },
    ],
  },
  hi: {
    title: "आधिकारिक मदद",
    intro: "एक नाम एक छात्र प्रोजेक्ट है। सुधार और आवेदन से जुड़ी समस्याओं के लिए आधिकारिक सेवाओं से संपर्क करें।",
    items: [
      { h: "आधार में सुधार", p: "UIDAI हेल्पलाइन 1947, या किसी आधार सेवा केंद्र पर जाएँ।", href: "tel:1947", link: "1947 पर कॉल करें" },
      { h: "छात्रवृत्ति आवेदन", p: "राष्ट्रीय छात्रवृत्ति पोर्टल हेल्पडेस्क।", href: "https://scholarships.gov.in", link: "scholarships.gov.in खोलें" },
      { h: "बैंक पासबुक पर नाम", p: "खाताधारक का नाम अपडेट करवाने के लिए अपने आधार के साथ बैंक शाखा जाएँ।" },
      { h: "मार्कशीट में सुधार", p: "अपने स्कूल से संपर्क करें, स्कूल आपकी ओर से बोर्ड को आवेदन भेजता है।" },
    ],
  },
};
