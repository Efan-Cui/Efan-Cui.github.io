// Empty URLs reserve non-clickable positions. Use public HTTPS URLs or a site path for the CV.
window.profileData = {
  links: { scholar: '', dblp: '', orcid: '', cv: '' },

  // Newest first. A localized value can be a string or { en: '...', zh: '...' }.
  // A section and its navigation link appear only when it has titled entries.
  // News, experience, projects and awards support title, date, description and url.
  news: [],
  patents: [
    // Only publish verified, public records. Use filed, published, examining or granted.
    // {
    //   title: { en: '', zh: '' }, inventors: [], applicant: '', type: { en: '', zh: '' },
    //   status: '', applicationNumber: '', publicationNumber: '', grantNumber: '',
    //   filed: '', published: '', granted: '', url: ''
    // }
  ],
  experience: [],
  projects: [],
  awards: []
};
