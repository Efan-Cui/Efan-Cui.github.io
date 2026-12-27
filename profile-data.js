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
    {
      title: {
        en: 'Method, Apparatus, Device and Medium for Video Model Quantization',
        zh: '视频模型的量化方法、装置、设备和介质'
      },
      inventors: [
        { en: 'Bo-Wen Zhang', zh: '张博文' }, { en: 'Zhenhua Yang', zh: '杨振华' },
        { en: 'Yifan Cui', zh: '崔艺凡', self: true }, { en: 'Ruichao Yang', zh: '杨瑞超' },
        { en: 'Xin Zhao', zh: '赵鑫' }, { en: 'Xu-Cheng Yin', zh: '殷绪成' }
      ],
      applicant: { en: 'University of Science and Technology Beijing', zh: '北京科技大学' },
      type: { en: 'Chinese invention patent', zh: '中国发明专利' },
      status: 'granted',
      applicationNumber: '202611020793.2', filed: '2026-07-09',
      publicationNumber: 'CN122528968A', published: '2026-08-07',
      grantNumber: 'CN122528968B', granted: '2026-11-03',
      url: 'https://patents.google.com/patent/CN122528968B/zh',
      pdf: 'https://patentimages.storage.googleapis.com/83/8e/58/f657c53ea1a95c/CN122528968B.pdf'
    },
    {
      title: {
        en: 'Method, Apparatus, Device and Medium for UAV Control Using Video-Based Micro-Motion Sensing',
        zh: '视频微运动感知的无人机控制方法、装置、设备和介质'
      },
      inventors: [
        { en: 'Bo-Wen Zhang', zh: '张博文' }, { en: 'Zhenhua Yang', zh: '杨振华' },
        { en: 'Yifan Cui', zh: '崔艺凡', self: true }, { en: 'Xin Zhao', zh: '赵鑫' },
        { en: 'Xu-Cheng Yin', zh: '殷绪成' }
      ],
      applicant: { en: 'University of Science and Technology Beijing', zh: '北京科技大学' },
      type: { en: 'Chinese invention patent application', zh: '中国发明专利申请' },
      status: 'published',
      applicationNumber: '202611201227.1', filed: '2026-08-10',
      publicationNumber: 'CN122710772A', published: '2026-09-08',
      url: 'https://patents.google.com/patent/CN122710772A/zh',
      pdf: 'https://patentimages.storage.googleapis.com/e7/1c/b4/1c2a51bc5a4455/CN122710772A.pdf'
    }
  ],
  // Experience, projects and awards support title, date, description and url.
  experience: [],
  projects: [],
  awards: []
};
