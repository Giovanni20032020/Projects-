// ─── Cart State ───────────────────────────────────────────────────────────────
let cart = JSON.parse(localStorage.getItem('cart')) || [];
let wishlist = JSON.parse(localStorage.getItem('wishlist')) || [];

// ─── DOM Elements ─────────────────────────────────────────────────────────────
const cartSidebar = document.getElementById('cart-sidebar');
const cartOverlay = document.querySelector('.cart-overlay');
const cartItemsContainer = document.getElementById('cart-items');
const cartTotalElement = document.getElementById('cart-total-price');
const cartCountElement = document.querySelector('.cart-count');

// ─── Product Modal ─────────────────────────────────────────────────────────────
let currentProduct = null;

window.openProductModal = function(name, price, category, description, image) {
    currentProduct = { name, price, category, description, image };
    
    document.getElementById('modal-main-image').src = image;
    document.getElementById('modal-main-image').alt = name;
    document.getElementById('modal-category').textContent = getCategoryLabel(category);
    document.getElementById('modal-title').textContent = name;
    document.getElementById('modal-price').textContent = `$${price.toLocaleString()} MXN`;
    document.getElementById('modal-description').textContent = description;
    
    document.getElementById('modal-add-cart').onclick = () => addToCart(name, price);
    
    const wishlistBtn = document.getElementById('modal-wishlist');
    const isInWishlist = wishlist.some(item => item.name === name);
    wishlistBtn.classList.toggle('active', isInWishlist);
    wishlistBtn.onclick = () => toggleWishlistItem(name, price, image, wishlistBtn);
    
    document.getElementById('product-modal').classList.add('open');
    document.body.style.overflow = 'hidden';
};

window.closeProductModal = function() {
    document.getElementById('product-modal').classList.remove('open');
    document.body.style.overflow = '';
};

function getCategoryLabel(category) {
    const labels = {
        anillo: 'Anillos',
        collar: 'Collares',
        pulsera: 'Pulseras',
        aretes: 'Aretes'
    };
    return labels[category] || category;
}

// ─── Wishlist ──────────────────────────────────────────────────────────────
window.toggleWishlist = function() {
    const sidebar = document.getElementById('wishlist-sidebar');
    const overlay = document.querySelector('.wishlist-overlay');
    sidebar.classList.toggle('open');
    overlay.classList.toggle('open');
};

window.toggleWishlistItem = function(name, price, image, btn) {
    const index = wishlist.findIndex(item => item.name === name);
    
    if (index > -1) {
        wishlist.splice(index, 1);
        btn.classList.remove('active');
        showToast(`${name} eliminado de favoritos`);
    } else {
        wishlist.push({ name, price, image });
        btn.classList.add('active');
        showToast(`${name} añadido a favoritos`);
    }
    
    localStorage.setItem('wishlist', JSON.stringify(wishlist));
    updateWishlistUI();
};

function updateWishlistUI() {
    const container = document.getElementById('wishlist-items');
    const countElement = document.getElementById('wishlist-count');
    
    countElement.textContent = wishlist.length;
    
    if (wishlist.length === 0) {
        container.innerHTML = `
            <div class="empty-state" style="text-align: center; padding: 3rem 1rem;">
                <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="var(--color-accent)" stroke-width="1.5" style="margin-bottom: 1rem; opacity: 0.5;">
                    <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path>
                </svg>
                <p style="margin-bottom: 1.5rem; color: var(--color-gray);">Tu lista de favoritos está vacía.</p>
                <button class="btn btn-outline" style="padding: 0.8rem 1.5rem;" onclick="toggleWishlist(); document.getElementById('collections').scrollIntoView({behavior: 'smooth'})">Explorar Colección</button>
            </div>
        `;
        return;
    }
    
    let html = '';
    wishlist.forEach((item, index) => {
        html += `
            <div class="wishlist-item">
                <img src="${item.image}" alt="${item.name}" class="wishlist-item-img">
                <div class="wishlist-item-details">
                    <span class="wishlist-item-title">${item.name}</span>
                    <span class="wishlist-item-price">$${item.price.toLocaleString()} MXN</span>
                    <div class="wishlist-item-actions">
                        <button class="wishlist-add-cart" onclick="addToCartFromWishlist(${index})">Añadir al Carrito</button>
                        <span class="wishlist-remove" onclick="removeFromWishlist(${index})">Eliminar</span>
                    </div>
                </div>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

window.addToCartFromWishlist = function(index) {
    const item = wishlist[index];
    addToCart(item.name, item.price);
};

window.removeFromWishlist = function(index) {
    wishlist.splice(index, 1);
    localStorage.setItem('wishlist', JSON.stringify(wishlist));
    updateWishlistUI();
};

// ─── Search ──────────────────────────────────────────────────────────────
const products = [
    { name: 'Pulsera Acero', price: 350, category: 'pulsera', image: '/PULSERA.webp' },
    { name: 'Anillo Plata .925', price: 650, category: 'anillo', image: '/ANILLO.webp' },
    { name: 'Collar Esmeralda', price: 1200, category: 'collar', image: '/COLLAR_LUJO.webp' },
    { name: 'Aretes Diamante', price: 850, category: 'aretes', image: '/ARETES.webp' },
    { name: 'Collar Personalizado', price: 499, category: 'collar', image: '/COLLAR.webp' },
    { name: 'Brazalete Tejido Oro', price: 780, category: 'pulsera', image: '/PULSERA.webp' },
    { name: 'Pendientes Perla Natural', price: 620, category: 'aretes', image: '/ARETES.webp' },
    { name: 'Cadena Veneciana Plata', price: 430, category: 'collar', image: '/COLLAR_LUJO.webp' },
    { name: 'Anillo Sello Plata', price: 890, category: 'anillo', image: '/ANILLO.webp' },
    { name: 'Tobillera Plata .925', price: 310, category: 'pulsera', image: '/PULSERA.webp' },
    { name: 'Aretes Gota Esmeralda', price: 750, category: 'aretes', image: '/ARETES.webp' }
];

window.openSearch = function() {
    document.getElementById('search-modal').classList.add('open');
    document.getElementById('search-input').focus();
    document.body.style.overflow = 'hidden';
};

window.closeSearch = function() {
    document.getElementById('search-modal').classList.remove('open');
    document.getElementById('search-input').value = '';
    document.getElementById('search-results').innerHTML = '';
    document.body.style.overflow = '';
};

document.getElementById('search-input').addEventListener('input', function(e) {
    const query = e.target.value.toLowerCase().trim();
    const resultsContainer = document.getElementById('search-results');
    
    if (query.length < 2) {
        resultsContainer.innerHTML = '';
        return;
    }
    
    const results = products.filter(p => 
        p.name.toLowerCase().includes(query) || 
        p.category.toLowerCase().includes(query)
    );
    
    if (results.length === 0) {
        resultsContainer.innerHTML = '<div class="search-no-results" style="text-align:center; padding: 2rem; color: var(--color-gray);">No se encontraron productos</div>';
        return;
    }
    
    let html = '';
    results.forEach(product => {
        html += `
            <div class="search-result-item" onclick="openProductModal('${product.name}', ${product.price}, '${product.category}', 'Producto de alta calidad.', '${product.image}')">
                <img src="${product.image}" alt="${product.name}" class="search-result-img">
                <div class="search-result-info">
                    <h4>${product.name}</h4>
                    <span>$${product.price.toLocaleString()} MXN</span>
                </div>
            </div>
        `;
    });
    
    resultsContainer.innerHTML = html;
});

document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
        closeProductModal();
        closeSearch();
    }
});

// ─── Toggle Cart ──────────────────────────────────────────────────────────────
window.toggleCart = function () {
    cartSidebar.classList.toggle('open');
    cartOverlay.classList.toggle('open');
    document.body.style.overflow = cartSidebar.classList.contains('open') ? 'hidden' : '';
};

// ─── Mobile Menu ──────────────────────────────────────────────────────────────
window.toggleMobileMenu = function () {
    const menu = document.getElementById('mobile-menu');
    const toggle = document.getElementById('menu-toggle');
    menu.classList.toggle('open');
    toggle.classList.toggle('active');
    document.body.style.overflow = menu.classList.contains('open') ? 'hidden' : '';
};

// ─── Toast Notification ───────────────────────────────────────────────────────
function showToast(message = '¡Añadido al carrito!') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.classList.add('show');
    setTimeout(() => toast.classList.remove('show'), 2500);
}

// ─── Add to Cart ──────────────────────────────────────────────────────────────
window.addToCart = function (name, price) {
    const existingItem = cart.find(item => item.name === name);

    if (existingItem) {
        existingItem.quantity += 1;
    } else {
        cart.push({
            name,
            price,
            quantity: 1,
            image: getImageForProduct(name)
        });
    }

    updateCartUI();
    showToast(`✦ ${name} añadido`);
};

// ─── Image Helper ─────────────────────────────────────────────────────────────
function getImageForProduct(name) {
    if (name.includes('Pulsera Acero')) return '/PULSERA.webp';
    if (name.includes('Brazalete')) return '/PULSERA.webp';
    if (name.includes('Tobillera')) return '/PULSERA.webp';
    if (name.includes('Anillo')) return '/ANILLO.webp';
    if (name.includes('Collar Esmeralda')) return '/COLLAR_LUJO.webp';
    if (name.includes('Collar') || name.includes('Cadena')) return '/COLLAR.webp';
    if (name.includes('Aretes') || name.includes('Pendientes')) return '/ARETES.webp';
    return '/LOGO.svg';
}

// ─── Remove from Cart ─────────────────────────────────────────────────────────
window.removeFromCart = function (index) {
    cart.splice(index, 1);
    updateCartUI();
};

// ─── Change Quantity ──────────────────────────────────────────────────────────
window.changeQty = function (index, delta) {
    cart[index].quantity += delta;
    if (cart[index].quantity <= 0) {
        cart.splice(index, 1);
    }
    updateCartUI();
};

// ─── Update Cart UI ───────────────────────────────────────────────────────────
function updateCartUI() {
    localStorage.setItem('cart', JSON.stringify(cart));
    const totalItems = cart.reduce((sum, item) => sum + item.quantity, 0);
    cartCountElement.textContent = totalItems;

    if (cart.length === 0) {
        cartItemsContainer.innerHTML = `
            <div class="empty-state" style="text-align: center; padding: 3rem 1rem;">
                <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="var(--color-accent)" stroke-width="1.5" style="margin-bottom: 1rem; opacity: 0.5;">
                    <path d="M6 2L3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4z"></path>
                    <line x1="3" y1="6" x2="21" y2="6"></line>
                    <path d="M16 10a4 4 0 0 1-8 0"></path>
                </svg>
                <p style="margin-bottom: 1.5rem; color: var(--color-gray);">Tu bolsa está vacía.</p>
                <button class="btn btn-outline" style="padding: 0.8rem 1.5rem;" onclick="toggleCart(); document.getElementById('collections').scrollIntoView({behavior: 'smooth'})">Explorar Colección</button>
            </div>
        `;
        cartTotalElement.textContent = '$0 MXN';
        return;
    }

    let html = '';
    let total = 0;

    cart.forEach((item, index) => {
        total += item.price * item.quantity;
        html += `
      <div class="cart-item">
        <img src="${item.image}" alt="${item.name}" class="cart-item-img">
        <div class="cart-item-details">
          <div class="cart-item-title">${item.name}</div>
          <div class="cart-item-price">$${(item.price * item.quantity).toLocaleString()} MXN</div>
          <div class="qty-controls">
            <button class="qty-btn" onclick="changeQty(${index}, -1)">−</button>
            <span class="qty-value">${item.quantity}</span>
            <button class="qty-btn" onclick="changeQty(${index}, 1)">+</button>
          </div>
          <span class="remove-item" onclick="removeFromCart(${index})">Eliminar</span>
        </div>
      </div>
    `;
    });

    cartItemsContainer.innerHTML = html;
    cartTotalElement.textContent = `$${total.toLocaleString()} MXN`;
}

// ─── Checkout via WhatsApp ────────────────────────────────────────────────────
window.checkout = function () {
    if (cart.length === 0) return;

    const lines = cart.map(item => `• ${item.name} x${item.quantity} — $${(item.price * item.quantity).toLocaleString()} MXN`).join('\n');
    const message = `Hola Stella Jewelry! Me gustaría ordenar:\n\n${lines}\n\nTotal: ${cartTotalElement.textContent}`;
    const encoded = encodeURIComponent(message);
    window.open(`https://wa.me/525626869866?text=${encoded}`, '_blank');
};

// ─── Scroll Fade Animation ────────────────────────────────────────────────────
const observerOptions = { threshold: 0.1, rootMargin: '0px 0px -40px 0px' };

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.classList.add('visible');
            observer.unobserve(entry.target);
        }
    });
}, observerOptions);

document.querySelectorAll('.fade-in').forEach(el => observer.observe(el));

// ─── Category Filter ──────────────────────────────────────────────────────────
document.querySelectorAll('.filter-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');

        const filter = btn.dataset.filter;
        const cards = document.querySelectorAll('.product-card');
        
        // Fase 1: Desaparecer todos suavemente
        cards.forEach(card => {
            card.style.opacity = '0';
            card.style.transform = 'scale(0.95)';
        });
        
        // Fase 2: Aplicar estilos y display después de la transición
        setTimeout(() => {
            cards.forEach(card => {
                if (filter === 'all' || card.dataset.category === filter) {
                    card.classList.remove('hidden');
                    card.style.display = 'block'; // Volver al flujo normal
                    void card.offsetWidth; // Forzar reflow
                    card.style.opacity = '1';
                    card.style.transform = 'scale(1)';
                } else {
                    card.classList.add('hidden');
                    card.style.display = 'none';
                }
            });
        }, 400); // 400ms match con la variable var(--transition) en CSS
    });
});

// ─── Custom Cursor ────────────────────────────────────────────────────────────
const cursorDot = document.querySelector('[data-cursor-dot]');
const cursorOutline = document.querySelector('[data-cursor-outline]');

if (window.matchMedia('(pointer: fine)').matches) {
    document.body.style.cursor = 'none';

    let mouseX = 0, mouseY = 0;
    let outlineX = 0, outlineY = 0;

    window.addEventListener('mousemove', (e) => {
        mouseX = e.clientX;
        mouseY = e.clientY;

        cursorDot.style.left = `${mouseX}px`;
        cursorDot.style.top = `${mouseY}px`;
    });

    function animateOutline() {
        outlineX += (mouseX - outlineX) * 0.15;
        outlineY += (mouseY - outlineY) * 0.15;

        cursorOutline.style.left = `${outlineX}px`;
        cursorOutline.style.top = `${outlineY}px`;

        requestAnimationFrame(animateOutline);
    }
    animateOutline();

    document.addEventListener('mousedown', () => {
        cursorDot.classList.add('clicking');
        cursorOutline.classList.add('clicking');
    });

    document.addEventListener('mouseup', () => {
        cursorDot.classList.remove('clicking');
        cursorOutline.classList.remove('clicking');
    });

    document.querySelectorAll('a, button, .product-card, .product-quick-view, .social-link, .filter-btn, .icon-btn').forEach(el => {
        el.addEventListener('mouseenter', () => {
            cursorOutline.style.width = '55px';
            cursorOutline.style.height = '55px';
            cursorOutline.style.borderColor = 'var(--color-text)';
            cursorOutline.style.background = 'rgba(212, 175, 55, 0.1)';
        });
        el.addEventListener('mouseleave', () => {
            cursorOutline.style.width = '36px';
            cursorOutline.style.height = '36px';
            cursorOutline.style.borderColor = 'var(--color-accent)';
            cursorOutline.style.background = 'transparent';
        });
    });
}

// ─── Navbar scroll effect ─────────────────────────────────────────────────────
window.addEventListener('scroll', () => {
    const navbar = document.querySelector('.navbar');
    if (window.scrollY > 50) {
        navbar.classList.add('scrolled');
        navbar.style.padding = '1rem 0';
    } else {
        navbar.classList.remove('scrolled');
        navbar.style.padding = '1.5rem 0';
    }
}, { passive: true });

// ─── Initialize ──────────────────────────────────────────────────────────────
updateWishlistUI();
updateCartUI();

// ─── Contact Form ─────────────────────────────────────────────────────────────
const contactForm = document.getElementById('contact-form');
if (contactForm) {
    contactForm.addEventListener('submit', (e) => {
        e.preventDefault();
        showToast('¡Mensaje enviado correctamente!');
        contactForm.reset();
    });
}

// ─── Cursor hover elements update ─────────────────────────────────────────────
function updateCursorElements() {
    document.querySelectorAll('a, button, .product-card, .product-quick-view, .search-result-item, .wishlist-item, .modal-close, .search-close').forEach(el => {
        el.addEventListener('mouseenter', () => {
            cursorOutline.style.width = '55px';
            cursorOutline.style.height = '55px';
            cursorOutline.style.borderColor = 'var(--color-text)';
        });
        el.addEventListener('mouseleave', () => {
            cursorOutline.style.width = '36px';
            cursorOutline.style.height = '36px';
            cursorOutline.style.borderColor = 'var(--color-accent)';
        });
    });
}

updateCursorElements();
