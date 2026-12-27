(() => {
  const root = document.documentElement;
  const data = window.profileData || {};
  const nav = document.querySelector('.site-nav');
  const menu = nav.querySelector('.menu-button');
  const theme = document.querySelector('#theme-switch');
  const links = [...nav.querySelectorAll('.nav-links a')];
  const sections = links.map(link => document.querySelector(link.hash));
  let chinese = false;

  const email = document.querySelector('#email-copy');
  const address = email.getAttribute('href').slice('mailto:'.length);
  const toast = document.querySelector('#copy-toast');
  const fallback = document.querySelector('#email-dialog');
  const field = fallback.querySelector('input');
  field.value = address;
  fallback.querySelector('a').href = email.href;
  let toastTimer;
  let copying = false;

  email.addEventListener('click', async event => {
    // Preserve mailto for modified clicks and browsers without dialog support.
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || !fallback.showModal) return;
    event.preventDefault();
    if (copying) return;
    copying = true;
    clearTimeout(toastTimer);
    toast.textContent = '';
    try {
      if (!navigator.clipboard?.writeText) throw new Error('Clipboard unavailable');
      await navigator.clipboard.writeText(address);
      toast.textContent = chinese ? '邮箱地址已复制' : 'Email address copied';
      toastTimer = setTimeout(() => { toast.textContent = ''; }, 2200);
    } catch {
      fallback.showModal();
      field.select();
    } finally {
      copying = false;
    }
  });
  field.addEventListener('click', () => field.select());

  for (const toggle of document.querySelectorAll('.bib-toggle')) {
    const panel = document.getElementById(toggle.getAttribute('aria-controls'));
    const code = panel.querySelector('code');
    const status = panel.querySelector('[role="status"]');
    toggle.hidden = false;
    function setOpen(open) {
      const selection = window.getSelection();
      if (!open && code.contains(selection.anchorNode)) selection.removeAllRanges();
      panel.hidden = !open;
      toggle.setAttribute('aria-expanded', String(open));
      status.textContent = '';
    }
    toggle.addEventListener('click', () => setOpen(panel.hidden));
    panel.addEventListener('keydown', event => {
      if (event.key === 'Escape') {
        setOpen(false);
        toggle.focus();
      }
    });
    panel.querySelector('.bib-copy').addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(code.textContent);
        status.textContent = chinese ? '已复制引用' : 'BibTeX copied.';
      } catch {
        const range = document.createRange();
        range.selectNodeContents(code);
        const selection = window.getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        status.textContent = chinese ? '已选中文本，请手动复制。' : 'BibTeX selected. Use your device’s Copy command.';
      }
    });
  }

  function save(key, value) {
    try { localStorage.setItem(key, value); } catch {}
  }

  function localized(value) {
    if (typeof value === 'string') return value.trim();
    return (chinese ? value?.zh || value?.en : value?.en || value?.zh)?.trim() || '';
  }

  function publicURL(value) {
    if (!value?.trim()) return '';
    try {
      const url = new URL(value, location.href);
      return ['https:', 'http:'].includes(url.protocol) ? url.href : '';
    } catch { return ''; }
  }

  function renderProfiles() {
    for (const link of document.querySelectorAll('[data-profile]')) {
      const url = publicURL(data.links?.[link.dataset.profile]);
      if (url) {
        link.href = url;
        link.target = '_blank';
        link.rel = 'noopener noreferrer';
        link.removeAttribute('aria-disabled');
      } else {
        link.setAttribute('role', 'link');
        link.title = chinese ? '暂无链接' : 'Link unavailable';
      }
    }
  }

  function append(parent, tag, text, className = '') {
    const element = document.createElement(tag);
    element.textContent = text;
    if (className) element.className = className;
    parent.append(element);
    return element;
  }

  function renderTitle(parent, item) {
    const heading = append(parent, 'h3', '');
    const url = publicURL(item.url);
    if (url) append(heading, 'a', localized(item.title)).href = url;
    else heading.textContent = localized(item.title);
  }

  function renderNews(parent, items) {
    const formatter = new Intl.DateTimeFormat(chinese ? 'zh-CN' : 'en-US', {
      month: 'short', year: 'numeric', timeZone: 'UTC'
    });
    let list, previous;
    for (const item of items) {
      const month = localized(item.date);
      if (!list || month !== previous) {
        const group = append(parent, 'div', '', 'news-month');
        const date = append(group, 'time', month, 'timeline-period');
        if (/^\d{4}-(0[1-9]|1[0-2])$/.test(month)) {
          date.dateTime = month;
          date.textContent = formatter.format(new Date(month + '-01T00:00:00Z'));
        }
        list = append(group, 'ul', '', 'news-list expanded');
        previous = month;
      }
      const row = append(list, 'li', '', 'news-item');
      append(row, 'span', '', 'news-dot').setAttribute('aria-hidden', 'true');
      const text = append(row, 'span', '', 'news-text');
      const title = localized(item.title);
      const phrase = localized(item.linkText) || title;
      const start = title.indexOf(phrase);
      const url = publicURL(item.url);
      if (url && start >= 0) {
        text.append(title.slice(0, start));
        append(text, 'a', phrase).href = url;
        text.append(title.slice(start + phrase.length));
      } else {
        text.textContent = title;
      }
    }
  }

  function renderPatent(parent, patent) {
    const article = append(parent, 'article', '', 'patent-entry');
    const detailsURL = publicURL(patent.url).replace(
      /^(https:\/\/patents\.google\.com\/patent\/[^/]+\/)(?:zh|en)\/?$/,
      '$1' + (chinese ? 'zh' : 'en')
    );
    renderTitle(article, { ...patent, url: detailsURL });
    if (patent.inventors?.length) {
      const names = append(article, 'p', '', 'inventors');
      for (const inventor of patent.inventors) {
        const name = localized(inventor);
        if (!name) continue;
        if (names.childNodes.length) names.append(chinese ? '、' : ', ');
        append(names, inventor.self ? 'strong' : 'span', name);
      }
    }
    const statuses = {
      filed: ['Filed', '已申请'], published: ['Published', '已公开'],
      examining: ['Under examination', '实质审查中'], granted: ['Granted', '已授权']
    };
    const status = statuses[patent.status];
    const info = [patent.type, patent.applicant].map(localized).filter(Boolean).join(' · ');
    if (info || status) {
      const line = append(article, 'p', info);
      if (info && status) line.append(' · ');
      if (status) append(line, 'span', status[chinese ? 1 : 0], 'patent-status ' + patent.status);
    }
    const events = [
      ['applicationNumber', 'filed', 'Filed', '申请'],
      ['publicationNumber', 'published', 'Published', '公开'],
      ['grantNumber', 'granted', 'Granted', '授权公告']
    ];
    const details = append(article, 'div', '', 'patent-events');
    let linkParent = details;
    for (const [number, date, en, zh] of events) {
      if (!patent[number] && !patent[date]) continue;
      const event = append(details, 'span', chinese ? zh : en);
      if (patent[number]) event.append(' ' + patent[number]);
      linkParent = event;
      if (patent[date]) {
        event.append(' ');
        linkParent = append(event, 'span', '(' + patent[date] + ')', 'event-date');
      }
    }
    const fullTextURL = detailsURL || publicURL(patent.pdf);
    if (!fullTextURL) return;
    const link = document.getElementById('patent-resources').content.querySelector('a').cloneNode(true);
    const label = chinese ? '原文' : 'Full Text';
    link.href = fullTextURL;
    link.append(label);
    link.setAttribute('aria-label', label + ' · ' + localized(patent.title));
    linkParent.append(link);
  }

  function renderSections() {
    for (const section of sections) {
      if (!section.hasAttribute('data-optional')) continue;
      const entries = section.querySelector('.entries');
      const items = (data[section.id] || []).filter(item => localized(item.title));
      section.hidden = !items.length;
      nav.querySelector('a[href="#' + section.id + '"]').hidden = section.hidden;
      entries.replaceChildren();
      if (section.id === 'news') {
        renderNews(entries, items);
        continue;
      }
      for (const item of items) {
        if (section.id === 'patents') {
          renderPatent(entries, item);
        } else {
          const row = append(entries, 'article', '', 'timeline-item');
          if (localized(item.date)) append(row, 'div', localized(item.date), 'timeline-period');
          const body = append(row, 'div', '');
          renderTitle(body, item);
          if (localized(item.description)) append(body, 'p', localized(item.description));
        }
      }
    }
  }

  // Retain the English HTML as the source and as a fallback without JavaScript.
  const translations = [];
  for (const [key, attribute] of [['data-zh', null], ['data-zh-label', 'aria-label'],
    ['data-zh-title', 'title'], ['data-zh-alt', 'alt']]) {
    for (const node of document.querySelectorAll('[' + key + ']')) {
      const english = attribute ? node.getAttribute(attribute) : node.textContent;
      translations.push(() => {
        const value = chinese ? node.getAttribute(key) : english;
        if (attribute) node.setAttribute(attribute, value);
        else node.textContent = value;
      });
    }
  }

  const footer = document.querySelector('.mountain-footer');
  function applyLanguage(zh, keepPosition) {
    const anchor = keepPosition && [...sections, footer].filter(s =>
      !s.hidden && s.getBoundingClientRect().top <= 80).pop();
    const before = anchor && anchor.getBoundingClientRect().top;
    chinese = zh;
    document.querySelectorAll('.bib-panel [role="status"]').forEach(node => { node.textContent = ''; });
    root.lang = zh ? 'zh-CN' : 'en';
    for (const button of nav.querySelectorAll('.lang-switch button')) {
      button.setAttribute('aria-pressed', String(button.lang === root.lang));
    }
    document.title = zh ? '崔艺凡 | 个人主页' : 'Yifan Cui | Personal Homepage';
    for (const translate of translations) translate();
    email.title = (chinese ? '点击复制 ' : 'Copy ') + address;
    email.setAttribute('aria-label', (chinese ? '复制邮箱地址 ' : 'Copy email address ') + address);
    toast.textContent = '';
    renderProfiles();
    renderSections();
    if (anchor && anchor !== sections[0]) {
      window.scrollBy({ top: anchor.getBoundingClientRect().top - before, behavior: 'instant' });
    }
    updateNavigation();
  }

  function setMenu(open) {
    menu.setAttribute('aria-expanded', String(open));
  }
  menu.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') !== 'true'));
  document.addEventListener('click', event => {
    if (!menu.contains(event.target)) setMenu(false);
  });
  nav.addEventListener('focusout', event => {
    if (!nav.contains(event.relatedTarget)) setMenu(false);
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
      setMenu(false);
      menu.focus();
    }
  });
  window.matchMedia('(max-width: 960px)').addEventListener('change', () => setMenu(false));

  const backToTop = document.querySelector('#backToTop');
  let current = -1;
  function updateNavigation() {
    let active = 0;
    const atEnd = window.scrollY + window.innerHeight >= root.scrollHeight - 1;
    sections.forEach((section, index) => {
      if (!section.hidden && (section.getBoundingClientRect().top <= 80 || (atEnd && window.scrollY > 0))) active = index;
    });
    backToTop.classList.toggle('visible', window.scrollY > 360);
    if (current === active) return;
    current = active;
    links.forEach((link, index) => {
      link.classList.toggle('active', index === active);
      if (index === active) link.setAttribute('aria-current', 'location');
      else link.removeAttribute('aria-current');
    });
  }

  theme.setAttribute('aria-pressed', String(root.dataset.theme === 'dark'));
  theme.addEventListener('click', () => {
    const dark = root.dataset.theme !== 'dark';
    root.dataset.theme = dark ? 'dark' : 'light';
    theme.setAttribute('aria-pressed', String(dark));
    save('yc-theme', root.dataset.theme);
  });
  nav.querySelector('.lang-switch').addEventListener('click', event => {
    const button = event.target.closest('button');
    if (!button || button.lang === root.lang) return;
    applyLanguage(button.lang === 'zh-CN', true);
    save('yc-lang', root.lang);
  });
  menu.hidden = false;
  nav.querySelector('.nav-tools').hidden = false;
  let initialChinese = false;
  try { initialChinese = localStorage.getItem('yc-lang') === 'zh-CN'; } catch {}
  applyLanguage(initialChinese, false);
  window.addEventListener('scroll', updateNavigation, { passive: true });
  window.addEventListener('resize', updateNavigation);
  window.addEventListener('load', updateNavigation);
})();
