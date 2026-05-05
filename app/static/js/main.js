const root = document.documentElement;
const themeToggle = document.getElementById('themeToggle');
const savedTheme = localStorage.getItem('theme') || 'light';
root.setAttribute('data-theme', savedTheme);

themeToggle?.addEventListener('click', () => {
  const current = root.getAttribute('data-theme') || 'light';
  const next = current === 'light' ? 'dark' : 'light';
  root.setAttribute('data-theme', next);
  localStorage.setItem('theme', next);
});

const navToggle = document.getElementById('navToggle');
const sideNav = document.getElementById('sideNav');
navToggle?.addEventListener('click', () => sideNav?.classList.toggle('open'));

const symptomSearch = document.getElementById('symptomSearch');
const symptomBox = document.getElementById('symptomBox');
symptomSearch?.addEventListener('input', () => {
  const q = symptomSearch.value.toLowerCase();
  symptomBox.querySelectorAll('.symptom-pill').forEach((pill) => {
    const text = pill.innerText.toLowerCase();
    pill.style.display = text.includes(q) ? 'inline-flex' : 'none';
  });
});

const predictForm = document.getElementById('predictForm');
predictForm?.addEventListener('submit', () => {
  const spinner = document.getElementById('loadingSpinner');
  spinner?.classList.remove('d-none');
});
