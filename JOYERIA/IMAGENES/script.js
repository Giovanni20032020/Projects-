let cart = [];
let total = 0;

function addToCart(product, price) {
  cart.push({ product, price });
  total += price;
  document.getElementById("cart-count").innerText = cart.length;
  updateCart();
}

function updateCart() {
  const itemsList = document.getElementById("cart-items");
  itemsList.innerHTML = "";
  cart.forEach(item => {
    let li = document.createElement("li");
    li.textContent = `${item.product} - $${item.price} MXN`;
    itemsList.appendChild(li);
  });
  document.getElementById("cart-total").innerText = `Total: $${total} MXN`;
}

function toggleCart() {
  const cartPopup = document.getElementById("cart-popup");
  cartPopup.style.display = cartPopup.style.display === "block" ? "none" : "block";
}

function checkout() {
  alert("Gracias por tu compra. Aquí conectaremos Shopify/PayPal.");
  cart = [];
  total = 0;
  updateCart();
  document.getElementById("cart-count").innerText = "0";
  toggleCart();
}
// Protección: algunos elementos pueden no existir en el HTML actual.
const cartIcon = document.getElementById("cart-icon");
if (cartIcon) cartIcon.addEventListener("click", toggleCart);

const checkoutBtn = document.getElementById("checkout-button");
if (checkoutBtn) checkoutBtn.addEventListener("click", checkout);

// Toggle menú hamburguesa
const menuToggle = document.getElementById('menu-toggle');
const mainNav = document.querySelector('.main-nav');
if(menuToggle && mainNav){
  menuToggle.addEventListener('click', ()=>{
    const isOpen = mainNav.classList.toggle('open');
    menuToggle.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
    if(isOpen){
      // mover foco al primer enlace
      const firstLink = mainNav.querySelector('a');
      if(firstLink) firstLink.focus();
      trapFocus(mainNav);
    } else {
      releaseFocus(mainNav);
      menuToggle.focus();
    }
  });
}

// Focus trap simple para el nav cuando está abierto
function trapFocus(container){
  const focusable = container.querySelectorAll('a, button, [tabindex]:not([tabindex="-1"])');
  if(!focusable.length) return;
  const first = focusable[0];
  const last = focusable[focusable.length -1];

  function keyHandler(e){
    if(e.key !== 'Tab') return;
    if(e.shiftKey){
      if(document.activeElement === first){
        e.preventDefault();
        last.focus();
      }
    } else {
      if(document.activeElement === last){
        e.preventDefault();
        first.focus();
      }
    }
  }

  container._keyHandler = keyHandler;
  document.addEventListener('keydown', keyHandler);
}

function releaseFocus(container){
  if(container && container._keyHandler){
    document.removeEventListener('keydown', container._keyHandler);
    delete container._keyHandler;
  }
}

// Mejoras de accesibilidad: cerrar menú o carrito con Escape
document.addEventListener('keydown', (e)=>{
  if(e.key === 'Escape'){
    if(mainNav && mainNav.classList.contains('open')){
      mainNav.classList.remove('open');
      if(menuToggle) menuToggle.setAttribute('aria-expanded','false');
      if(menuToggle) menuToggle.focus();
    }
    const cartPopup = document.getElementById('cart-popup');
    const cartButton = document.getElementById('cart-icon');
    if(cartPopup && cartPopup.style.display === 'block'){
      cartPopup.style.display = 'none';
      if(cartButton) cartButton.setAttribute('aria-expanded','false');
      if(cartButton) cartButton.focus();
    }
  }
});

// Modal de producto
function openProductModal(button){
  const productEl = button.closest('.product');
  if(!productEl) return;
  const name = productEl.dataset.name;
  const price = productEl.dataset.price;
  const img = productEl.dataset.img;
  const modal = document.getElementById('product-modal');
  const modalImg = document.getElementById('modal-img');
  const modalName = document.getElementById('modal-name');
  const modalPrice = document.getElementById('modal-price');
  const modalAdd = document.getElementById('modal-add');

  modalImg.src = img;
  modalImg.alt = name;
  modalName.textContent = name;
  modalPrice.textContent = `$${price} MXN`;
  modalAdd.onclick = ()=>{ addToCart(name, Number(price)); };

  modal.setAttribute('aria-hidden','false');
  modal.style.display = 'flex';
  // focus
  modal.querySelector('.modal-close').focus();
}

function closeProductModal(){
  const modal = document.getElementById('product-modal');
  if(!modal) return;
  modal.setAttribute('aria-hidden','true');
  modal.style.display = 'none';
}