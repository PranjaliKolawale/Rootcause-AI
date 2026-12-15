new Chart(document.getElementById('chart'), {
  type: 'doughnut',
  data: { labels: Object.keys(window.DIST), datasets: [{ data: Object.values(window.DIST), borderWidth: 0,
    backgroundColor: ['#4ee6a0', '#ffc857', '#ff7a70', '#ff4d8d', '#b56cff'] }] },
  options: { cutout: '68%', plugins: { legend: { position: 'bottom', labels: { color: '#f2f7f4' } } } }
});
