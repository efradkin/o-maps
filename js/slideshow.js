// Элементы DOM
const modal = document.getElementById('slideshow-modal');
const modalContent = document.querySelector('.modal-content');
const closeBtn = document.querySelector('.close');
const prevBtn = document.querySelector('.prev');
const nextBtn = document.querySelector('.next');

let currentSlide = 0;
// Картинки текущего показа: по умолчанию - общий массив images страницы,
// либо свой список, переданный в openModal(slide, list).
let slideImages = [];

// Создаем слайды. Картинки, кроме первой показанной, грузятся лениво -
// только когда до них долистали.
function createSlides(first) {
    modalContent.innerHTML = '';
    slideImages.forEach((img, index) => {
        const slide = document.createElement('div');
        slide.className = `slideshow-slide ${index === 0 ? 'active' : ''}`;
        const lazy = index === first ? '' : ' loading="lazy"';
        slide.innerHTML = `<img src="${img}" alt="Slide ${index + 1}"${lazy}>`;
        modalContent.appendChild(slide);
    });
}

// Показываем слайд
function showSlide(n) {
    const slides = modalContent.querySelectorAll('.slideshow-slide');

    if (n >= slides.length) {
        currentSlide = 0;
    } else if (n < 0) {
        currentSlide = slides.length - 1;
    } else {
        currentSlide = n;
    }

    slides.forEach(slide => slide.classList.remove('active'));
    slides[currentSlide].classList.add('active');
}

// Следующий слайд
function nextSlide() {
    showSlide(currentSlide + 1);
}

// Предыдущий слайд
function prevSlide() {
    showSlide(currentSlide - 1);
}

// Открытие модального окна. list - свой список адресов картинок
// (например, фото старта из календаря); без него - массив images страницы.
function openModal(slide, list) {
    slideImages = list || images;
    createSlides(slide);
    showSlide(slide);
    modal.style.display = 'block';
    document.body.style.overflow = 'hidden';
}

// Закрытие модального окна
function closeModal() {
    modal.style.display = 'none';
    document.body.style.overflow = 'auto';
}

// Обработчики событий
closeBtn.addEventListener('click', closeModal);
nextBtn.addEventListener('click', nextSlide);
prevBtn.addEventListener('click', prevSlide);

// Закрытие при клике вне изображения
modal.addEventListener('click', function(e) {
    if (e.target === modal) {
        closeModal();
    }
});

// Листание свайпом (телефон): влево - следующий слайд, вправо - предыдущий.
// Почти вертикальные и короткие движения пальцем не считаются.
let touchStartX = null, touchStartY = 0;
modal.addEventListener('touchstart', function(e) {
    if (e.touches.length !== 1) {
        touchStartX = null;
        return;
    }
    touchStartX = e.touches[0].clientX;
    touchStartY = e.touches[0].clientY;
}, { passive: true });
modal.addEventListener('touchend', function(e) {
    if (touchStartX === null) return;
    const dx = e.changedTouches[0].clientX - touchStartX;
    const dy = e.changedTouches[0].clientY - touchStartY;
    touchStartX = null;
    if (Math.abs(dx) < 40 || Math.abs(dx) < Math.abs(dy) * 1.5) return;
    if (dx < 0) {
        nextSlide();
    } else {
        prevSlide();
    }
}, { passive: true });

// Навигация с помощью клавиатуры
document.addEventListener('keydown', function(e) {
    if (modal.style.display === 'block') {
        if (e.key === 'ArrowRight') {
            nextSlide();
        } else if (e.key === 'ArrowLeft') {
            prevSlide();
        } else if (e.key === 'Escape') {
            closeModal();
        }
    }
});
