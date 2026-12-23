const menuToggle = document.querySelector(".menu-toggle");
const headerLinks = document.querySelector("#header-links");
const mobileWidth = window.matchMedia("(max-width: 39rem)");

function closeMenu() {
    menuToggle.setAttribute("aria-expanded", "false");
}

menuToggle.addEventListener("click", () => {
    const expanded = menuToggle.getAttribute("aria-expanded") === "true";
    menuToggle.setAttribute("aria-expanded", String(!expanded));
});

headerLinks.addEventListener("click", (event) => {
    if (event.target.closest("a")) closeMenu();
});

document.querySelector(".site-header").addEventListener("keydown", (event) => {
    if (event.key === "Escape" && menuToggle.getAttribute("aria-expanded") === "true") {
        event.preventDefault();
        closeMenu();
        menuToggle.focus();
    }
});

mobileWidth.addEventListener("change", closeMenu);
menuToggle.hidden = false;
