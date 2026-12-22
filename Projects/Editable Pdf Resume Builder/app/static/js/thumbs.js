/* Scale the 794px-wide template thumbnails to their card width. */
(function () {
  function fit() {
    document.querySelectorAll('.thumb-wrap').forEach(function (wrap) {
      var frame = wrap.querySelector('.thumb-frame');
      var scale = wrap.clientWidth / 794;
      frame.style.width = '794px';
      frame.style.height = (wrap.clientHeight / scale) + 'px';
      frame.style.transform = 'scale(' + scale + ')';
    });
  }
  window.addEventListener('resize', fit);
  window.addEventListener('load', fit);
  fit();
})();
