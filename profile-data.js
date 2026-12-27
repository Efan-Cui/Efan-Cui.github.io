// Empty URLs reserve non-clickable positions. Use public HTTPS URLs or a site path for the CV.
window.profileData = {
  links: { scholar: '', dblp: '', orcid: '', cv: '' },

  // Newest first. A localized value can be a string or { en: '...', zh: '...' }.
  // A section and its navigation link appear only when it has titled entries.
  // Group news by month. linkText selects the linked phrase within the title.
  news: [
    {
      date: '2026-12',
      title: {
        en: 'TangentQuant was accepted for an oral presentation at AAAI 2027.',
        zh: '我们的论文 TangentQuant 被 AAAI 2027 录用，并入选口头报告（Oral）。'
      },
      linkText: 'TangentQuant',
      url: '#publications'
    }
  ],
  patents: [
    // Only publish verified, public records. Use filed, published, examining or granted.
    // {
    //   title: { en: '', zh: '' }, inventors: [], applicant: '', type: { en: '', zh: '' },
    //   status: '', applicationNumber: '', publicationNumber: '', grantNumber: '',
    //   filed: '', published: '', granted: '', url: ''
    // }
  ],
  // Experience, projects and awards support title, date, description and url.
  experience: [],
  projects: [],
  awards: []
};
