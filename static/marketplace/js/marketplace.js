/* =========================================================
   VILLAKAZI MARKETPLACE
   Shared Marketplace JavaScript
   ========================================================= */

(function () {
    "use strict";

    /* ---------------------------------------------------------
       STORAGE
       --------------------------------------------------------- */

    const CART_STORAGE_KEY = "villakaziCart";

    function getCart() {
        try {
            const savedCart = localStorage.getItem(CART_STORAGE_KEY);

            if (!savedCart) {
                return [];
            }

            const cart = JSON.parse(savedCart);

            return Array.isArray(cart) ? cart : [];
        } catch (error) {
            console.error("Unable to read marketplace cart:", error);
            return [];
        }
    }

    function saveCart(cart) {
        try {
            localStorage.setItem(CART_STORAGE_KEY, JSON.stringify(cart));

            updateCartCount();

            window.dispatchEvent(
                new CustomEvent("villakaziCartUpdated", {
                    detail: { cart: cart }
                })
            );
        } catch (error) {
            console.error("Unable to save marketplace cart:", error);
        }
    }

    /* ---------------------------------------------------------
       CART COUNT
       --------------------------------------------------------- */

    function updateCartCount() {
        const cart = getCart();

        const totalQuantity = cart.reduce(function (total, item) {
            return total + Number(item.quantity || 0);
        }, 0);

        document.querySelectorAll("#cart-count").forEach(function (counter) {
            counter.textContent = totalQuantity;
        });
    }

    /* ---------------------------------------------------------
       ADD TO CART
       --------------------------------------------------------- */

    function addToCart(product) {
        if (!product || !product.id || !product.name) {
            return;
        }

        const cart = getCart();

        const existingProduct = cart.find(function (item) {
            return String(item.id) === String(product.id);
        });

        if (existingProduct) {
            existingProduct.quantity =
                Number(existingProduct.quantity || 0) + 1;
        } else {
            cart.push({
                id: String(product.id),
                name: product.name,
                price: Number(product.price || 0),
                image: product.image || "",
                quantity: 1
            });
        }

        saveCart(cart);

        showCartNotification(
            existingProduct
                ? `${product.name} quantity increased.`
                : `${product.name} added to cart.`
        );
    }

    function getProductFromButton(button) {
        if (!button) {
            return null;
        }

        return {
            id: button.dataset.id,
            name: button.dataset.name,
            price: Number(button.dataset.price || 0),
            image: button.dataset.image || ""
        };
    }

    function initializeAddToCartButtons() {
        document.querySelectorAll(".add-to-cart").forEach(function (button) {
            if (button.dataset.cartInitialized === "true") {
                return;
            }

            button.dataset.cartInitialized = "true";

            button.addEventListener("click", function (event) {
                event.preventDefault();

                const product = getProductFromButton(button);

                addToCart(product);

                animateCartButton(button);
            });
        });
    }

    /* ---------------------------------------------------------
       CART BUTTON ANIMATION
       --------------------------------------------------------- */

    function animateCartButton(button) {
        if (!button) {
            return;
        }

        const originalText = button.innerHTML;

        button.classList.add("added");

        button.innerHTML =
            '<i class="fa-solid fa-check"></i> Added';

        setTimeout(function () {
            button.innerHTML = originalText;
            button.classList.remove("added");
        }, 1200);
    }

    /* ---------------------------------------------------------
       CART NOTIFICATION
       --------------------------------------------------------- */

    function showCartNotification(message) {
        let notification = document.getElementById(
            "marketplaceCartNotification"
        );

        if (!notification) {
            notification = document.createElement("div");

            notification.id = "marketplaceCartNotification";

            notification.innerHTML = `
                <span class="cart-notification-icon">
                    <i class="fa-solid fa-cart-shopping"></i>
                </span>
                <span class="cart-notification-message"></span>
            `;

            notification.style.position = "fixed";
            notification.style.right = "20px";
            notification.style.bottom = "20px";
            notification.style.zIndex = "9999";
            notification.style.display = "flex";
            notification.style.alignItems = "center";
            notification.style.gap = "10px";
            notification.style.padding = "13px 18px";
            notification.style.background = "#212529";
            notification.style.color = "#ffffff";
            notification.style.borderRadius = "8px";
            notification.style.boxShadow =
                "0 10px 30px rgba(0, 0, 0, 0.18)";
            notification.style.fontSize = "14px";
            notification.style.opacity = "0";
            notification.style.transform = "translateY(15px)";
            notification.style.transition =
                "opacity .25s ease, transform .25s ease";

            document.body.appendChild(notification);
        }

        const messageElement = notification.querySelector(
            ".cart-notification-message"
        );

        if (messageElement) {
            messageElement.textContent = message;
        }

        requestAnimationFrame(function () {
            notification.style.opacity = "1";
            notification.style.transform = "translateY(0)";
        });

        clearTimeout(notification.hideTimer);

        notification.hideTimer = setTimeout(function () {
            notification.style.opacity = "0";
            notification.style.transform = "translateY(15px)";
        }, 2200);
    }

    /* ---------------------------------------------------------
       MOBILE NAVIGATION
       --------------------------------------------------------- */

    function initializeMobileNavigation() {
        const menuButton = document.getElementById("mobileMenuButton");
        const navigation = document.getElementById("marketplaceNav");

        if (!menuButton || !navigation) {
            return;
        }

        menuButton.addEventListener("click", function () {
            const isOpen = navigation.classList.toggle("show");

            menuButton.setAttribute(
                "aria-expanded",
                isOpen ? "true" : "false"
            );

            const icon = menuButton.querySelector("i");

            if (icon) {
                icon.className = isOpen
                    ? "fa-solid fa-xmark"
                    : "fa-solid fa-bars";
            }
        });

        navigation.querySelectorAll("a").forEach(function (link) {
            link.addEventListener("click", function () {
                navigation.classList.remove("show");

                menuButton.setAttribute("aria-expanded", "false");

                const icon = menuButton.querySelector("i");

                if (icon) {
                    icon.className = "fa-solid fa-bars";
                }
            });
        });

        window.addEventListener("resize", function () {
            if (window.innerWidth > 991) {
                navigation.classList.remove("show");

                menuButton.setAttribute("aria-expanded", "false");

                const icon = menuButton.querySelector("i");

                if (icon) {
                    icon.className = "fa-solid fa-bars";
                }
            }
        });
    }

    /* ---------------------------------------------------------
       QUICK VIEW MODAL
       --------------------------------------------------------- */

    function initializeQuickView() {
        const quickViewButtons =
            document.querySelectorAll(".view-product");

        const modalElement = document.getElementById(
            "productQuickView"
        );

        if (!quickViewButtons.length || !modalElement) {
            return;
        }

        const modal = new bootstrap.Modal(modalElement);

        const modalImage =
            document.getElementById("modalProductImage");

        const modalCategory =
            document.getElementById("modalProductCategory");

        const modalName =
            document.getElementById("modalProductName");

        const modalRating =
            document.getElementById("modalProductRating");

        const modalPrice =
            document.getElementById("modalProductPrice");

        const modalAddToCart =
            document.getElementById("modalAddToCart");

        quickViewButtons.forEach(function (button) {
            button.addEventListener("click", function (event) {
                event.preventDefault();

                const card = button.closest(".product-card");

                if (!card) {
                    return;
                }

                const productButton =
                    card.querySelector(".add-to-cart");

                const image =
                    card.querySelector(".product-image img");

                const category =
                    card.querySelector(".product-category");

                const name =
                    card.querySelector(".product-name");

                const rating =
                    card.querySelector(".product-rating");

                const price =
                    card.querySelector(".product-price");

                if (modalImage && image) {
                    modalImage.src = image.src;
                    modalImage.alt = image.alt || "";
                }

                if (modalCategory && category) {
                    modalCategory.textContent =
                        category.textContent.trim();
                }

                if (modalName && name) {
                    modalName.textContent =
                        name.textContent.trim();
                }

                if (modalRating && rating) {
                    modalRating.innerHTML =
                        rating.innerHTML;
                }

                if (modalPrice && price) {
                    modalPrice.textContent =
                        price.textContent.trim();
                }

                if (modalAddToCart && productButton) {
                    modalAddToCart.dataset.id =
                        productButton.dataset.id || "";

                    modalAddToCart.dataset.name =
                        productButton.dataset.name || "";

                    modalAddToCart.dataset.price =
                        productButton.dataset.price || "0";

                    modalAddToCart.dataset.image =
                        productButton.dataset.image || "";

                    modalAddToCart.classList.remove("added");

                    modalAddToCart.innerHTML =
                        '<i class="fa-solid fa-cart-plus"></i> Add to Cart';

                    modalAddToCart.dataset.cartInitialized =
                        "false";

                    initializeAddToCartButtons();
                }

                modal.show();
            });
        });
    }

    /* ---------------------------------------------------------
       WISHLIST
       --------------------------------------------------------- */

    function initializeWishlist() {
        document.querySelectorAll(".wishlist").forEach(function (button) {
            if (button.dataset.wishlistInitialized === "true") {
                return;
            }

            button.dataset.wishlistInitialized = "true";

            button.addEventListener("click", function (event) {
                event.preventDefault();

                button.classList.toggle("active");

                const icon = button.querySelector("i");

                if (icon) {
                    icon.className = button.classList.contains("active")
                        ? "fa-solid fa-heart"
                        : "fa-regular fa-heart";
                }

                const productCard =
                    button.closest(".product-card");

                const productName =
                    productCard?.querySelector(".product-name")
                        ?.textContent
                        .trim();

                if (button.classList.contains("active")) {
                    showCartNotification(
                        productName
                            ? `${productName} added to wishlist.`
                            : "Added to wishlist."
                    );
                }
            });
        });
    }

    /* ---------------------------------------------------------
       STORAGE EVENT
       --------------------------------------------------------- */

    window.addEventListener("storage", function (event) {
        if (event.key === CART_STORAGE_KEY) {
            updateCartCount();
        }
    });

    /* ---------------------------------------------------------
       CUSTOM CART EVENT
       --------------------------------------------------------- */

    window.addEventListener("villakaziCartUpdated", function () {
        updateCartCount();
    });

    /* ---------------------------------------------------------
       GLOBAL HELPERS
       --------------------------------------------------------- */

    window.VillakaziMarketplace = {
        getCart: getCart,
        saveCart: saveCart,
        addToCart: addToCart,
        updateCartCount: updateCartCount,
        showCartNotification: showCartNotification
    };

    /* ---------------------------------------------------------
       INITIALIZE
       --------------------------------------------------------- */

    document.addEventListener("DOMContentLoaded", function () {
        updateCartCount();

        initializeAddToCartButtons();
        initializeMobileNavigation();
        initializeQuickView();
        initializeWishlist();
    });

})();