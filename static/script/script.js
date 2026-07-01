// Lightbox for certificate thumbnails
document.addEventListener('DOMContentLoaded', function(){
  const thumbs = document.querySelectorAll('.cert-thumb');
  const lightbox = document.createElement('div');
  lightbox.id = 'lightbox';
  lightbox.className = 'lightbox';
  lightbox.innerHTML = `
    <div class="lightbox-content">
      <button class="lightbox-close" aria-label="Close">×</button>
      <img class="lightbox-img" src="" alt="">
      <div class="lightbox-caption"></div>
    </div>
  `;
  document.body.appendChild(lightbox);

  const lbImg = lightbox.querySelector('.lightbox-img');
  const lbCaption = lightbox.querySelector('.lightbox-caption');
  const lbClose = lightbox.querySelector('.lightbox-close');

  thumbs.forEach(t => {
    t.style.cursor = 'zoom-in';
    t.addEventListener('click', () => {
      lbImg.src = t.src;
      lbImg.alt = t.alt || '';
      lbCaption.textContent = t.dataset.caption || '';
      lightbox.classList.add('open');
      lightbox.setAttribute('aria-hidden','false');
    });
  });

  function closeLb(){
    lightbox.classList.remove('open');
    lightbox.setAttribute('aria-hidden','true');
    lbImg.src = '';
  }

  lbClose.addEventListener('click', closeLb);
  lightbox.addEventListener('click', (e)=>{ if(e.target === lightbox) closeLb(); });
  document.addEventListener('keydown', (e)=>{ if(e.key === 'Escape') closeLb(); });

  // Mobile nav toggle
  const navToggle = document.getElementById('nav-toggle');
  const mainNav = document.getElementById('main-nav');
  if(navToggle && mainNav){
    navToggle.addEventListener('click', ()=>{
      mainNav.classList.toggle('open');
    });
  }

  const contactForm = document.getElementById('contact-form');
  const formStatus = document.getElementById('form-status');

  if(contactForm){
    contactForm.addEventListener('submit', async (event) => {
      event.preventDefault();
      const formData = new FormData(contactForm);
      const data = {
        name: formData.get('name')?.trim(),
        email: formData.get('email')?.trim(),
        phone: formData.get('phone')?.trim(),
        telegram: formData.get('telegram')?.trim(),
        message: formData.get('message')?.trim(),
      };

      if(!data.telegram || !data.telegram.startsWith('@')){
        formStatus.textContent = 'Введите Telegram-логин, начиная с @';
        formStatus.className = 'form-status error';
        return;
      }

      formStatus.textContent = 'Отправка...';
      formStatus.className = 'form-status';

      try {
        const response = await fetch('/send-message', {
          method: 'POST',
          headers: {'Content-Type': 'application/json'},
          body: JSON.stringify(data),
        });
        const result = await response.json();

        if(response.ok){
          formStatus.textContent = 'Сообщение отправлено в Telegram.';
          formStatus.className = 'form-status success';
          contactForm.reset();
        } else {
          formStatus.textContent = result.error || 'Ошибка отправки. Попробуйте ещё раз.';
          formStatus.className = 'form-status error';
        }
      } catch (error) {
        formStatus.textContent = 'Ошибка связи с сервером. Проверьте backend.';
        formStatus.className = 'form-status error';
      }
    });
  }
});