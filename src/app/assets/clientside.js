window.dash_clientside = Object.assign({}, window.dash_clientside, {
  charts: {
    downloadPNG: function(nClicks, chartType){
      if(!nClicks){ return window.dash_clientside.no_update; }
  const g = document.getElementById('main-chart');
  if(!g){ return window.dash_clientside.no_update; }
  const plot = g.querySelector('.js-plotly-plot') || g;
  if(!plot || !plot._fullLayout){ return window.dash_clientside.no_update; }
      const base = (chartType || 'chart').toString().toLowerCase().replace(/[^a-z0-9-_]+/g, '-');
      const filename = base || 'chart';
      try { Plotly.downloadImage(plot, {format: 'png', filename}); } catch(e) {}
  return false; // keep button enabled (dummy output)
    }
  }
});
