(() => {
  const $ = (id) => document.getElementById(id);

  // 1. Mobile Navigation Drawer
  const menuBtn = $("menu-toggle");
  const mainNav = $("main-nav");
  if (menuBtn && mainNav) {
    menuBtn.addEventListener("click", () => {
      const open = mainNav.classList.toggle("open");
      menuBtn.setAttribute("aria-expanded", String(open));
    });
  }

  // 2. Interactive Sample Schedule Tabs (Clearly illustrative)
  const schedules = [
    [
      ["07:55", "सुबह प्रार्थना की तैयारी संदेश"],
      ["08:20", "ज़ीरो पीरियड हाज़िरी का संदेश"],
      ["12:00", "जूनियर विंग की छुट्टी (Zone 1)"]
    ],
    [
      ["08:30", "पहला पीरियड आरंभ"],
      ["12:00", "गणित की कक्षा जारी (Zone 2 शांत)"],
      ["14:00", "सीनियर विंग की छुट्टी (Zone 2)"]
    ],
    [
      ["09:00", "PTM पहला ग्रुप • जूनियर"],
      ["10:00", "PTM दूसरा ग्रुप • प्राइमरी"],
      ["11:00", "PTM तीसरा ग्रुप • सीनियर"]
    ],
    [
      ["09:00", "परीक्षा पेपर प्रारंभ (Exam Mode)"],
      ["11:50", "दस मिनट शेष चेतावनी"],
      ["12:00", "उत्तर पुस्तिका जमा करें"]
    ]
  ];

  const tabBtns = document.querySelectorAll(".tabs button[data-tab]");
  const eventsBox = $("events");
  if (tabBtns.length && eventsBox) {
    tabBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        const idx = Number(btn.getAttribute("data-tab") || "0");
        tabBtns.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
        const rows = schedules[idx] || schedules[0];
        eventsBox.innerHTML = rows
          .map(([t, m]) => `<div class="event-card"><b>${t}</b><span>${m}</span></div>`)
          .join("");
      });
    });
  }

  // 3. Interactive Feature Category Tabs (index & product-service)
  const fTabs = document.querySelectorAll(".feature-tabs button[data-fcat]");
  const fPanels = document.querySelectorAll("[data-fpanel]");
  if (fTabs.length && fPanels.length) {
    fTabs.forEach((btn) => {
      btn.addEventListener("click", () => {
        const target = btn.getAttribute("data-fcat");
        fTabs.forEach((b) => b.setAttribute("aria-pressed", String(b === btn)));
        fPanels.forEach((panel) => {
          panel.hidden = panel.getAttribute("data-fpanel") !== target && target !== "all";
        });
      });
    });
  }

  // 4. Live Search Filter on Settings / Examples Guides
  const findInput = $("find");
  const countSpan = $("count");
  if (findInput) {
    const runFilter = () => {
      const q = findInput.value.toLowerCase().trim();
      let visible = 0;
      document.querySelectorAll(".article section").forEach((sec) => {
        const match = !q || sec.textContent.toLowerCase().includes(q);
        sec.hidden = !match;
        if (match) visible += 1;
      });
      if (countSpan) {
        countSpan.textContent = q
          ? visible
            ? `${visible} संबंधित भाग मिले`
            : "कोई मिलान नहीं मिला — दूसरा शब्द आज़माएँ"
          : "";
      }
    };
    findInput.addEventListener("input", runFilter);
    document.querySelectorAll(".side a").forEach((a) => {
      a.addEventListener("click", () => {
        findInput.value = "";
        runFilter();
      });
    });
  }

  // 5. WhatsApp Enquiry Draft Builder (Never auto-sends or stores user data)
  const reqForm = $("request");
  if (reqForm) {
    const draftBox = $("result");
    const draftPre = $("draft");
    const sendLink = $("send");

    const val = (id) => {
      const el = $(id);
      return el ? el.value.trim() : "";
    };

    reqForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const school = val("school_name");
      const contact = val("contact_person");
      const city = val("city");
      const district = val("district");
      const state = val("state");
      const pin = val("postal");
      const wings = val("wing");
      const amp = val("has_amp");
      const spk = val("has_speakers");
      const qty = val("qty");
      const need = val("need");
      const callTime = val("call_time");

      const lines = [
        "नमस्कार विजय इलेक्ट्रॉनिक्स उन्नाव, मुझे Automatic School Voice Bell System की जानकारी चाहिए।",
        school ? `स्कूल / संस्थान: ${school}` : "",
        contact ? `संपर्क व्यक्ति: ${contact}` : "",
        `स्थान: ${[city, district, state].filter(Boolean).join(", ")}${pin ? " (PIN: " + pin + ")" : ""}`,
        `विंग की संख्या: ${wings}`,
        `मौजूदा एम्पलीफायर: ${amp} | मौजूदा स्पीकर: ${spk}`,
        qty ? `आवश्यक संख्या: ${qty}` : "",
        `आवश्यक सेवा: ${need}`,
        callTime ? `बात करने का उपयुक्त समय: ${callTime}` : "",
        "कृपया उपलब्धता, कोटेशन व आगे की प्रक्रिया बताएं।"
      ].filter(Boolean);

      const message = lines.join("\n");
      if (draftPre) draftPre.textContent = message;
      if (sendLink) {
        const waNum = reqForm.getAttribute("data-wa") || "918090090051";
        sendLink.href = `https://wa.me/${waNum}?text=${encodeURIComponent(message)}`;
      }
      if (draftBox) {
        draftBox.hidden = false;
        draftBox.scrollIntoView({ behavior: "smooth", block: "nearest" });
      }
      if (sendLink) sendLink.focus();
    });

    reqForm.addEventListener("input", () => {
      if (draftBox) draftBox.hidden = true;
    });
  }

  // 6. Accessible Image Lightbox (Preserves exact aspect ratio with object-fit:contain)
  const lightbox = $("lightbox");
  const lbImg = $("lightbox-img");
  const lbCap = $("lightbox-caption");
  const lbClose = $("lightbox-close");
  let lastTrigger = null;

  if (lightbox && lbImg && lbCap && lbClose) {
    const closeLightbox = () => {
      lightbox.hidden = true;
      lbImg.removeAttribute("src");
      if (lastTrigger) lastTrigger.focus();
    };

    document.querySelectorAll("a[data-lightbox]").forEach((anchor) => {
      anchor.addEventListener("click", (e) => {
        e.preventDefault();
        lastTrigger = anchor;
        lbImg.src = anchor.getAttribute("href") || "";
        lbImg.alt = anchor.getAttribute("data-alt") || "";
        lbCap.textContent = anchor.getAttribute("data-caption") || "";
        lightbox.hidden = false;
        lbClose.focus();
      });
    });

    lbClose.addEventListener("click", closeLightbox);
    lightbox.addEventListener("click", (e) => {
      if (e.target === lightbox) closeLightbox();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && !lightbox.hidden) closeLightbox();
    });
  }

  // 7. Floating Actions & Back-to-top visibility on scroll
  const topBtn = $("back-to-top");
  const floatBox = document.querySelector(".floating-actions");
  if (floatBox) {
    const syncFloat = () => {
      floatBox.classList.toggle("is-visible", window.scrollY > 240);
    };
    window.addEventListener("scroll", syncFloat, { passive: true });
    syncFloat();
  }
  if (topBtn) {
    topBtn.addEventListener("click", () => {
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  }
})();
