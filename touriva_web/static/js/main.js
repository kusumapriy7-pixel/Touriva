// Touriva — main JS

// Highlight active nav link based on current path
document.querySelectorAll('.nav-link').forEach(link => {
  if (link.href === window.location.href) {
    link.classList.add('active');
  }
});

// Smooth-scroll destination cards into view on mobile
document.querySelectorAll('.dest-card').forEach(card => {
  card.addEventListener('mouseenter', () => {
    card.style.willChange = 'transform';
  });
  card.addEventListener('mouseleave', () => {
    card.style.willChange = 'auto';
  });
});
