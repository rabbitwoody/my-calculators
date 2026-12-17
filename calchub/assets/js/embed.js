/* CalcSpace widgets: auto-resize embedded calculators (https://calc-space.online/uk/widgets/) */
(function () {
  if (window.__calcspaceEmbed) return;
  window.__calcspaceEmbed = 1;
  window.addEventListener('message', function (e) {
    if (!/^https:\/\/(www\.)?calc-space\.online$/.test(e.origin) || !e.data || !e.data.calcspace) return;
    var f = document.getElementsByTagName('iframe');
    for (var i = 0; i < f.length; i++) {
      if (f[i].contentWindow === e.source) f[i].style.height = (e.data.h + 8) + 'px';
    }
  });
})();
