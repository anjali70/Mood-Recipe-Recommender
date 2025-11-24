// Theme toggle
document.getElementById('toggleTheme')?.addEventListener('click', ()=>{
  const html = document.documentElement;
  const newTheme = html.getAttribute('data-bs-theme')==='light' ? 'dark':'light';
  html.setAttribute('data-bs-theme', newTheme);
  localStorage.setItem('theme', newTheme);
});
(()=>{ const t=localStorage.getItem('theme'); if(t) document.documentElement.setAttribute('data-bs-theme', t); })();

// Voice input (Web Speech API)
const micBtn = document.getElementById('micBtn');
if (micBtn && 'webkitSpeechRecognition' in window) {
  const rec = new webkitSpeechRecognition();
  rec.lang = 'en-US'; rec.continuous = false; rec.interimResults = false;
  micBtn.onclick = ()=> rec.start();
  rec.onresult = (e)=> {
    const text = e.results[0][0].transcript;
    const area = document.getElementById('feeling'); area.value = (area.value ? area.value+' ' : '') + text;
  };
}

// Results page logic
const grid = document.getElementById('grid');
const spinner = document.getElementById('spinner');
const loadMore = document.getElementById('loadMore');
if (grid && loadMore) {
  let page = 1;
  let done = false;
  const mood = window.mood;

  async function fetchPage(reset=false) {
    if (done) return;
    spinner.classList.remove('d-none');
    const params = new URLSearchParams({
      mood,
      page,
      page_size: 9,
      cuisine: document.getElementById('fltCuisine').value,
      diet: document.getElementById('fltDiet').value,
      max_time: document.getElementById('fltTime').value
    });
    const { data } = await axios.get(`/api/recipes?${params.toString()}`);
    const items = data.recipes || [];
    if (reset) grid.innerHTML = '';
    if (items.length === 0) { done = true; loadMore.disabled = true; }
    items.forEach(renderCard);
    spinner.classList.add('d-none');
    page += 1;
  }

  function renderCard(r) {
    const col = document.createElement('div'); col.className = 'col-md-4';
    const url = `https://spoonacular.com/recipes/${r.title.replaceAll(' ','-')}-${r.id}`;
    const cuisine = (r.cuisines||[]).join(', ');
    const nut = r.nutrition_summary || {};
    col.innerHTML = `
      <div class="card mb-3">
        <img src="${r.image}" class="card-img-top" alt="${r.title}">
        <div class="card-body">
          <h5 class="card-title">${r.title}</h5>
          <div class="small text-muted mb-2">${cuisine || ''}</div>
          <div class="small mb-2">
            ${nut.Calories ? `<span class="badge bg-light text-dark me-1">Cal: ${nut.Calories}</span>`:''}
            ${nut.Protein ? `<span class="badge bg-light text-dark me-1">Protein: ${nut.Protein}</span>`:''}
          </div>
          <div class="d-flex gap-2">
            <a class="btn btn-success btn-sm" target="_blank" href="${url}">Open</a>
            <button class="btn btn-outline-secondary btn-sm" data-fav data-id="${r.id}"
              data-title="${encodeURIComponent(r.title)}" data-image="${encodeURIComponent(r.image)}"
              data-url="${encodeURIComponent(url)}" data-cuisine="${encodeURIComponent(cuisine)}">☆ Save</button>
            <button class="btn btn-outline-primary btn-sm" data-pdf data-id="${r.id}">PDF</button>
          </div>
          <div class="mt-2">
            <span class="me-2">Rate:</span>
            ${[1,2,3,4,5].map(n=>`<button class="btn btn-sm btn-outline-dark me-1" data-rate data-id="${r.id}" data-val="${n}" data-mood="${mood}" data-keyword="${r.query || ''}">${n}</button>`).join('')}
          </div>
        </div>
      </div>`;
    grid.appendChild(col);
  }

  // events
  loadMore.onclick = ()=> fetchPage();
  document.getElementById('applyFilters').onclick = ()=>{ page=1; done=false; fetchPage(true); };

  // delegate favorite / rating / pdf
  grid.addEventListener('click', async (e)=>{
    const t = e.target;
    if (t.hasAttribute('data-fav')) {
      const el = t;
      const fd = new FormData();
      fd.append('recipe_id', el.getAttribute('data-id'));
      fd.append('title', decodeURIComponent(el.getAttribute('data-title')));
      fd.append('image', decodeURIComponent(el.getAttribute('data-image')));
      fd.append('url', decodeURIComponent(el.getAttribute('data-url')));
      fd.append('cuisine', decodeURIComponent(el.getAttribute('data-cuisine')));
      const { data } = await axios.post('/favorite', fd);
      el.textContent = (data.status==='added' ? '★ Saved' : '☆ Save');
    }
    if (t.hasAttribute('data-rate')) {
      const fd = new FormData();
      fd.append('recipe_id', t.getAttribute('data-id'));
      fd.append('rating', t.getAttribute('data-val'));
      fd.append('mood', t.getAttribute('data-mood'));
      fd.append('keyword', t.getAttribute('data-keyword') || '');
      await axios.post('/rate', fd);
      t.classList.remove('btn-outline-dark'); t.classList.add('btn-dark');
    }
    if (t.hasAttribute('data-pdf')) {
      const id = t.getAttribute('data-id');
      window.open(`/pdf/${id}`,'_blank');
    }
  });

  // initial
  fetchPage();
}
