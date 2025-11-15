const newsSwiper = new Swiper('.news-swiper', {
    slidesPerView: 1,
    spaceBetween: 0,
    loop: true,
    autoplay: {
        delay: 5000,
        disableOnInteraction: false,
    },
    pagination: {
        el: '.swiper-pagination',
        clickable: true,
    },
    navigation: {
        nextEl: '.swiper-button-next',
        prevEl: '.swiper-button-prev',
    },
  });
  
  // Pause autoplay on hover
  const newsSwiperEl = document.querySelector('.news-swiper');
  newsSwiperEl.addEventListener('mouseenter', () => {
    newsSwiper.autoplay.stop();
  });
  newsSwiperEl.addEventListener('mouseleave', () => {
    newsSwiper.autoplay.start();
  });
  
  const brands_swiper=new Swiper('.brands-swiper', {
    slidesPerView: 5,
    spaceBetween: 5,
    loop: true,
    autoplay: {
      delay: 5000,
      disableOnInteraction: false,
  },
    pagination: {
        el: '.swiper-pagination',
        clickable: true,
    },
    navigation: {
        nextEl: '.swiper-button-next',
        prevEl: '.swiper-button-prev',
    },
    breakpoints: {
      320: {
          slidesPerView: 1,
      },
      600: {
          slidesPerView: 2,
      },
      // when window width is >= 768px
      800: {
          slidesPerView: 3,
      },
      // when window width is >= 1024px
      1100: {
          slidesPerView: 4,
      },
      1400: {
          slidesPerView: 5,
      },
  },
    
  });
  
  
  const suggestion_swiper=new Swiper('.suggestion-swiper', {
      slidesPerView: 2,
      spaceBetween: 5,
      loop: true,
      autoplay: {
        delay: 5000,
        disableOnInteraction: false,
    },
      breakpoints: {
        320: {
            slidesPerView: 1,
        },
        600: {
            slidesPerView: 2,
        },
        // when window width is >= 768px
        800: {
            slidesPerView: 3,
        },
        // when window width is >= 1024px
        1100: {
            slidesPerView: 4,
        },
        1400: {
            slidesPerView: 5,
        },
    },
      
    });
    // Pause autoplay on hover
  const suggestion_swiper1 = document.querySelector('.suggestion-swiper');
  suggestion_swiper1.addEventListener('mouseenter', () => {
      suggestion_swiper.autoplay.stop();
  });
  suggestion_swiper1.addEventListener('mouseleave', () => {
      suggestion_swiper.autoplay.start();
  });